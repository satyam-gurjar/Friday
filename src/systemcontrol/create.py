import os
from pathlib import Path
from livekit.agents import function_tool, RunContext

# 🔐 Admin check
def is_admin(runcontext: RunContext) -> bool:
    return getattr(runcontext, "speaker_id", None) == "sir"


@function_tool()
async def create_folder(runcontext: RunContext, folder_name: str, location: str) -> str:
    """Create a folder in Desktop, Documents, Downloads or custom path (Admin only)"""

    # 🔒 Admin protection
    if not is_admin(runcontext):
        return "This action requires admin access"

    try:
        # ✅ Validate folder name
        if not folder_name or folder_name.strip() == "":
            return "Folder name cannot be empty"

        # ❌ Prevent dangerous names
        invalid_chars = ['/', '\\', ':', '*', '?', '"', '<', '>', '|']
        if any(char in folder_name for char in invalid_chars):
            return "Invalid folder name"

        home = Path.home()
        location = location.lower().strip()

        # 📁 Safe predefined locations
        if "desktop" in location:
            base_path = home / "Desktop"
        elif "download" in location:
            base_path = home / "Downloads"
        elif "document" in location:
            base_path = home / "Documents"
        else:
            # ⚠️ Custom path (restricted inside home)
            custom_path = Path(location).expanduser().resolve()

            if not str(custom_path).startswith(str(home)):
                return "Access denied: You can only create folders inside your home directory"

            base_path = custom_path

        # 🔥 Final path
        folder_path = base_path / folder_name

        # ✅ Create folder
        os.makedirs(folder_path, exist_ok=True)

        return f"Folder '{folder_name}' created in {base_path}"

    except Exception as e:
        return f"Error creating folder: {str(e)}"