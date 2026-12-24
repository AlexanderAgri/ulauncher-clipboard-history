import threading
import time

from ulauncher.api import Extension, Result, effects

import copyq
import thumbnails
from entries import ICONS, LABELS, expired, search, title

SWEEP_SECONDS = 300
CLEAR_WORDS = {"borrar", "clear"}


class ClipboardHistory(Extension):
    def __init__(self):
        super().__init__()
        self.lock = threading.Lock()
        self.ready = False
        self.seen = {}
        self.top = None
        threading.Thread(target=self.sweep_forever, daemon=True).start()

    def prepare(self):
        with self.lock:
            if self.ready:
                return
            copyq.ensure_running()
            copyq.setup(str(self.preferences["blocked_apps"]), int(self.preferences["max_items"]))
            self.ready = True

    def sweep_forever(self):
        while True:
            if copyq.installed():
                try:
                    self.prepare()
                    self.sweep()
                except Exception:
                    self.ready = False
                    self.logger.exception("Falló el mantenimiento del historial")
            time.sleep(SWEEP_SECONDS)

    def sweep(self):
        entries = copyq.history()
        max_age = float(self.preferences["expire_hours"]) * 3600
        self.seen, old = expired(entries, self.seen, self.top, time.time(), max_age)
        self.top = entries[0]["id"] if entries else None
        if old:
            copyq.remove(old)
            entries = [entry for entry in entries if entry["id"] not in old]
        thumbnails.prune(entries)

    def on_preferences_update(self, pref_id, value, previous_value):
        if pref_id in ("blocked_apps", "max_items"):
            self.ready = False
            self.prepare()

    def icon(self, entry):
        if entry["kind"] == "image":
            try:
                return thumbnails.thumbnail(entry["id"])
            except Exception:
                self.logger.warning("No se pudo crear una miniatura")
        return ICONS[entry["kind"]]

    def on_input(self, query, trigger_id):
        if not copyq.installed():
            return [Result(name="Falta CopyQ", description="Instálalo con: sudo apt install copyq")]
        try:
            self.prepare()
            entries = copyq.history()
        except Exception:
            self.ready = False
            self.logger.exception("No se pudo leer el historial")
            return [Result(name="No se pudo leer el historial de CopyQ")]

        if query.strip().lower() in CLEAR_WORDS:
            return [
                Result(
                    name=f"Borrar todo el historial ({len(entries)})",
                    description="No se puede deshacer",
                    icon="edit-delete",
                    actions={"clear": {"name": "Borrar todo"}},
                )
            ]

        matches = search(entries, query, int(self.preferences["max_results"]))
        if not matches:
            return [Result(name="Sin resultados", description="Filtros: img, url, cmd, txt, file")]
        return [
            Result(
                name=title(entry["kind"], entry["text"]),
                description=LABELS[entry["kind"]],
                icon=self.icon(entry),
                entry_id=entry["id"],
                actions={"copy": {"name": "Copiar"}, "remove": {"name": "Borrar del historial"}},
            )
            for entry in matches
        ]

    def on_result_activation(self, action_id, result):
        if action_id == "copy":
            if not copyq.select(result["entry_id"]):
                self.notify("Ese elemento ya no está en el historial")
        elif action_id == "remove":
            copyq.remove([result["entry_id"]])
        elif action_id == "clear":
            copyq.remove(None)
            thumbnails.prune([])
        return effects.close_window()


if __name__ == "__main__":
    ClipboardHistory().run()
