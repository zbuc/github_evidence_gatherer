"""
Main application module for Playwright automation.
"""
import argparse
import re
import sys
from pathlib import Path
from typing import List
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright, Page, BrowserContext, Browser
from auth import AuthManager


def is_github_url(url: str) -> bool:
    """
    Validate if a URL is a GitHub URL.

    Args:
        url: URL to validate

    Returns:
        True if valid GitHub URL, False otherwise
    """
    try:
        parsed = urlparse(url)
        return parsed.netloc.lower() in ['github.com', 'www.github.com'] and parsed.scheme in ['http', 'https']
    except Exception:
        return False


def url_to_filename(url: str) -> str:
    """
    Convert a GitHub URL to a valid PDF filename.

    Args:
        url: GitHub URL

    Returns:
        Valid filename for the PDF

    Examples:
        https://github.com/microsoft/playwright -> github_microsoft_playwright.pdf
        https://github.com/user/repo/issues/123 -> github_user_repo_issues_123.pdf
    """
    try:
        parsed = urlparse(url)
        # Remove leading/trailing slashes and replace slashes with underscores
        path = parsed.path.strip('/').replace('/', '_')
        # Remove any characters that aren't alphanumeric, underscore, or hyphen
        path = re.sub(r'[^\w\-]', '_', path)
        # Limit filename length (reserve space for .pdf)
        max_length = 200
        if len(path) > max_length:
            path = path[:max_length]
        # Create filename
        filename = f"github_{path}.pdf" if path else "github_homepage.pdf"
        return filename
    except Exception as e:
        # Fallback to a timestamp-based name
        import time
        return f"github_page_{int(time.time())}.pdf"


def read_urls_from_file(file_path: Path) -> List[str]:
    """
    Read URLs from a text file (one URL per line).

    Args:
        file_path: Path to the file containing URLs

    Returns:
        List of URLs (empty lines and lines starting with # are ignored)
    """
    urls = []
    try:
        with open(file_path, 'r') as f:
            for line_num, line in enumerate(f, 1):
                line = line.strip()
                # Skip empty lines and comments
                if not line or line.startswith('#'):
                    continue
                urls.append(line)
        return urls
    except FileNotFoundError:
        print(f"Error: File not found: {file_path}")
        sys.exit(1)
    except Exception as e:
        print(f"Error reading file {file_path}: {e}")
        sys.exit(1)


def process_url(context: BrowserContext, url: str, output_dir: Path) -> bool:
    """
    Process a single URL: navigate, capture, and save as PDF.

    Args:
        context: Authenticated browser context
        url: GitHub URL to process
        output_dir: Directory to save PDF

    Returns:
        True if successful, False if failed
    """
    page = None
    try:
        # Create a new page for each URL
        page = context.new_page()

        # Navigate to the URL
        page.goto(url, wait_until="networkidle", timeout=30000)
        print(f"  Page title: {page.title()}")

        # For pull requests, click "View details" button if present
        try:
            # Look for the "View details" button
            view_details_button = page.locator('button.js-details-target:has-text("View details")')
            if view_details_button.count() > 0:
                print(f"  Clicking 'View details' button...")
                view_details_button.first.click()
                # Wait for details to expand
                page.wait_for_timeout(1000)
        except Exception as e:
            # Button not found or couldn't be clicked - continue anyway
            print(f"  Note: Could not click 'View details' button (may not be a PR page)")

        # Generate filename from URL
        filename = url_to_filename(url)
        pdf_path = output_dir / filename

        # Export page as PDF
        page.pdf(path=str(pdf_path))
        print(f"  ✓ PDF saved: {pdf_path}")

        # Close the page
        page.close()
        return True

    except Exception as e:
        print(f"  ✗ Error: {e}")
        # Close the page if it was opened
        if page:
            try:
                page.close()
            except:
                pass
        return False


