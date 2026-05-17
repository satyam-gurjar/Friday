import os
from livekit.agents import function_tool, RunContext

@function_tool()
async def open_app(runcontext: RunContext, app_name: str) -> str:
    """Open applications like VS Code, terminal, etc."""

    app_name = app_name.lower()

    if "code" in app_name:
        os.system("code")  # VS Code
    elif "terminal" in app_name:
        os.system("gnome-terminal")  # Linux (change for Mac)
    elif "chrome" in app_name:
        os.system("google-chrome")
    else:
        return f"App {app_name} not supported"

    return f"Opening {app_name}"