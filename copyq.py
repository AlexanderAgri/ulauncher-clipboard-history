import json
import re
import subprocess
import time
from pathlib import Path
from shutil import which

ROOT = Path(__file__).resolve().parent
COMMAND_NAME = "Ulauncher Clipboard History: privacidad"


def script(name, params=None):
    return f"var PARAMS = {json.dumps(params or {})};\n" + (ROOT / "scripts" / name).read_text()


def evaluate(name, params=None):
    source = (ROOT / "scripts" / "common.js").read_text() + script(name, params)
    return subprocess.run(
        ["copyq", "eval", "-"], input=source.encode(), check=True, capture_output=True, timeout=15
    ).stdout


def installed():
    return which("copyq") is not None


def running():
    return subprocess.run(["copyq", "eval", "size()"], capture_output=True, timeout=15, check=False).returncode == 0


def ensure_running():
    if running():
        return
    subprocess.Popen(
        ["copyq", "--start-server"], start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    for _ in range(50):
        time.sleep(0.1)
        if running():
            return
    raise RuntimeError("CopyQ no arrancó")


def setup(blocked_apps, max_items):
    blocked = [term for term in (re.sub(r"[^a-z0-9]", "", app.lower()) for app in blocked_apps.split(",")) if term]
    source = script("filter.js", {"blocked": blocked, "helper": str(ROOT / "clipboard_owner.py")})
    result = evaluate("setup.js", {"name": COMMAND_NAME, "filter": source, "maxItems": max_items})
    if result.strip() != b"ok":
        raise RuntimeError("No se pudo activar el filtro de privacidad en CopyQ")


def history():
    return json.loads(evaluate("list.js"))


def image(entry_id):
    return evaluate("image.js", {"id": entry_id})


def select(entry_id):
    return evaluate("select.js", {"id": entry_id}).strip() == b"ok"


def remove(entry_ids):
    return int(evaluate("remove.js", {"ids": entry_ids}))
