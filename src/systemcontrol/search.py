import webbrowser
import time
import pyautogui
from livekit.agents import function_tool, RunContext

@function_tool()
async def play_youtube_song(runcontext: RunContext, song: str) -> str:
    """Open YouTube and play a song"""

    try:
        # Step 1: Open YouTube search
        url = f"https://www.youtube.com/results?search_query={song}"
        webbrowser.open(url)

        # Step 2: Wait for page load
        time.sleep(5)

        # Step 3: Click first video
        pyautogui.press("tab", presses=5)  # move focus
        pyautogui.press("enter")

        return f"Playing {song} on YouTube"

    except Exception as e:
        return f"Error: {str(e)}"
    


@function_tool()
async def search_web(runcontext: RunContext, query: str) -> str:
    """Search anything on browser"""

    try:
        url = f"https://www.google.com/search?q={query}"
        webbrowser.open(url)
        return f"Searching for {query}"

    except Exception as e:
        return f"Error: {str(e)}"
    

@function_tool()
async def control_media(runcontext: RunContext, action: str) -> str:
    """Control media like play, pause, next"""

    action = action.lower()

    try:
        if "play" in action or "pause" in action:
            pyautogui.press("space")

        elif "next" in action:
            pyautogui.hotkey("shift", "n")  # YouTube next

        elif "fullscreen" in action:
            pyautogui.press("f")

        else:
            return "Unknown action"

        return f"Media control: {action}"

    except Exception as e:
        return f"Error: {str(e)}"