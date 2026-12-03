# Deploying the static site

The site is plain static files in `dist/`, served from the root of a domain: every internal link is root-relative
(`/zh/…`, `/en/…`, `/examples/…`), so a sub-path such as `user.github.io/AI-Wiki/` is not supported.

## Cloudflare Pages (chosen host)

Connect the GitHub repository in the Cloudflare dashboard (Workers & Pages → Create → Pages → Connect to Git) with:

| Setting | Value |
|---|---|
| Production branch | `main` |
| Framework preset | None |
| Build command | `npm run build` |
| Build output directory | `dist` |
| Node.js | read from `.node-version` (same version as CI) |

`npm run build` validates content, builds Astro, then builds the Chinese substring index and the Pagefind index; it
needs no Python, network access or secrets. A local build takes about 10 minutes, inside the 20-minute limit on
the free plan, and produces roughly 5,000 files (the free plan allows 20,000).

Pull requests get preview deployments automatically. CI in `.github/workflows/check.yml` stays the gate: Cloudflare
only builds and serves, and does not run the test suites.

## Any other static host

Run `npm ci && npm run build` and upload `dist/` to the root of the site. `npm run preview` serves the build locally.
