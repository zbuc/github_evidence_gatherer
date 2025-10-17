"""
Example test file using pytest-playwright.
"""
import pytest
from playwright.sync_api import Page, expect


def test_example(page: Page):
    """Example test that navigates to example.com."""
    page.goto("https://example.com")
    expect(page).to_have_title("Example Domain")

    # Example: Check for heading
    heading = page.locator("h1")
    expect(heading).to_be_visible()
