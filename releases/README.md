# Releases

Each zip is a complete, deployable copy of the website (`public/` folder). Secrets (`api/config.php`) and
booking data are never included.

| Version | Date | Notes |
|---|---|---|
| 1.0.0 | 2026-12-14 | First stable release. Home page, 6 SEO landing pages, photo gallery (15 photos, 9 with Instagram links), enquiry forms with Telegram alerts, admin page. Live on queenssalonacademy.com. |

## Make a new release
```bash
tools/build_release.sh 1.1.0
```
## Deploy a release
Extract the zip into `public_html` on Hostinger, overwriting files. Do NOT leave the .zip itself in `public_html`
(it would be publicly downloadable); delete it after extracting.
