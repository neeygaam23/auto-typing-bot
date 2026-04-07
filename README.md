# Monkeytype Bot

A Selenium-based typing bot for Monkeytype that attaches to Chrome through remote debugging.

## What this project contains

- `monkeytype_bot.py`: Main bot script.
- `start_bot.bat`: One-click launcher for Windows.

## Shortcut keys

- **F8**: Start typing / Pause typing (toggle)
- **Ctrl + C**: Stop the bot and exit

## Quick start (Windows)

1. Open the project folder.
2. Double-click `start_bot.bat`.
3. Chrome will open Monkeytype.
4. Make sure Monkeytype is ready (mode/settings/language you want).
5. Press **F8** to start typing.
6. Press **F8** again any time to pause.
7. Press **Ctrl + C** in the terminal window to fully stop the bot.

## Full setup instructions

### 1. Requirements

- Windows
- Google Chrome installed
- Python 3.10+ recommended
- A Python virtual environment at:
  - `.venv\Scripts\activate.bat`

### 2. Install dependencies

If not installed yet, open a terminal in this folder and run:

```bat
.venv\Scripts\activate
pip install selenium pynput
```

### 3. Run the bot

Use either method:

- Method A (recommended): double-click `start_bot.bat`
- Method B (terminal):

```bat
start_bot.bat
```

What the batch file does:

- Activates `.venv`
- Starts Chrome with remote debugging (`127.0.0.1:9222`)
- Opens Monkeytype
- Launches the Python bot

## How to use correctly

1. After start, wait for the terminal message that the bot is running.
2. Keep the Monkeytype tab/window focused.
3. Press **F8** to begin typing.
4. If needed, click inside the Monkeytype typing area once.
5. Use **F8** to pause/resume at any time.
6. Use **Ctrl + C** to stop and close the bot process.

## Turn off / stop the bot

To turn it off completely:

1. Click the terminal where the bot is running.
2. Press **Ctrl + C**.
3. Wait for the "Bot stopped by user" / detach message.

Optional cleanup:

- You can close Chrome manually after stopping.

## Optional environment variables

You can set these before running `start_bot.bat`:

- `TARGET_WPM` (default: `380`, minimum enforced: `330`)
- `AUTO_START_TYPING` (`1` to auto-start, default is off)
- `FAST_MODE` (`1` on, default on)
- `WORD_LOG` (`1` to print each word)
- `CHROME_DEBUG_PORT` (default: `9222`)
- `CHROME_PROFILE_DIR` (example: `Default`, `Profile 1`)
- `CHROME_USER_DATA` (automation profile folder)
- `CHROME_KILL_EXISTING` (`1` closes running Chrome first)

Example:

```bat
set TARGET_WPM=350
set AUTO_START_TYPING=1
start_bot.bat
```

## Troubleshooting

### Virtual environment not found

If you see:

`[ERROR] Virtual environment not found at .venv\Scripts\activate.bat`

Create a virtual environment:

```bat
python -m venv .venv
.venv\Scripts\activate
pip install selenium pynput
```

### Bot says it cannot attach to Chrome

- Start with `start_bot.bat` (not only `python monkeytype_bot.py`)
- Ensure no firewall or policy blocks Chrome remote debugging
- Confirm port `9222` is available

### Bot waits and does not type

- Ensure the URL is `monkeytype.com`
- Click inside the typing area
- Press **F8** to enable typing

## Important note

Use this project responsibly and only where it is allowed.
