import webbrowser
from livekit.agents import function_tool, RunContext

# Simple website mapping
WEBSITES = {
    "youtube": "https://www.youtube.com",
    "google": "https://www.google.com",
    "amazon": "https://www.amazon.in",
    "myntra": "https://www.myntra.com",
    "github": "https://www.github.com"
}


@function_tool()
async def open_website(runcontext: RunContext, site_name: str) -> str:
    """
    Open a website like YouTube, Amazon, Myntra, Google, etc.
    """

    site_name = site_name.lower().strip()

    # Check predefined sites
    if site_name in WEBSITES:
        url = WEBSITES[site_name]
    else:
        # fallback: open anything like "open chatgpt"
        url = f"https://www.{site_name}.com"

    try:
        webbrowser.open(url)
        return f"Opening {site_name}"
    except Exception as e:
        return f"Failed to open {site_name}"