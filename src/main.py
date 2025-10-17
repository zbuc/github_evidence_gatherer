"""
Main application module for Playwright automation.
"""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright, Page, BrowserContext
from auth import AuthManager


def run(playwright):
    """
    Main function to run Playwright automation.

    Args:
        playwright: Playwright instance
    """
    # Initialize authentication manager
    auth_manager = AuthManager(
        auth_dir=Path("config/auth_data"),
        auth_expiry_days=7  # Re-authenticate after 7 days
    )

    # Get authenticated context (will prompt for login if needed)
    context: BrowserContext = auth_manager.get_authenticated_context(
        playwright,
        headless=True
    )

    if not context:
        print("Authentication failed. Exiting.")
        return

    page: Page = context.new_page()

    # Example: Navigate to a GitHub page that requires authentication
    # Change this URL to your target GitHub page
    page.goto("https://github.com/settings/profile")
    print(f"Page title: {page.title()}")

    # Add your automation logic here
    # You can now access any GitHub pages that require authentication

    # Create output directory if it doesn't exist
    output_dir = Path("out")
    output_dir.mkdir(exist_ok=True)

    # Export page as PDF
    pdf_path = output_dir / "output.pdf"
    page.pdf(path=str(pdf_path))
    print(f"PDF saved to: {pdf_path}")

    # Cleanup
    context.close()


def main():
    """Entry point for the application."""
    with sync_playwright() as playwright:
        run(playwright)


if __name__ == "__main__":
    main()
