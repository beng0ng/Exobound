# ExoBound website

Static marketing site for ExoBound. Nine pages, no build step on the host.

## Layout

- The repository root is the deployed site. One folder per page, shared files in `assets/`.
- `src/` holds the generator that writes the site. Rebuild with `SITE_URL=https://exobound.com python3 src/assemble.py`.

## Hosting

GitHub Pages, "Deploy from a branch", branch `main`, folder `/ (root)`. `CNAME` holds the custom domain, `exobound.com`. `.nojekyll` turns off the Jekyll build because the files are already final.

Links between pages are relative, so the site works at `https://exobound.com/` and at the `github.io` project address. The 404 page uses root paths and is styled only on the custom domain.

## Pilot requests

The "Request a pilot" box drafts an email in the visitor's own mail app. There is no server and nothing is stored.
