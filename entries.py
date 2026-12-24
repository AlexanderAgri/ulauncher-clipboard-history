import re
from shutil import which
from urllib.parse import unquote, urlparse

FILTERS = {"img": "image", "url": "url", "cmd": "command", "txt": "text", "file": "file"}
LABELS = {"image": "Imagen", "url": "URL", "command": "Comando", "text": "Texto", "file": "Archivo"}
ICONS = {
    "image": "image-x-generic",
    "url": "web-browser",
    "command": "utilities-terminal",
    "text": "text-x-generic",
    "file": "folder",
}
COMMON_COMMANDS = {
    "apt", "aws", "bun", "cargo", "cd", "cdk", "chmod", "cp", "curl", "docker", "export", "gh", "git", "go",
    "kubectl", "ls", "make", "mkdir", "mv", "npm", "npx", "pip", "pnpm", "psql", "python3", "rm", "ssh", "sudo",
    "systemctl", "terraform", "uv", "yarn",
}
COMMAND_SYNTAX = re.compile(r"\s--?\w|[|>&]|(^|\s)[~.]?/|\$\w")


def classify(kind, text):
    if kind != "text":
        return kind
    stripped = text.strip()
    if re.fullmatch(r"(https?|ftp)://\S+|www\.\S+\.\S+", stripped):
        return "url"
    first_line = stripped.split("\n", 1)[0]
    if first_line.startswith("$ "):
        return "command"
    words = first_line.split(maxsplit=1)
    if len(words) == 2 and (
        words[0] in COMMON_COMMANDS or (COMMAND_SYNTAX.search(" " + words[1]) and which(words[0]))
    ):
        return "command"
    return "text"


def title(kind, text):
    if kind == "image":
        return "Imagen"
    if kind == "file":
        paths = [unquote(urlparse(line).path) for line in text.split() if line.startswith("file://")]
        names = [path.rstrip("/").rsplit("/", 1)[-1] or "/" for path in paths]
        return ", ".join(names)
    return " ".join(text.split())[:200] or "(espacios en blanco)"


def parse_query(query):
    head, _, rest = query.strip().partition(" ")
    if head.lower() in FILTERS:
        return FILTERS[head.lower()], rest.strip().lower()
    return None, query.strip().lower()


def search(entries, query, limit):
    wanted, needle = parse_query(query)
    matches = []
    for entry in entries:
        kind = classify(entry["kind"], entry["text"])
        if wanted and kind != wanted:
            continue
        if needle and needle not in entry["text"].lower() and needle not in title(kind, entry["text"]).lower():
            continue
        matches.append({**entry, "kind": kind})
        if len(matches) == limit:
            break
    return matches


def expired(entries, seen, previous_top, now, max_age):
    current = {}
    for index, entry in enumerate(entries):
        moved_to_top = index == 0 and entry["id"] != previous_top
        current[entry["id"]] = now if moved_to_top else seen.get(entry["id"], now)
    old = [entry_id for entry_id, since in current.items() if max_age and now - since >= max_age]
    return current, old
