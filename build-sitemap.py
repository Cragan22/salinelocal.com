#!/usr/bin/env python3
"""
Write sitemap.xml and llms.txt from the HTML pages at the repo root.

Netlify runs this on every deploy (see netlify.toml), so a new page is listed
as soon as it's pushed. Nothing to update by hand.

Left out automatically:
  - any page with a robots "noindex" tag (404, ad-details)
  - any page named like a thank-you, confirmation, admin, test or draft page
  - any page whose canonical URL is on another site or has a query string

lastmod is the date of the page's last git commit. Pages with uncommitted
edits get today's date.

llms.txt (https://llmstxt.org) uses the same page list. Business pages (the ones
with a "listing-identity" block) and category pages ("category-hero") are picked
up automatically. Other pages are listed only if they're in FOR_BUSINESSES below.

Usage:
    python3 build-sitemap.py
"""
import datetime
import html as htmllib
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

LLMS_SUMMARY = (
    "A free directory of locally owned businesses in Benton, Bryant, Bauxite, Haskell, and the "
    "rest of Saline County, Arkansas, personally curated by Chris Ragan, a Benton neighbor. Newer "
    "features are written from Chris's interviews with the business owners. Listings marked "
    "Verified & Trusted have been confirmed by the business; unverified listings have not. Saline "
    "Local also publishes the Saline Local Spotlight, a 9x12 shared postcard mailed to about 5,000 "
    "Saline County homes, and the Benton Community Card."
)
# Pages under "For local businesses" in llms.txt, in order.
FOR_BUSINESSES = [
    ("get-featured", "Get Featured"),
    ("spotlight", "The Saline Local Spotlight"),
    ("community-card", "The Saline Local Community Card"),
    ("suggest-a-business", "Suggest a Local Business"),
    ("about", "About Saline Local"),
    ("contact", "Contact"),
]
# Left out of llms.txt on purpose, so the script doesn't mention them.
LLMS_SKIP = {"index", "privacy", "terms", "verification", "sitemap"}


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


def heading(html):
    m = re.search(r"<h1\b[^>]*>(.*?)</h1>", html, re.I | re.S)
    text = htmllib.unescape(re.sub(r"<[^>]+>", "", m.group(1))) if m else ""
    return " ".join(text.split())


def summary(stem, html):
    """The meta description as one plain sentence, without em dashes."""
    text = ""
    for tag in re.findall(r"<meta\b[^>]*>", html, re.I):
        if attr(tag, "name").lower() == "description":
            text = " ".join(htmllib.unescape(attr(tag, "content")).split())
    # Every business page ends with this, so it says nothing new in a list.
    text = re.sub(r"(\s*\u2014|,)\s*(personally vetted by|featured on) Saline Local\.?$", ".", text)
    # A list or instruction after the dash reads better with a colon.
    text = re.sub(r"(?<=\bAR)\s*\u2014\s*(?!\s*personally)", ": ", text)
    text = re.sub(r"\s*\u2014\s*", ": " if stem == "contact" else ", ", text)
    # First sentence. Initials (T.J. Maxx) and short titles don't end one.
    return re.split(r"(?<=\w\w\.)(?<!\bDr\.)(?<!\bSt\.)(?<!\bMr\.)(?<!\bMs\.)(?<!\bMrs\.)\s+(?=[A-Z])", text)[0]


def write_llms(listed):
    """listed: {file stem: (url, html)} for every page in the sitemap."""
    businesses, categories, problems = [], [], []

    def line(name, stem):
        url, html = listed[stem]
        text = summary(stem, html)
        if not name or not text:
            problems.append("%s.html has no h1 or meta description" % stem)
        return "- [%s](%s): %s" % (name, url, text)

    for stem, (url, html) in listed.items():
        if 'class="listing-identity"' in html:
            name = heading(html)
            businesses.append((name.lower(), line(name, stem)))
            if url + "#business" not in html:
                problems.append("%s.html has no business JSON-LD" % stem)
        elif 'class="category-hero"' in html:
            name = re.sub(r"^Best | in Saline County$", "", heading(html))
            categories.append((name.lower(), line(name, stem)))
        elif stem not in LLMS_SKIP and stem not in dict(FOR_BUSINESSES):
            problems.append("%s.html is not a business or category page, left out" % stem)

    parts = ["# Saline Local", "> " + LLMS_SUMMARY]
    for title, lines in (
        ("Featured businesses", [text for _, text in sorted(businesses)]),
        ("Browse by category", [text for _, text in sorted(categories)]),
        ("For local businesses", [line(name, stem) for stem, name in FOR_BUSINESSES if stem in listed]),
    ):
        parts.append("## %s\n\n%s" % (title, "\n".join(lines)))
    (ROOT / "llms.txt").write_text("\n\n".join(parts) + "\n", encoding="utf-8")

    print("llms.txt: %d businesses, %d categories" % (len(businesses), len(categories)))
    for problem in problems:
        print("  note: " + problem)


def main():
    # A shallow clone would give every page the same date.
    if git("rev-parse", "--is-shallow-repository").stdout.strip() == "true":
        if git("fetch", "--unshallow").returncode:
            print("warning: shallow clone, lastmod dates may be too recent", file=sys.stderr)

    dirty = {line[3:].strip('"') for line in git("status", "--porcelain").stdout.splitlines()}
    pages, excluded, listed = {}, [], {}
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
            listed[path.stem] = (url, html)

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

    write_llms(listed)


if __name__ == "__main__":
    main()
