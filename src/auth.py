"""
Authentication management for GitHub using persistent browser context.
"""
import json
import time
from pathlib import Path
from typing import Optional
from playwright.sync_api import BrowserContext, Playwright


class AuthManager:
    """Manages GitHub authentication using persistent browser context."""

    def __init__(self, auth_dir: Path = Path("config/auth_data"), auth_expiry_days: int = 7):
        """
        Initialize the AuthManager.

        Args:
            auth_dir: Directory to store authentication data
            auth_expiry_days: Number of days before auth expires (default: 7)
        """
        self.auth_dir = auth_dir
        self.auth_expiry_days = auth_expiry_days
        self.timestamp_file = auth_dir / "auth_timestamp.json"

    def needs_authentication(self) -> bool:
        """
        Check if authentication is needed (missing or expired).

        Returns:
            True if authentication is needed, False otherwise
        """
        # Check if auth directory exists
        if not self.auth_dir.exists():
            return True

        # Check if timestamp file exists
        if not self.timestamp_file.exists():
            return True

        # Check if authentication is expired
        try:
            with open(self.timestamp_file, 'r') as f:
                data = json.load(f)
                auth_timestamp = data.get('timestamp', 0)
                current_time = time.time()
                age_days = (current_time - auth_timestamp) / (24 * 60 * 60)

                if age_days > self.auth_expiry_days:
                    print(f"Authentication expired ({age_days:.1f} days old)")
                    return True

                print(f"Using saved authentication ({age_days:.1f} days old)")
                return False
        except (json.JSONDecodeError, KeyError):
            return True

    def save_auth_timestamp(self):
        """Save the current timestamp as the authentication time."""
        self.auth_dir.mkdir(parents=True, exist_ok=True)
        with open(self.timestamp_file, 'w') as f:
            json.dump({'timestamp': time.time()}, f)

    def create_context(self, playwright: Playwright, headless: bool = True) -> BrowserContext:
        """
        Create a persistent browser context with authentication.

        Args:
            playwright: Playwright instance
            headless: Whether to run in headless mode

        Returns:
            BrowserContext with authentication loaded
        """
        self.auth_dir.mkdir(parents=True, exist_ok=True)

        context = playwright.chromium.launch_persistent_context(
            user_data_dir=str(self.auth_dir),
            headless=headless
        )

        return context

    def interactive_login(self, playwright: Playwright, login_url: str = "https://github.com/login") -> Optional[BrowserContext]:
        """
        Perform interactive login by opening a browser for the user.

        Args:
            playwright: Playwright instance
            login_url: URL to navigate to for login

        Returns:
            Authenticated BrowserContext or None if login failed
        """
        print("\n" + "=" * 60)
        print("AUTHENTICATION REQUIRED")
        print("=" * 60)
        print(f"Opening browser for GitHub login...")
        print(f"1. Log in to GitHub in the browser window")
        print(f"2. Complete any 2FA/SSO if required")
        print(f"3. Once logged in, press Enter in this terminal")
        print("=" * 60 + "\n")

        # Create persistent context in headed mode
        context = self.create_context(playwright, headless=False)
        page = context.new_page()

        # Navigate to login page
        page.goto(login_url)

        # Wait for user to complete login
        input("\nPress Enter after you've successfully logged in to GitHub...")

        # Verify login by checking if we can access a protected page
        page.goto("https://github.com/settings/profile")

        # Check if we're actually logged in
        if "login" in page.url:
            print("\nWarning: Login may not have been successful. Please try again.")
            context.close()
            return None

        print("\nAuthentication successful!")

        # Save timestamp
        self.save_auth_timestamp()

        # Return the authenticated context - don't close it
        return context

    def get_authenticated_context(self, playwright: Playwright, headless: bool = True) -> Optional[BrowserContext]:
        """
        Get an authenticated browser context, performing login if needed.

        Args:
            playwright: Playwright instance
            headless: Whether to run in headless mode after authentication

        Returns:
            Authenticated BrowserContext or None if authentication failed
        """
        # Check if authentication is needed
        if self.needs_authentication():
            # Interactive login returns an authenticated context
            # We keep this context open so the session persists for the first run
            context = self.interactive_login(playwright)
            if not context:
                return None

            print("Using authenticated session (browser will remain visible for first run)...")
            return context

        # For subsequent runs with saved auth, use the requested headless mode
        return self.create_context(playwright, headless=headless)
