"""
Authentication management for GitHub using persistent browser context.
"""
import json
import time
from pathlib import Path
from typing import Optional, Tuple
from playwright.sync_api import BrowserContext, Playwright, Browser


class AuthManager:
    """Manages GitHub authentication using Playwright's storage_state API."""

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
        self.storage_state_file = auth_dir / "storage_state.json"

    def needs_authentication(self) -> bool:
        """
        Check if authentication is needed (missing or expired).

        Returns:
            True if authentication is needed, False otherwise
        """
        # Check if auth directory exists
        if not self.auth_dir.exists():
            return True

        # Check if storage state file exists
        if not self.storage_state_file.exists():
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

    def create_context(self, playwright: Playwright, headless: bool = True, storage_state: Optional[str] = None) -> Tuple[Browser, BrowserContext]:
        """
        Create a browser context with optional authentication state loaded.

        Args:
            playwright: Playwright instance
            headless: Whether to run in headless mode
            storage_state: Path to storage state file to load (optional)

        Returns:
            Tuple of (Browser, BrowserContext) with authentication loaded if storage_state provided
        """
        self.auth_dir.mkdir(parents=True, exist_ok=True)

        # Launch browser
        browser = playwright.chromium.launch(headless=headless)

        # Create context with optional storage state
        if storage_state and Path(storage_state).exists():
            context = browser.new_context(storage_state=storage_state)
        else:
            context = browser.new_context()

        return browser, context

    def interactive_login(self, playwright: Playwright, login_url: str = "https://github.com/login") -> bool:
        """
        Perform interactive login by opening a browser for the user.

        Args:
            playwright: Playwright instance
            login_url: URL to navigate to for login

        Returns:
            True if login successful, False otherwise
        """
        print("\n" + "=" * 60)
        print("AUTHENTICATION REQUIRED")
        print("=" * 60)
        print(f"Opening browser for GitHub login...")
        print(f"1. Log in to GitHub in the browser window")
        print(f"2. Complete any 2FA/SSO if required")
        print(f"3. Once logged in, press Enter in this terminal")
        print("=" * 60 + "\n")

        # Create browser context in headed mode (without storage state)
        browser, context = self.create_context(playwright, headless=False)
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
            browser.close()
            return False

        print("\nAuthentication successful!")
        print("Saving authentication state...")

        # Save storage state (cookies, localStorage, etc.)
        context.storage_state(path=str(self.storage_state_file))

        # Save timestamp
        self.save_auth_timestamp()

        # Close the context and browser
        context.close()
        browser.close()

        print("Authentication saved successfully!")

        return True

    def get_authenticated_context(self, playwright: Playwright, headless: bool = True) -> Optional[Tuple[Browser, BrowserContext]]:
        """
        Get an authenticated browser context, performing login if needed.

        Args:
            playwright: Playwright instance
            headless: Whether to run in headless mode after authentication

        Returns:
            Tuple of (Browser, BrowserContext) or None if authentication failed
        """
        # Check if authentication is needed
        if self.needs_authentication():
            # Perform interactive login
            success = self.interactive_login(playwright)
            if not success:
                return None

        # Create context with saved authentication state
        print("Loading saved authentication...")
        browser, context = self.create_context(
            playwright,
            headless=headless,
            storage_state=str(self.storage_state_file)
        )

        return browser, context
