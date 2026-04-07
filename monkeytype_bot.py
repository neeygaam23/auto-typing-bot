import time
import os
import threading

from selenium import webdriver
from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from pynput.keyboard import Controller, GlobalHotKeys


# Global keyboard controller for real keyboard input
keyboard_controller = Controller()


def set_typing_active(active_event: threading.Event, enabled: bool) -> None:
    if enabled:
        active_event.set()
        print("Typing enabled")
    else:
        active_event.clear()
        print("Typing paused")


def get_active_word_text(driver: webdriver.Chrome) -> str | None:
    """Return the currently active Monkeytype word text, or None when unavailable."""
    selectors = [
        ".word.active",
        ".word.activeWord",
        ".word.current",
        ".word[aria-current='true']",
    ]
    for selector in selectors:
        try:
            el = driver.find_element(By.CSS_SELECTOR, selector)
            text = el.text.strip()
            if text:
                return text
        except NoSuchElementException:
            continue
        except StaleElementReferenceException:
            return None

    # JS fallback for UI variations where active class names change.
    try:
        text = driver.execute_script(
            """
            const el = document.querySelector('.word.active, .word.activeWord, .word.current, .word[aria-current="true"]');
            return el ? (el.textContent || '').trim() : '';
            """
        )
        if isinstance(text, str) and text:
            return text
    except Exception:
        pass

    return None


def create_driver() -> webdriver.Chrome:
    """Attach Selenium to an already opened remote-debug Chrome session."""
    debugger_address = os.environ.get("CHROME_DEBUGGER_ADDRESS", "127.0.0.1:9222").strip()
    attach_timeout_seconds = int(os.environ.get("ATTACH_TIMEOUT_SECONDS", "30"))
    if attach_timeout_seconds < 5:
        attach_timeout_seconds = 5

    options = Options()
    options.add_experimental_option("debuggerAddress", debugger_address)

    print(f"Attaching to existing Chrome at {debugger_address}...")
    last_error = None
    deadline = time.time() + attach_timeout_seconds
    while time.time() < deadline:
        try:
            return webdriver.Chrome(options=options)
        except Exception as e:
            last_error = e
            time.sleep(1)

    raise RuntimeError(
        "Could not attach to Chrome.\n"
        "Ensure start_bot.bat opened Chrome with remote debugging enabled, then try again.\n"
        f"Attach error: {last_error}"
    )


def send_key_event(driver: webdriver.Chrome, key: str) -> None:
    """Send a keyboard input using real keyboard simulation."""
    try:
        keyboard_controller.type(key)
        return
    except Exception:
        pass

    # Fallback for environments where OS-level key injection is blocked.
    try:
        active = driver.switch_to.active_element
        active.send_keys(key)
    except Exception:
        try:
            body = driver.find_element(By.TAG_NAME, "body")
            body.send_keys(key)
        except Exception as e:
            print(f"Error sending key: {e}")


def focus_typing_area(driver: webdriver.Chrome) -> bool:
    """Focus the typing area for Monkeytype."""
    try:
        # Click on the document to focus it
        body = driver.find_element(By.TAG_NAME, "body")
        body.click()
        time.sleep(0.5)
        print("✓ Focused typing area")
        return True
    except Exception as e:
        print(f"✗ Error focusing typing area: {e}")
        return False


