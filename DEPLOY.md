# Putting Queen's Salon & Academy online (Hostinger)

Everything inside the `public/` folder is the website. You upload the **contents** of `public/`
to Hostinger's `public_html` folder.

## 1. Buy/choose a hosting plan
- Hostinger -> Hosting -> a **Web / Premium or Business** plan (PHP + free SSL).
- At checkout, connect your existing domain `queenssalonacademy.com` (or add it later in hPanel).

## 2. Connect the domain
- hPanel -> Websites -> Add website -> use existing domain `queenssalonacademy.com`.
- If the domain is registered at Hostinger too, DNS is set automatically. Wait up to a few hours.

## 3. Upload the site
1. hPanel -> File Manager -> `public_html` (delete the default placeholder file if there is one).
2. Upload everything **inside** `public/` (not the `public` folder itself), including hidden files
   `.htaccess` (root, `api/` and `api/data/`). In File Manager turn on "Show hidden files".
   Easiest: zip the contents of `public/`, upload the zip, then "Extract" in `public_html`.
3. Confirm you can see `public_html/index.html`, `public_html/api/`, `public_html/admin/`.

## 4. Turn on HTTPS
hPanel -> Security -> SSL -> install the free SSL for the domain. The `.htaccess` then forces https.

## 5. Create the private settings file
1. In `public_html/api/`, copy `config.sample.php` to **`config.php`**.
2. Edit it: set `admin_password` (long, random, not used anywhere else), then fill ONE notification:
   - `notify_email` - simplest, works immediately, or
   - Twilio WhatsApp fields (`twilio_sid`, `twilio_token`, `twilio_from`, `owner_phone`), and/or
   - Telegram or webhook.
3. `config.php` is blocked from the web by `api/.htaccess`. Never share or commit it.

## 6. Test (do this before telling anyone)
- Open `https://queenssalonacademy.com` and submit a test booking.
- Open `https://queenssalonacademy.com/admin/`, log in, check the booking appears. Mark it `contacted`.
- Confirm the owner got the alert. Then delete the test booking row by setting it to `cancelled`.
- Check these show a blank page / "Forbidden", NOT file contents:
  `/api/config.php`, `/api/lib.php`, `/api/data/bookings.php`

## 7. Google
- Add the site in Google Search Console, submit `https://queenssalonacademy.com/sitemap.xml`.
- Add the website link to both Google Business Profiles (Naubasta and Krishna Nagar) and Instagram bio.

## Backups
Bookings are stored in `public_html/api/data/bookings.php`. Download it from File Manager now and then,
or enable Hostinger's automatic backups.

## Run locally (for edits)
    php -S localhost:8000 -t public
Then open http://localhost:8000. Local admin: http://localhost:8000/admin/

## Older alternatives
`_alt-python-backend/` holds the earlier Python/Docker/Render version. It is not used with Hostinger.
