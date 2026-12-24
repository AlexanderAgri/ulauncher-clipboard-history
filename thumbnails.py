import os
from pathlib import Path

import copyq

SIZE = 128
CACHE = Path(os.environ.get("XDG_CACHE_HOME", Path.home() / ".cache")) / "ulauncher-clipboard-history"


def path_for(entry_id):
    return CACHE / f"{entry_id.rsplit(':', 1)[-1]}.png"


def thumbnail(entry_id):
    path = path_for(entry_id)
    if not path.exists():
        import gi

        gi.require_version("GdkPixbuf", "2.0")
        from gi.repository import Gio, GdkPixbuf, GLib

        CACHE.mkdir(mode=0o700, parents=True, exist_ok=True)
        stream = Gio.MemoryInputStream.new_from_bytes(GLib.Bytes.new(copyq.image(entry_id)))
        GdkPixbuf.Pixbuf.new_from_stream_at_scale(stream, SIZE, SIZE, True, None).savev(str(path), "png", [], [])
    return str(path)


def prune(entries):
    keep = {path_for(entry["id"]) for entry in entries if entry["kind"] == "image"}
    for path in CACHE.glob("*.png"):
        if path not in keep:
            path.unlink(missing_ok=True)
