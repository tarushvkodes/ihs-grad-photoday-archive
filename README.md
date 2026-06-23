# Independence HS Graduation PhotoDay Archive Notes

This repository documents the repeatable workflow used to inspect and archive the public PhotoDay galleries for Independence High School graduation galleries.

It contains:

- scripts for resolving a gallery code, building a manifest, downloading watermarked originals, and copying browser-favorited images into their own folder;
- notes on how PhotoDay gallery timing was estimated from prior years;
- lightweight run reports and summaries.

It intentionally does **not** contain the downloaded photos or full URL manifests. The downloaded images are large, and the manifests contain direct CDN URLs back to individual student-photo assets.

## Gallery codes used

| Year | Gallery code | Notes |
| --- | --- | --- |
| 2023 | `IHSGRAD23` | Download completed cleanly. |
| 2024 | `IHSGRAD24` | One PhotoDay CDN original returned an error during the original run. |
| 2025 | `IHSGRAD25` | Used for timing comparison before the 2026 gallery opened. |
| 2026 | `IHSGRAD26` | Downloaded after the gallery opened on June 23, 2026. |

## Quick start

From a local working directory:

```sh
python3 scripts/resolve_gallery.py IHSGRAD26
python3 scripts/build_manifest.py IHSGRAD26
python3 scripts/download_gallery.py IHSGRAD26
```

That creates:

- `IHSGRAD26-job.json`
- `IHSGRAD26-manifest.json`
- `IHSGRAD26/`
- `IHSGRAD26-download-report.json`

To copy a set of favorites after collecting the favorite filenames from the browser:

```sh
python3 scripts/copy_favorites.py IHSGRAD26 favorites/IHSGRAD26-favorites-names.json
```

## How the workflow works

PhotoDay’s gallery web app calls a public JSON API. A gallery code such as `IHSGRAD26` can be resolved to a job ID, and that job ID can then be paged for photo metadata.

The important API calls are:

```text
GET https://my.photoday.com/prod/jobs/resolve_by?gallery_path=IHSGRAD26
GET https://my.photoday.com/prod/jobs/<job_id>/photos?page=1&per_page=1000
```

The photo objects include `image_filename`, `image_url_watermarked`, `width`, `height`, and `id`. The scripts download `image_url_watermarked`, which is the best publicly available watermarked original URL exposed by the gallery app.

## Favorites workflow

Favorites were tied to the logged-in/browser session on PhotoDay. The browser UI showed `Favorites (161)` for `IHSGRAD26`.

The in-browser collection step looked at the filtered favorites grid and collected each visible `<img alt="...jpg">` filename. Those 161 filenames were then copied from the already-downloaded `IHSGRAD26/` folder into `IHSGRAD26-favorites/`.

See [docs/favorites.md](docs/favorites.md) for the browser snippet and copy command.

## Timing finding

Prior galleries did not appear exactly 72 hours after graduation. Based on the available PhotoDay `opened_at` fields and official graduation schedules, earlier galleries appeared roughly 3 to 8 days after the ceremony, with 2025 landing around 5 days and 7 hours after ceremony start.

For 2026, PhotoDay reported:

```text
opened_at = 2026-06-23T06:37:43.446Z
```

That is June 23, 2026 at 2:37 AM ET.

See [docs/timing-analysis.md](docs/timing-analysis.md) for the details.

## Privacy / repo hygiene

This repo is safe to make public because it excludes:

- downloaded photo folders;
- direct-image URL manifests;
- authentication/session cookies;
- browser-local account state.

If you rerun the scripts, keep `*-manifest.json` local unless you intentionally want to expose direct CDN URLs.

