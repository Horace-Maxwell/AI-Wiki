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

`npm run build` validates the content, prepares the browser Python runtime, builds Astro and generates the Chinese substring and Pagefind indexes. The build needs no site credentials or separate Python installation. For a clean build, allow network access for `npm ci` and for [the browser package step](../scripts/copy-pyodide.mjs). It reads the installed Pyodide lockfile and checks each wheel against the expected SHA-256. With this lockfile, NumPy, pandas and three other wheels are needed. Missing or mismatched wheels are fetched from jsDelivr. Afterward, the site serves them locally. To rebuild offline keep the installed Node packages and the matching wheel cache in `public/pyodide/`.

For this repository the `main` push starts the Workers build and GitHub Actions separately. Verify the exact commit on both. Record the resulting `Workers Builds: ai-wiki` check and the workflow jobs. Verify the [live site](https://ai-wiki.horace-maxwell-dong.workers.dev/en/) with `npm run test:production` from the corresponding checkout. A working page by itself can belong to a previous deployment. Check the response for a new fingerprinted asset as well as `/en/` and `/zh/`. Keep the last known good revision and its build available. If a rollback is needed, restore the approved known-good version, recheck its assets and record the revision actually serving traffic.

[The build wrapper](../scripts/astro.mjs) sets a default 4,096 MiB heap limit for Astro unless `NODE_OPTIONS` already sets one. Actual usage varies. To inspect the output before deploying, run `find dist -type f | wc -l` and `du -sh dist`, then compare the result with the hosting account’s limits.

### Check the published paper edition

Check the Workers result on the intended commit first. Use `npm run test:production` to exercise the live reader, including its prediction controls and paper math. To check the files themselves, use the following commands with the same built checkout. The first command expects an existing static preview on the specified loopback port.

```sh
node scripts/check-paper-delivery.mjs --port=4421
node scripts/check-paper-delivery.mjs --production
```

The script reads both indexes, 400 guides, 400 notebooks, their shared offline ZIP and the first-party script and style references. It checks all 32 reading paths, step controls, TeX annotations, notebook identities and the ZIP checksum list. It never executes downloaded code. The comparison script's fingerprint is included in the output. The live notebook must match its own ZIP entry byte for byte. Host-specific PNG encoding can differ from a local build. In that case the check still compares image names and dimensions, text, math, metadata and code against the local version. Use the reported count of byte-identical notebooks to decide whether to compare image pixels separately. Keep the last good deployment while investigating any mismatch.

## Any other static host

Run `npm ci && npm run build` and upload `dist/` to the root of the site. `npm run preview` serves the build locally.
