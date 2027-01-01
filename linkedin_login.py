
from playwright.sync_api import sync_playwright
from pathlib import Path

SESSION_FILE = "session.json"


def linkedin_login():

    with sync_playwright() as p:

        print("Opening LinkedIn browser...")

        browser = p.chromium.launch(
            headless=False
        )

        context = browser.new_context()

        page = context.new_page()

        # Open LinkedIn login page
        page.goto(
            "https://www.linkedin.com/login",
            wait_until="domcontentloaded"
        )

        print("\nPlease log in to LinkedIn manually.")
        print("Complete any security verification if required.")

        input("\nAfter successful login, return here and press ENTER...")

        # Check whether login was successful
        if "linkedin.com" not in page.url:
            print("LinkedIn login could not be verified.")
            browser.close()
            return

        # Save browser session
        context.storage_state(path=SESSION_FILE)

        print("\nLinkedIn session saved successfully!")
        print(f"Session file: {SESSION_FILE}")

        browser.close()


if __name__ == "__main__":
    linkedin_login()
