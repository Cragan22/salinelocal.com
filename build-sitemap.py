#!/usr/bin/env python3
"""
Write sitemap.xml from the HTML pages at the repo root.

Netlify runs this on every deploy (see netlify.toml), so a new page is listed
as soon as it's pushed. Nothing to update by hand.

Left out automatically:
  - any page with a robots "noindex" tag (404, ad-details)
  - any page named like a thank-you, confirmation, admin, test or draft page
  - any page whose canonical URL is on another site or has a query string

lastmod is the date of the page's last git commit. Pages with uncommitted
edits get today's date.

Usage:
    python3 build-sitemap.py
"""
import datetime
import pathlib
import re
import subprocess
import sys
import xml.etree.ElementTree as ET

SITE = "https://salinelocal.com"
ROOT = pathlib.Path(__file__).resolve().parent
NS = "http://www.sitemaps.org/schemas/sitemap/0.9"

# Matched against whole words of the file name, so "test" doesn't catch "testimonials".
PRIVATE_WORDS = {"thanks", "confirmation", "confirmed", "success", "admin", "test", "draft", "preview"}
PRIVATE_PHRASES = ("thank-you", "ad-details")


def git(*args):
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)


def attr(tag, name):
    m = re.search(r'\b%s\s*=\s*(["\'])(.*?)\1' % name, tag, re.I | re.S)
    return m.group(2).strip() if m else ""


def exclusion(path, html):
    """Why a page stays out of the sitemap, or None to list it."""
    for tag in re.findall(r"<meta\b[^>]*>", html, re.I):
        if attr(tag, "name").lower() in ("robots", "googlebot") and "noindex" in attr(tag, "content").lower():
            return "noindex"
    stem = path.stem.lower()
    if any(p in stem for p in PRIVATE_PHRASES) or PRIVATE_WORDS & set(re.split(r"[-_]", stem)):
        return "private page name"
    return None


def page_url(path, html):
    for tag in re.findall(r"<link\b[^>]*>", html, re.I):
        if attr(tag, "rel").lower() == "canonical":
            return attr(tag, "href")
    return SITE + ("/" if path.stem == "index" else "/" + path.stem)


def last_modified(path, dirty):
    if path.name not in dirty:
        date = git("log", "-1", "--format=%cs", "--", path.name).stdout.strip()
        if date:
            return date
    return datetime.date.today().isoformat()


def main():
    # A shallow clone would give every page the same date.
    if git("rev-parse", "--is-shallow-repository").stdout.strip() == "true":
        if git("fetch", "--unshallow").returncode:
            print("warning: shallow clone, lastmod dates may be too recent", file=sys.stderr)

    dirty = {line[3:].strip('"') for line in git("status", "--porcelain").stdout.splitlines()}
    pages, excluded = {}, []
    for path in sorted(ROOT.glob("*.html")):
        html = path.read_text(encoding="utf-8")
        reason = exclusion(path, html)
        url = page_url(path, html)
        if not reason and (not url.startswith(SITE + "/") or "?" in url or "#" in url):
            reason = "canonical is " + url
        if not reason and url in pages:
            reason = "same canonical as another page"
        if reason:
            excluded.append((path.name, reason))
        else:
            pages[url] = last_modified(path, dirty)

    if not pages:
        sys.exit("No public pages found, sitemap.xml not written")

    ET.register_namespace("", NS)
    urlset = ET.Element("{%s}urlset" % NS)
    for url in sorted(pages):
        entry = ET.SubElement(urlset, "{%s}url" % NS)
        ET.SubElement(entry, "{%s}loc" % NS).text = url
        ET.SubElement(entry, "{%s}lastmod" % NS).text = pages[url]
    ET.indent(urlset)
    ET.ElementTree(urlset).write(ROOT / "sitemap.xml", encoding="utf-8", xml_declaration=True)

    print("sitemap.xml: %d pages" % len(pages))
    for name, reason in excluded:
        print("  left out: %s (%s)" % (name, reason))


if __name__ == "__main__":
    main()
