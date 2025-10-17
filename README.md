# Playwright Python Project

A Python application using Playwright for browser automation.

## Project Structure

```
.
├── README.md
├── requirements.txt
├── src/
│   ├── __init__.py
│   └── main.py
├── tests/
│   ├── __init__.py
│   └── test_example.py
└── config/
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

## Development

The project uses:
- `playwright` - Browser automation library
- `pytest` - Testing framework
- `pytest-playwright` - Pytest plugin for Playwright
- `python-dotenv` - Environment variable management
