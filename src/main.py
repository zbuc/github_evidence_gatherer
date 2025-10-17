"""
Main application module for Playwright automation.
"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, Page, Browser


def run(playwright):
    """
    Main function to run Playwright automation.

    Args:
        playwright: Playwright instance
    """
    # Launch browser
    browser: Browser = playwright.chromium.launch(headless=True)
    context = browser.new_context()
    page: Page = context.new_page()

    # Example: Navigate to a website
    page.goto("https://example.com")
    print(f"Page title: {page.title()}")

    # Add your automation logic here

    # Create output directory if it doesn't exist
    output_dir = Path("out")
    output_dir.mkdir(exist_ok=True)

    # Export page as PDF
    pdf_path = output_dir / "output.pdf"
    page.pdf(path=str(pdf_path))
    print(f"PDF saved to: {pdf_path}")

    # Cleanup
    context.close()
    browser.close()


def main():
    """Entry point for the application."""
    with sync_playwright() as playwright:
        run(playwright)


if __name__ == "__main__":
    main()
