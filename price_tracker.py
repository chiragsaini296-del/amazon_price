from curl_cffi import requests
import yagmail
from bs4 import BeautifulSoup
from decimal import Decimal, InvalidOperation
import os
import re
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def get_price(url):
    try:
        response = requests.get(
            url=url,
            impersonate="chrome",
            timeout=30,
            headers={"Accept-Language": "en-IN,en;q=0.9"}
        )
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "html.parser")

        price_element = soup.select_one("span.a-price span.a-offscreen")

        if price_element:
            price_text = price_element.get_text(strip=True)
        else:
            whole = soup.select_one("span.a-price-whole")
            fraction = soup.select_one("span.a-price-fraction")

            if not whole:
                logging.error(
                    "Price not found. Amazon may have blocked the request "
                    "or changed the page layout."
                )
                return None

            price_text = whole.get_text(strip=True)
            if fraction:
                price_text += "." + fraction.get_text(strip=True)

        # Keep digits and decimal points; discard currency symbols/commas.
        cleaned = re.sub(r"[^0-9.]", "", price_text)

        try:
            return Decimal(cleaned)
        except InvalidOperation:
            logging.error("Could not parse price text: %s", price_text)
            return None

    except Exception:
        logging.exception("Could not retrieve product price")
        return None


def send_email(message):
    email = os.environ["EMAIL_ADDRESS"]
    app_password = os.environ["EMAIL_APP_PASSWORD"]
    recipient = os.environ["ALERT_EMAIL"]

    with yagmail.SMTP(email, app_password) as yag:
        yag.send(
            to=recipient,
            subject="Amazon Price Alert",
            contents=message
        )

    logging.info("Email notification sent.")


def main():
    url = os.environ["PRODUCT_URL"].strip()
    target = Decimal(os.environ["TARGET_PRICE"].strip())

    logging.info("Checking product price...")
    current_price = get_price(url)

    if current_price is None:
        logging.error("Price check failed; no email sent.")
        return

    logging.info("Current price: %s", current_price)
    logging.info("Target price: %s", target)

    if current_price < target:
        message = (
            "Good news! The product price is below your target.\n\n"
            f"Current price: {current_price}\n"
            f"Target price: {target}\n\n"
            f"Product link: {url}"
        )
        send_email(message)
        logging.info("Price is below target; alert sent.")
    else:
        logging.info("Price is not below target; waiting for next check.")


if __name__ == "__main__":
    main()
