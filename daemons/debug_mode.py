"""
Debug / Demo Mode daemon.

When enabled, every mutating request (POST/PUT/DELETE/PATCH) across the
whole app is short-circuited in `app.py`'s `block_writes_in_debug_mode`
before_request hook — the UI stays fully clickable for demos/screenshots,
but nothing actually gets written to the database. This module just tracks
the on/off flag itself.

Part of the shared "Settings → Debug Mode" pattern dropped into every
daemon-style Flask app in the ecosystem — see
`philVault/dev/Ecosystem-Governance.md` (Debug/Demo Mode standard) for the
full integration doc. Reference implementation: duo-brain's
`daemons/debug_mode.py`.
"""
import json
import subprocess
import config

DEBUG_MODE_FILE = config.DATA_DIR / "debug_mode.json"


def is_debug_mode() -> bool:
    """Returns True if demo/debug mode is currently enabled."""
    if not DEBUG_MODE_FILE.exists():
        return False
    try:
        data = json.loads(DEBUG_MODE_FILE.read_text())
        return bool(data.get("enabled", False))
    except (json.JSONDecodeError, OSError):
        return False


def set_debug_mode(enabled: bool) -> dict:
    """Sets demo/debug mode on or off. Returns the new state, or {'error': ...}."""
    try:
        DEBUG_MODE_FILE.write_text(json.dumps({"enabled": bool(enabled)}))
        return {"enabled": bool(enabled)}
    except OSError as e:
        return {"error": str(e)}


def get_release_info() -> dict:
    """Returns the running app's current commit hash, date, and message.

    Reads straight from git rather than a baked-in version string, so the
    settings panel always reflects what's actually deployed/running — not
    what was last tagged.
    """
    try:
        output = subprocess.check_output(
            ["git", "log", "-1", "--format=%h|%ad|%s", "--date=short"],
            cwd=config.BASE_DIR,
            stderr=subprocess.DEVNULL,
            text=True,
        ).strip()
        commit, date, message = output.split("|", 2)
        return {"commit": commit, "date": date, "message": message}
    except (subprocess.CalledProcessError, FileNotFoundError, ValueError):
        return {"commit": "unknown", "date": "", "message": ""}
