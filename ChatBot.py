"""
Universal Chat Auto-Responder
-----------------------------
This script automatically reads messages from any desktop chat app window,
checks if the last message is from someone else, and replies using AI.

Please Run CursorPosition.py first to get the coordinates for your screen.

Compatible with: Discord, Telegram, WhatsApp Desktop, Slack, etc.
Author: Nikhil
"""

import time
import re
import pyautogui
import pyperclip
from huggingface_hub import InferenceClient

# ============================================================
# CONFIGURATION
# ============================================================
MY_NAME = "Felix"  # Change to match your display name in chat
AI_MODEL = "google/gemma-2-2b-it"
HF_TOKEN = "Your_API_Here" # Your Hugging Face token

# Coordinates to adjust for your screen/app layout
CHAT_WINDOW_CLICK = (892, 1045)  # Where to click to focus chat
CHAT_DRAG_START = (630, 230)     # Start of chat area to select
CHAT_DRAG_END = (1365, 970)      # End of chat area to select
TEXTBOX_CLICK = (885, 1027)      # Where to click before typing

# Timing settings
DRAG_DURATION = 1.25
UI_DELAY = 0.4

# ============================================================
# INITIALIZE MODEL CLIENT
# ============================================================
client = InferenceClient(model=AI_MODEL, token=HF_TOKEN)


# ============================================================
# Function: is_last_message_from_other_person
# Purpose : Detects if the last message in copied chat text
#           is from someone other than you.
# ============================================================
def is_last_message_from_other_person(chat_log: str, my_name: str = MY_NAME) -> bool:
    """Return True if last message is from another person."""
    lines = [line.strip() for line in chat_log.strip().splitlines() if line.strip()]
    if not lines:
        return False

    tail_text = "\n".join(lines[-5:])  # last few lines
    mine = re.search(my_name, tail_text, re.IGNORECASE)
    return mine is None


# ============================================================
# Function: select_and_copy_chat
# Purpose : Reliably selects and copies visible chat messages
# ============================================================
def select_and_copy_chat() -> str:
    """Selects chat text robustly with an adaptive mouse drag."""
    pyautogui.moveTo(CHAT_DRAG_START)
    pyautogui.mouseDown()
    pyautogui.moveTo(CHAT_DRAG_END, duration=DRAG_DURATION)
    pyautogui.mouseUp()

    time.sleep(UI_DELAY)
    pyautogui.hotkey("ctrl", "c")
    time.sleep(UI_DELAY)

    copied = pyperclip.paste()
    return copied


# ============================================================
# Function: generate_ai_reply
# Purpose : Generates a humanlike AI response
# ============================================================
def generate_ai_reply(chat_text: str) -> str:
    """Generate the AI response using the chat context."""
    # Change system prompt to adjust bot personality
    messages = [
        {
            "role": "system",
            "content": (
                "You are Felix — an Indian coder and gym enthusiast. "
                "You understand Hindi and English perfectly. "
                "Reply in English naturally, using short, confident sentences. "
                "Keep responses logical, friendly, and humanlike. "
                "Never sound robotic or overly formal."
            ),
        },
        {"role": "user", "content": chat_text},
    ]

    try:
        response = client.chat_completion(
            model=AI_MODEL,
            messages=messages,
            max_tokens=180,
            temperature=0.85,
            top_p=0.9,
        )
        return response.choices[0].message["content"].strip()
    except Exception as e:
        print(f"[Error generating AI reply]: {e}")
        return ""


# ============================================================
# Function: send_reply
# Purpose : Sends AI-generated text to the chat window
# ============================================================
def send_reply(reply: str):
    """Paste and send reply in chat."""
    if not reply.strip():
        print("[Bot] Empty reply, skipping.")
        return

    pyperclip.copy(f"[AI {MY_NAME}]: {reply}")
    pyautogui.click(TEXTBOX_CLICK)
    time.sleep(0.3)
    pyautogui.hotkey("ctrl", "v")
    pyautogui.press("enter")
    print(f"[Bot] Sent reply: {reply}")


# ============================================================
# MAIN LOOP
# ============================================================
while True:
    time.sleep(2)

    # Step 0: Ensure taskbar visible (optional)
    screen_width, screen_height = pyautogui.size()
    pyautogui.moveTo(screen_width // 2, screen_height - 1)
    time.sleep(0.6)

    # Step 1: Focus chat window
    pyautogui.click(CHAT_WINDOW_CLICK)
    time.sleep(1)

    # Step 2: Select & copy chat text
    chat_text = select_and_copy_chat()
    print("\n--- Copied Chat ---")
    print(chat_text)
    print("-------------------")

    # Step 3: If last message isn’t yours → reply
    if is_last_message_from_other_person(chat_text):
        ai_reply = generate_ai_reply(chat_text)
        if ai_reply:
            print("\n--- AI Reply ---")
            print(ai_reply)
            print("----------------")
            send_reply(ai_reply)
        else:
            print("[Bot] No reply generated.")
    else:
        print("[Bot] Last message is yours — skipping reply.")

    # Step 4: Wait and repeat
    print("[Bot] Cycle complete. Waiting before next check...\n")
    time.sleep(6)
