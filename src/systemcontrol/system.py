import os
from livekit.agents import function_tool, RunContext

# 🔐 Admin check function
def is_admin(runcontext: RunContext) -> bool:
    return getattr(runcontext, "speaker_id", None) == "sir"


@function_tool()
async def shutdown_pc(runcontext: RunContext) -> str:
    """Shutdown system (Admin only)"""

    if not is_admin(runcontext):
        return "This action requires admin access"

    os.system("shutdown now")  # Linux
    return "Shutting down system"


@function_tool()
async def restart_pc(runcontext: RunContext) -> str:
    """Restart system (Admin only)"""

    if not is_admin(runcontext):
        return "This action requires admin access"

    os.system("reboot")  # Linux
    return "Restarting system"