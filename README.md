# 🛒 Zepto Telegram Bot

Automate your Zepto grocery orders via Telegram!

## Flow
1. Send item list to Telegram bot
2. Reply `yes` to add to cart
3. Review cart screenshot
4. Reply `order` to place with COD

## Setup

### 1. Clone the repo
```bash
git clone https://github.com/VijayKakde/zepto-bot
cd zepto-bot
```

### 2. Create virtual environment
```bash
python -m venv venv
venv\Scripts\Activate.ps1  # Windows
pip install playwright python-telegram-bot google-generativeai
playwright install chromium
```

### 3. Setup config
```bash
cp config.example.py config.py
# Fill in your Telegram bot token
```

### 4. One time Zepto setup
```bash
python setup.py
# Login with OTP + select address in browser
```

### 5. Run the bot
```bash
python bot.py
```

## Usage
Send to Telegram bot:
> `3 maggi, 2 amul butter, lays chips`

## Tech Stack
- **python-telegram-bot** — Telegram integration
- **Playwright** — Browser automation
- **Zepto** — Grocery platform

## Files
- `bot.py` — Telegram bot
- `zepto.py` — Playwright automation
- `parser.py` — Item list parser
- `setup.py` — One time login setup