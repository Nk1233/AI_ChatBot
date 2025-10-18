"""
Cursor Position Tracker
-----------------------
⚙️ Run this script BEFORE running the main Chatbot.
It helps you find the correct coordinates (x, y) for:
    - Chat window click area
    - Text selection start and end points
    - Textbox click location

Use the printed coordinates to update your main Chatbot script.
Simply move your mouse to the desired spot and check the output in the console.
"""

import pyautogui

print("[Info] Move your mouse around to capture coordinates (Press Ctrl + C to stop)\n")

while True:
    position = pyautogui.position()
    print(position)
