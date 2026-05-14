import json
from pathlib import Path
from dotenv import load_dotenv
from livekit.agents import function_tool, RunContext
import logging
from livekit.plugins.speechmatics import TurnDetectionMode, SpeakerIdentifier
from livekit.plugins import speechmatics as speechmatics_livekit
from typing import Any

load_dotenv(".env.local")

SPEAKERS_FILE = Path(__file__).parent / "speakers.json"

# =========================
# ✅ SAFE LOAD FUNCTION
# =========================
def load_known_speakers() -> list[SpeakerIdentifier]:
    if not SPEAKERS_FILE.exists():
        return []

    try:
        with open(SPEAKERS_FILE) as f:
            data = json.load(f)
    except json.JSONDecodeError:
        logging.warning("speakers.json is empty or corrupted. Resetting...")
        return []

    return [
        SpeakerIdentifier(
            label=entry["label"],
            speaker_identifiers=entry["speaker_identifiers"]
        )
        for entry in data
        if entry.get("label") and entry.get("speaker_identifiers")
    ]


# =========================
# ✅ SAFE SAVE FUNCTION
# =========================
def save_speakers(raw_speakers: list[Any], label_id: str, name: str) -> None:
    existing = []

    # Load existing data safely
    if SPEAKERS_FILE.exists():
        try:
            with open(SPEAKERS_FILE) as f:
                existing = json.load(f)
        except:
            existing = []

    updated = []

    for speaker in raw_speakers:
        if isinstance(speaker, dict):
            label = speaker.get("label", "")
            ids = speaker.get("speaker_identifiers", [])
        else:
            label = speaker.label
            ids = speaker.speaker_identifiers

        if not (label and ids):
            continue

        # 🔥 IMPORTANT: only rename TEMP labels like S1, S2
        if label == label_id and label.startswith("S"):
            label = name

        updated.append({
            "label": label,
            "speaker_identifiers": ids
        })

    # 🔥 Merge without overwriting
    final_data = existing.copy()

    for new_entry in updated:
        if new_entry not in final_data:
            final_data.append(new_entry)

    with open(SPEAKERS_FILE, "w") as f:
        json.dump(final_data, f, indent=2)

    logging.info(f"Updated speakers.json: {final_data}")


# =========================
# ✅ LOAD KNOWN SPEAKERS
# =========================
known_speakers = load_known_speakers()


# =========================
# ✅ STT CONFIG
# =========================
stt = speechmatics_livekit.STT(
    turn_detection_mode=TurnDetectionMode.SMART_TURN,
    enable_diarization=True,
    speaker_active_format="<{speaker_id}>{text}</{speaker_id}>",
    speaker_passive_format="<PASSIVE><{speaker_id}>{text}</{speaker_id}></PASSIVE>",
    known_speakers=known_speakers,
)


# =========================
# ✅ HELPER FUNCTION
# =========================
def is_temporary_label(label: str) -> bool:
    return label.startswith("S")  # S1, S2, etc.


# =========================
# ✅ TOOL FUNCTION
# =========================
@function_tool()
async def assign_name_2_speaker_ids(
    runcontext: RunContext,
    label_id: str,
    name: str
) -> str:
    """
    Assign a name to a temporary speaker label (S1, S2, etc.)
    """

    try:
        # ❌ Prevent renaming already known person
        if not is_temporary_label(label_id):
            return f"{label_id} already has a name assigned."

        result = await stt.get_speaker_ids()
        logging.info(f"Captured speaker IDs: {result}")

        save_speakers(result, label_id, name)

        await runcontext.session.generate_reply(
            instructions=f"Greet {name} warmly and confirm identity."
        )

        return f"Assigned {name} to {label_id}"

    except Exception as e:
        logging.error(f"Error capturing speaker IDs: {e}")
        return "An error occurred while assigning name."