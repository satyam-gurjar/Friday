import subprocess
from livekit.agents import function_tool, RunContext

# 🔐 Admin check
def is_admin(runcontext: RunContext) -> bool:
    return getattr(runcontext, "speaker_id", None) == "sir"


@function_tool()
async def close_application(runcontext: RunContext, app_name: str) -> str:
    """Close application by name (Admin only). Supports 'close all' safely."""

    # 🔒 Admin protection
    if not is_admin(runcontext):
        return "This action requires admin access"

    app_name = app_name.lower().strip()

    # Protected system processes (never kill these)
    protected_apps = [
        "systemd", "init", "dbus", "networkmanager", "gnome-shell"
    ]

    try:
        # 🔥 CLOSE ALL (SAFE VERSION)
        if app_name in ["all", "everything"]:
            # only kill GUI apps (safe)
            subprocess.run(["pkill", "-f", "chrome"])
            subprocess.run(["pkill", "-f", "code"])
            subprocess.run(["pkill", "-f", "firefox"])
            subprocess.run(["pkill", "-f", "brave"])
            subprocess.run(["pkill", "-f", "spotify"])
            subprocess.run(["pkill", "-f", "vlc"])

            return "Closed common user applications"

        #  Prevent killing system apps
        if app_name in protected_apps:
            return f"Cannot close protected system app: {app_name}"

        # 🔍 Check if running
        result = subprocess.run(["ps", "-A"], capture_output=True, text=True)
        processes = result.stdout.lower()

        if app_name not in processes:
            return f"{app_name} is not running"

        # ✅ Safe kill (no shell injection)
        subprocess.run(["pkill", "-f", app_name])

        return f"Closed {app_name}"

    except Exception as e:
        return f"Error closing {app_name}: {str(e)}"