def main() -> None:
    driver = None
    typing_active = threading.Event()
    shutdown_requested = threading.Event()
    hotkey_listener = None
    auto_start_typing = os.environ.get("AUTO_START_TYPING", "0").strip().lower() in {
        "1",
        "true",
        "yes",
        "on",
    }

    def toggle_typing() -> None:
        set_typing_active(typing_active, not typing_active.is_set())

    try:
        # --- Attach to launched browser ---
        driver = create_driver()

        # User-driven setup flow.
        print("Attached to the launched Chrome session.")
        print("Open https://monkeytype.com and set everything up.")
        print("Press F8 when you are ready. Press F8 again to pause.")

        if auto_start_typing:
            typing_active.set()
            print("Auto-start typing: ON")
        else:
            print("Auto-start typing: OFF (press F8 to start)")

        print("Hotkeys:")
        print("  F8 = start/pause typing")
        print("  Ctrl+C = stop and exit")

        try:
            hotkey_listener = GlobalHotKeys(
                {
                    "<f8>": toggle_typing,
                }
            )
            hotkey_listener.start()
        except Exception as e:
            hotkey_listener = None
            print(f"Hotkeys unavailable: {e}")

        # Typing speed settings. WPM can be overridden with TARGET_WPM.
        # WPM is calculated as 5 characters per word, so chars/sec = WPM * 5 / 60.
        target_wpm = int(os.environ.get("TARGET_WPM", "380"))
        if target_wpm < 330:
            target_wpm = 330
        chars_per_sec = target_wpm * 5 / 60
        delay = 1 / chars_per_sec
        space_delay = delay * 0.5
        fast_mode = os.environ.get("FAST_MODE", "1").strip().lower() in {
            "1",
            "true",
            "yes",
            "on",
        }
        word_log = os.environ.get("WORD_LOG", "0").strip().lower() in {
            "1",
            "true",
            "yes",
            "on",
        }

        last_word = None
        consecutive_errors = 0
        last_url_warning_ts = 0.0

        print("=" * 50)
        print("Bot is running. Press Ctrl+C to stop.")
        print(f"Target WPM: {target_wpm} | Fast mode: {'ON' if fast_mode else 'OFF'}")
        print("Waiting for F8 to start...")
        print("=" * 50)
        time.sleep(1)
        
        while not shutdown_requested.is_set():
            try:
                if not typing_active.is_set():
                    time.sleep(0.05)
                    continue

                # User must open Monkeytype manually before typing starts.
                current_url = ""
                try:
                    current_url = driver.current_url or ""
                except Exception:
                    current_url = ""

                if "monkeytype.com" not in current_url.lower():
                    now = time.time()
                    if now - last_url_warning_ts > 2:
                        print("Open monkeytype.com, then keep it focused. Bot is waiting...")
                        last_url_warning_ts = now
                    time.sleep(0.1)
                    continue

                word_text = get_active_word_text(driver)

                # If we cannot read the active word yet, keep focus and retry
                if not word_text:
                    consecutive_errors += 1
                    if consecutive_errors % 50 == 0:  # Print debug info every 50 loops
                        print(f"[DEBUG] No active word found (attempt {consecutive_errors})")
                    if consecutive_errors > 30:
                        print("No active word found. Clicking to refocus...")
                        body = driver.find_element(By.TAG_NAME, "body")
                        body.click()
                        # Nudge Monkeytype to start a run when no active word is present yet.
                        send_key_event(driver, " ")
                        consecutive_errors = 0
                    time.sleep(0.05)
                    continue

                consecutive_errors = 0

                # Avoid retyping the exact same active word during animation lag
                if word_text == last_word:
                    time.sleep(0.02)
                    continue

                if word_log:
                    print(f"Typing: {word_text}")

                # Fast mode sends full word+space at once to reduce Python loop overhead.
                if fast_mode:
                    send_key_event(driver, word_text + " ")
                    time.sleep(max((len(word_text) + 1) / chars_per_sec, 0.001))
                else:
                    for char in word_text:
                        send_key_event(driver, char)
                        time.sleep(delay)

                    # Send space to move to next word
                    send_key_event(driver, " ")
                    time.sleep(space_delay)
                
                last_word = word_text

            except StaleElementReferenceException:
                # Page may have updated, just continue
                continue
            except NoSuchElementException:
                # Element was removed, refocus and continue
                try:
                    body = driver.find_element(By.TAG_NAME, "body")
                    body.click()
                except:
                    pass
                continue
            except WebDriverException as e:
                msg = str(e).lower()
                if "no such window" in msg or "target window already closed" in msg:
                    print("Browser window was closed. Stopping bot.")
                    shutdown_requested.set()
                    break
                print(f"WebDriver error during typing: {e}")
                time.sleep(0.1)
                continue
            except Exception as e:
                print(f"Error during typing: {e}")
                time.sleep(0.1)
                continue

    except KeyboardInterrupt:
        print("\n" + "=" * 50)
        print("Bot stopped by user")
        print("=" * 50)
    except Exception as e:
        print(f"\nFatal error: {e}")
    finally:
        if hotkey_listener is not None:
            try:
                hotkey_listener.stop()
            except Exception:
                pass
        if driver:
            print("Detaching from browser session...")
            try:
                driver.quit()
            except:
                pass
            print("Detached")


if __name__ == "__main__":
    main()