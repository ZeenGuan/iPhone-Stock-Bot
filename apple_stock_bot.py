"""
Apple store stock watcher and auto add to bag

Usage
1  Copy the exact product URL for the fully configured iPhone you want
   Example  https://www.apple.com/au/shop/buy-iphone/iphone-17-pro
   Make sure the url reaches the final page where the Add to Bag button would appear

2  Create a .env file based on .env.example
   PRODUCT_URL=...
   SLACK_WEBHOOK_URL=... optional
   CHECK_INTERVAL_SECONDS=60 optional default 60
   USER_DATA_DIR=./apple_profile optional for persistent session

3  Install
   pip install -r requirements.txt
   python -m playwright install

4  Run
   python apple_stock_bot.py
"""

import os
import time

from dotenv import load_dotenv
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError
import requests

load_dotenv()

PRODUCT_URL = os.getenv("PRODUCT_URL", "").strip()
SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "").strip()
CHECK_INTERVAL_SECONDS = int(os.getenv("CHECK_INTERVAL_SECONDS", "60"))
USER_DATA_DIR = os.getenv("USER_DATA_DIR", "./apple_profile")

# Optional store search and watch continue
STORE_SEARCH = os.getenv("STORE_SEARCH", "").strip()  # e.g. 3032 or suburb name
WATCH_CONTINUE = os.getenv("WATCH_CONTINUE", "0").strip().lower() in {"1", "true", "yes"}


def notify(msg: str) -> None:
    print(msg, flush=True)
    if SLACK_WEBHOOK_URL:
        try:
            requests.post(SLACK_WEBHOOK_URL, json={"text": msg}, timeout=10)
        except Exception as e:
            print(f"Slack notify failed  {e}")


def ensure_inputs() -> None:
    if not PRODUCT_URL:
        raise SystemExit("Please set PRODUCT_URL in .env to the final configured product page")
    if not PRODUCT_URL.startswith("https"):
        raise SystemExit("PRODUCT_URL looks invalid")


# Availability modal helpers
def open_availability_modal(page) -> bool:
    """Open the iPhone Availability modal by clicking Check another store if present."""
    try:
        page.get_by_role("link", name="Check another store").click(timeout=5000)
        return True
    except Exception:
        try:
            page.get_by_role("button", name="Check another store").click(timeout=5000)
            return True
        except Exception:
            return False


def wait_for_continue_enabled(page) -> bool:
    """Wait until the Continue button in the availability modal becomes enabled.
    Optionally type a postcode or suburb into the search box.
    """
    try:
        dialog = page.get_by_role("dialog", name="iPhone Availability")
        dialog.wait_for(state="visible", timeout=15000)

        print("已打开 iPhone Availability 弹窗，开始检查 Continue 按钮...", flush=True)

        if STORE_SEARCH:
            try:
                search_box = dialog.get_by_role("textbox").first
                search_box.fill(STORE_SEARCH)
                search_box.press("Enter")
            except Exception:
                pass

        # poll for enabled Continue up to 30s
        found = False
        for _ in range(30):
            try:
                btn = dialog.get_by_role("button", name="Continue")
                if not found:
                    print("检测到 Continue 按钮存在", flush=True)
                    found = True
                if btn.is_enabled():
                    print("Continue 按钮已可点击！", flush=True)
                    btn.click()
                    page.wait_for_timeout(5000)
                    return True
            except Exception:
                pass
            page.wait_for_timeout(1000)
        print("Continue 按钮存在但始终不可点击", flush=True)
        return False
    except PlaywrightTimeoutError:
        print("未能找到 Continue 按钮或弹窗超时", flush=True)
        return False


def run_once(pw) -> bool:
    context = pw.chromium.launch_persistent_context(
        user_data_dir=USER_DATA_DIR,
        headless=False,
        viewport={"width": 1280, "height": 900},
        args=["--disable-blink-features=AutomationControlled"],
    )
    page = context.new_page()
    try:
        page.goto(PRODUCT_URL, wait_until="domcontentloaded", timeout=60000)

        # watch the availability modal first if enabled
        if WATCH_CONTINUE:
            if open_availability_modal(page):
                if wait_for_continue_enabled(page):
                    notify("有货啦 ✅ iPhone Availability 弹窗里的 Continue 按钮可以点击！快去下单！")
                    return True
                else:
                    print("Continue 按钮还不能点，没有货…", flush=True)
                    return False

        # queue or splash handling
        blocked_texts = ["You are in line", "Please wait", "Session timed out"]
        for t in blocked_texts:
            try:
                page.get_by_text(t, exact=False).first.wait_for(state="visible", timeout=3000)
                notify("Blocked by queue or waiting page  will retry")
                return False
            except PlaywrightTimeoutError:
                pass

        print("Continue 按钮还不能点，没有货…", flush=True)
        return False
    finally:
        try:
            page.close()
        except Exception:
            pass
        context.close()


def main() -> None:
    ensure_inputs()
    print(f"Watching {PRODUCT_URL}", flush=True)
    with sync_playwright() as pw:
        while True:
            try:
                if run_once(pw):
                    break
            except Exception as e:
                print(f"Run error  {e}", flush=True)
            time.sleep(CHECK_INTERVAL_SECONDS)


if __name__ == "__main__":
    main()