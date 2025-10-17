# GitHub Evidence Gatherer

A Python application that exports authenticated GitHub pages to PDF using Playwright for browser automation.

## Project Structure

```
.
├── README.md
├── requirements.txt
├── src/
│   ├── __init__.py
│   ├── main.py           # Main application
│   └── auth.py           # Authentication manager
├── tests/
│   ├── __init__.py
│   └── test_example.py
├── config/
│   └── auth_data/        # Authentication state (gitignored)
└── out/                  # PDF output directory (gitignored)
```

## Setup

1. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Install Playwright browsers:
```bash
playwright install
```

## Usage

### Creating a URL List

Create a text file with GitHub URLs you want to export (one URL per line):

```txt
# urls.txt - Example URL list

# Repository pages
https://github.com/microsoft/playwright-python
https://github.com/anthropics/anthropic-sdk-python

# Issues
https://github.com/microsoft/playwright-python/issues/1234

# Pull Requests
https://github.com/microsoft/playwright-python/pull/567

# Private repositories (requires authentication)
https://github.com/your-org/private-repo
```

### Running the Application

```bash
python src/main.py --urls urls.txt
# or using short flag:
python src/main.py -u urls.txt
```

The application will:
1. Validate all URLs are GitHub URLs
2. Authenticate with GitHub (if needed)
3. Visit each URL in an authenticated browser context
4. Export each page as a PDF with a descriptive filename
5. Automatically retry any failed URLs up to 3 times
6. Save all PDFs to the `out/` directory
7. Display a summary with success/failure statistics and retry counts

### First Run - GitHub Authentication

On the first run, the application will:
1. Open a Chromium browser window
2. Navigate to GitHub's login page
3. Wait for you to complete authentication
4. Save your authentication state (cookies, session data)
5. Close the login browser
6. Reopen in headless mode to process URLs

**Steps:**
1. Run `python src/main.py --urls urls.txt`
2. A browser window will open to GitHub's login page
3. Log in to GitHub (including 2FA/SSO if required)
4. Once logged in, return to the terminal and press Enter
5. The browser will close and your authentication will be saved to `config/auth_data/storage_state.json`
6. A new headless browser will open and process all URLs with your authentication

**Subsequent Runs:**
- The application will run in headless mode using your saved authentication
- Authentication state is loaded from `config/auth_data/storage_state.json`
- Authentication expires after 7 days, then you'll be prompted to re-authenticate
- Authentication data is automatically excluded from git (via `.gitignore`)

**Manual Re-authentication:**
If you need to re-authenticate (e.g., changed password), delete the auth directory:
```bash
rm -rf config/auth_data
```

## Testing

Run tests with pytest:
```bash
pytest tests/
```

Run tests with browser visible:
```bash
pytest tests/ --headed
```

Run tests in a specific browser:
```bash
pytest tests/ --browser firefox
```

## Features

- **Batch Processing**: Process multiple GitHub URLs from a text file
  - One URL per line, with support for comments and empty lines
  - Automatic validation of GitHub URLs
  - Detailed progress reporting and error handling
  - **Automatic Retry**: Failed URLs are automatically retried up to 3 times
  - Summary shows retry statistics and lists permanently failed URLs

- **Smart PDF Naming**: PDFs are automatically named based on the URL structure
  - Example: `https://github.com/user/repo` → `github_user_repo.pdf`
  - Example: `https://github.com/user/repo/issues/123` → `github_user_repo_issues_123.pdf`

- **GitHub Authentication**: Persistent authentication using browser state
  - Interactive login with support for 2FA and SSO
  - 7-day authentication expiry with automatic re-authentication prompts
  - Secure credential storage (never stored in code)
  - Access private repositories and authenticated-only content

- **PDF Export**: Automatically exports pages to PDF (Chrome print-to-PDF quality)
  - Waits for page to fully load before exporting
  - High-quality rendering matching browser print-to-PDF
  - **Pull Request Enhancement**: Automatically clicks "View details" button on PR pages to expand merge details before capturing

- **Headless Operation**: Runs in headless mode after initial authentication
- **Persistent Sessions**: Uses Playwright's storage_state API to save and restore authentication
  - Saves cookies, localStorage, and session data
  - More reliable than persistent contexts for authentication persistence

## Development

The project uses:
- `playwright` - Browser automation library
- `pytest` - Testing framework
- `pytest-playwright` - Pytest plugin for Playwright
- `python-dotenv` - Environment variable management

### Key Components

- `src/auth.py` - `AuthManager` class handles:
  - Authentication state persistence using storage_state API
  - Saves and loads cookies, localStorage, and session data
  - Expiration checking (configurable, default 7 days)
  - Interactive login flow
  - Browser and context lifecycle management

- `src/main.py` - Main application that:
  - Parses command-line arguments for URL file input
  - Validates GitHub URLs and filters invalid ones
  - Uses `AuthManager` to get authenticated context
  - Processes multiple URLs in batch with progress tracking
  - Automatically retries failed URLs up to 3 times
  - Automatically clicks "View details" on PR pages to expand merge information
  - Generates smart filenames from URL structure
  - Exports pages to PDF in the `out/` directory
  - Provides detailed summary including retry statistics and permanently failed URLs
