# Playwright Python Project

A Python application using Playwright for browser automation.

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

Run the main application:
```bash
python src/main.py
```

### First Run - GitHub Authentication

On the first run, the application will:
1. Open a Chromium browser window
2. Navigate to GitHub's login page
3. Wait for you to complete authentication
4. Keep the browser open while running (to preserve session)
5. Save your authentication state for future runs

**Steps:**
1. Run `python src/main.py`
2. A browser window will open to GitHub's login page
3. Log in to GitHub (including 2FA/SSO if required)
4. Once logged in, return to the terminal and press Enter
5. The script will continue with the browser visible (for the first run only)
6. Your authentication will be saved in `config/auth_data/`

**Subsequent Runs:**
- The application will run in headless mode using your saved authentication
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

- **GitHub Authentication**: Persistent authentication using browser state
  - Interactive login with support for 2FA and SSO
  - 7-day authentication expiry with automatic re-authentication prompts
  - Secure credential storage (never stored in code)
- **PDF Export**: Automatically exports pages to PDF (Chrome print-to-PDF quality)
- **Headless Operation**: Runs in headless mode after initial authentication
- **Persistent Context**: Uses Chrome persistent context for reliable session management

## Development

The project uses:
- `playwright` - Browser automation library
- `pytest` - Testing framework
- `pytest-playwright` - Pytest plugin for Playwright
- `python-dotenv` - Environment variable management

### Key Components

- `src/auth.py` - `AuthManager` class handles:
  - Authentication state persistence
  - Expiration checking (configurable, default 7 days)
  - Interactive login flow
  - Persistent browser context management

- `src/main.py` - Main application that:
  - Uses `AuthManager` to get authenticated context
  - Navigates to GitHub pages requiring authentication
  - Exports pages to PDF in the `out/` directory
