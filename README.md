# Amazon Price Tracker

A small Python script intended to run as a Render Cron Job. It checks one
Amazon product URL and emails an alert when the detected price is below the
configured target.

## Files

- `price_tracker.py` — checks the product page and sends an email alert.
- `requirements.txt` — Python dependencies.
- `render.yaml` — Render Cron Job configuration (runs every 6 hours).
- `.gitignore` — excludes local secrets and Python cache files.

## Deploy

1. Upload these files to a GitHub repository.
2. In Render, choose **New + → Blueprint** and connect the repository.
3. Add these environment variables to the Cron Job:

   - `EMAIL_ADDRESS`: Gmail address used to send alerts.
   - `EMAIL_APP_PASSWORD`: Google App Password (not your normal password).
   - `ALERT_EMAIL`: destination email address.
   - `PRODUCT_URL`: full Amazon product URL.
   - `TARGET_PRICE`: numeric target price, e.g. `15000`.

4. Deploy and inspect the Cron Job logs.

## Notes

- The schedule in `render.yaml` is every 6 hours and uses UTC.
- Amazon may block automated requests or change its page structure. Price
  extraction is not guaranteed; check the logs if no price is found.
- This version sends an email on every scheduled run while the price is below
  the target. It does not suppress repeat alerts.
- Never commit email credentials or other secrets to GitHub.
