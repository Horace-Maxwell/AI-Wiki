# Deploying the static site

The site is plain static files in `dist/`, served from the root of a domain: every internal link is root-relative
(`/zh/…`, `/en/…`, `/examples/…`), so a sub-path such as `user.github.io/AI-Wiki/` is not supported.

## Cloudflare Workers static assets (chosen host)

`wrangler.jsonc` serves `dist/` as static assets, with `dist/404.html` for missing pages. In the Cloudflare dashboard:
Workers & Pages → Create application → connect the GitHub repository, then:

| Setting | Value |
|---|---|
| Project name | `ai-wiki` (must match `name` in `wrangler.jsonc`) |
| Build command | `npm run build` |
| Deploy command | `npx wrangler deploy` |
| Production branch | `main` |
| Node.js | read from `.node-version` (same version as CI) |

`npm run build` validates content, builds Astro, then builds the Chinese substring index and the Pagefind index; it
needs no Python, network access or secrets. It produces about 6,800 files; the free plan allows 20,000 static assets
per Worker, each up to 25 MiB. CI in `.github/workflows/check.yml` stays the gate: Cloudflare only builds and serves.

Cloudflare reports each deployment as the `Workers Builds: ai-wiki` check on the commit. It is separate from CI: look at
it after every push to `main`, because a failed build leaves the previous version online without any other sign.
Building the site needs about 3 GB of JavaScript heap, set in `scripts/astro.mjs`; source maps are off to save memory.

## Any other static host

Run `npm ci && npm run build` and upload `dist/` to the root of the site. `npm run preview` serves the build locally.