def run(playwright, urls: List[str]):
    """
    Main function to run Playwright automation.

    Args:
        playwright: Playwright instance
        urls: List of GitHub URLs to process
    """
    # Validate URLs
    print(f"\nValidating {len(urls)} URL(s)...")
    valid_urls = []
    invalid_urls = []

    for url in urls:
        if is_github_url(url):
            valid_urls.append(url)
        else:
            invalid_urls.append(url)

    if invalid_urls:
        print(f"\nWarning: {len(invalid_urls)} invalid GitHub URL(s) found and will be skipped:")
        for url in invalid_urls:
            print(f"  - {url}")

    if not valid_urls:
        print("\nError: No valid GitHub URLs to process.")
        return

    print(f"\n{len(valid_urls)} valid GitHub URL(s) to process.\n")

    # Initialize authentication manager
    auth_manager = AuthManager(
        auth_dir=Path("config/auth_data"),
        auth_expiry_days=7  # Re-authenticate after 7 days
    )

    # Get authenticated context (will prompt for login if needed)
    print("Authenticating with GitHub...")
    result = auth_manager.get_authenticated_context(
        playwright,
        headless=True
    )

    if not result:
        print("Authentication failed. Exiting.")
        return

    browser, context = result

    # Create output directory if it doesn't exist
    output_dir = Path("out")
    output_dir.mkdir(exist_ok=True)

    # Process each URL with retry logic
    max_retries = 3
    successful = 0
    failed_urls = []
    retry_count = 0

    # Initial pass
    print("\n" + "="*60)
    print("PROCESSING URLs")
    print("="*60)

    for idx, url in enumerate(valid_urls, 1):
        print(f"\n[{idx}/{len(valid_urls)}] Processing: {url}")
        if process_url(context, url, output_dir):
            successful += 1
        else:
            failed_urls.append(url)

    # Retry failed URLs up to max_retries times
    attempt = 1
    while failed_urls and attempt <= max_retries:
        print(f"\n" + "="*60)
        print(f"RETRY ATTEMPT {attempt}/{max_retries} ({len(failed_urls)} URLs)")
        print("="*60)

        urls_to_retry = failed_urls.copy()
        failed_urls = []
        retry_count += len(urls_to_retry)

        for idx, url in enumerate(urls_to_retry, 1):
            print(f"\n[Retry {attempt}][{idx}/{len(urls_to_retry)}] Processing: {url}")
            if process_url(context, url, output_dir):
                successful += 1
            else:
                failed_urls.append(url)

        attempt += 1

    # Cleanup
    context.close()
    browser.close()

    # Print summary
    print(f"\n{'='*60}")
    print(f"SUMMARY")
    print(f"{'='*60}")
    print(f"Total URLs: {len(valid_urls)}")
    print(f"Successful: {successful}")
    print(f"Failed: {len(failed_urls)}")
    if retry_count > 0:
        print(f"Total retry attempts: {retry_count}")
    print(f"Output directory: {output_dir.absolute()}")

    if failed_urls:
        print(f"\nPermanently failed URLs ({len(failed_urls)}):")
        for url in failed_urls:
            print(f"  - {url}")

    print(f"{'='*60}\n")


def main():
    """Entry point for the application."""
    parser = argparse.ArgumentParser(
        description="GitHub Evidence Gatherer - Export GitHub pages to PDF",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python src/main.py --urls urls.txt
  python src/main.py -u my_github_urls.txt

URL file format:
  - One URL per line
  - Lines starting with # are treated as comments
  - Empty lines are ignored
        """
    )

    parser.add_argument(
        '--urls', '-u',
        type=str,
        required=True,
        metavar='FILE',
        help='Path to text file containing GitHub URLs (one per line)'
    )

    args = parser.parse_args()

    # Read URLs from file
    urls_file = Path(args.urls)
    urls = read_urls_from_file(urls_file)

    if not urls:
        print(f"Error: No URLs found in {urls_file}")
        sys.exit(1)

    # Run the automation
    with sync_playwright() as playwright:
        run(playwright, urls)


if __name__ == "__main__":
    main()
