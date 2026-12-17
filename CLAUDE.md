# salinelocal.com

Plain static HTML site, not WordPress. The only build step is `build-sitemap.py`, which Netlify runs on every deploy (`netlify.toml`) to write `sitemap.xml` and `llms.txt`. New pages are added on their own; pages with a `noindex` tag are left out of both. A new business or category page lands in `llms.txt` with its `<h1>` as the name and the first sentence of its meta description as the summary; any other new page has to be added to `FOR_BUSINESSES` in the script. GitHub repo Cragan22/salinelocal.com; pushing to `main` auto-deploys through Netlify (site shiny-sundae-68fd35).

## Before editing
- Run `git pull` first.
- Work only in `~/salinelocal.com`. The clone at `~/PROJECTS/salinelocal.com` is old; never edit it.

## Deploys
- Each deploy costs 15 Netlify credits (Personal plan). Bundle non-urgent edits into one push; urgent fixes can go alone.

## Layout
- One HTML page per business or category at the root; assets in `css/` and `images/`.
- `_redirects` holds the old BetterLinks QR links. Keep them as 302s.
- The footer and other shared parts are copied into every page, so site-wide changes need a find-and-replace across all `.html` files.
- After changing a business page's Verified status, run `python3 sync-verified-badges.py` to update the category pages.

## Forms and tracking
- Each Netlify form needs its own email notification rule.
- Forms push `form_success` to GTM (GTM-TG5RLMFK).

## Don't commit
- Draft `.md` files and `.psd` files stay out of commits.
