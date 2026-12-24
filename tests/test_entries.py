import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[1]))

from clipboard_owner import is_blocked
from entries import classify, expired, search, title


@pytest.mark.parametrize(
    ("text", "kind"),
    [
        ("https://example.com/a?b=1", "url"),
        ("mira https://example.com", "text"),
        ("git status", "command"),
        ("$ algo raro", "command"),
        ("ls -la /tmp", "command"),
        ("hola, qué tal", "text"),
        ("test de la extensión", "text"),
        ("", "text"),
    ],
)
def test_classify(text, kind):
    assert classify("text", text) == kind


ENTRIES = [
    {"id": "text:1", "kind": "text", "text": "git push"},
    {"id": "image:2", "kind": "image", "text": ""},
    {"id": "text:3", "kind": "text", "text": "https://example.com"},
    {"id": "file:4", "kind": "file", "text": "file:///tmp/mi%20foto.png"},
]


@pytest.mark.parametrize(
    ("query", "ids"),
    [
        ("", ["text:1", "image:2", "text:3", "file:4"]),
        ("img", ["image:2"]),
        ("url example", ["text:3"]),
        ("cmd PUSH", ["text:1"]),
        ("mi foto", ["file:4"]),
        ("nada", []),
    ],
)
def test_search(query, ids):
    assert [entry["id"] for entry in search(ENTRIES, query, 10)] == ids


def test_search_limit():
    assert len(search(ENTRIES, "", 2)) == 2


def test_file_title():
    assert title("file", ENTRIES[3]["text"]) == "mi foto.png"


def test_expiry():
    seen, old = expired(ENTRIES[:2], {}, None, 100, 50)
    assert old == []
    seen, old = expired(ENTRIES[:2], seen, "text:1", 160, 50)
    assert old == ["text:1", "image:2"]


def test_expiry_renews_recopied_and_can_be_disabled():
    seen = {"text:1": 0, "image:2": 0}
    assert expired([ENTRIES[1], ENTRIES[0]], seen, "text:1", 100, 50)[1] == ["text:1"]
    assert expired(ENTRIES[:2], seen, "text:1", 100, 0)[1] == []


def test_blocked_apps():
    blocked = ["1Password", "Proton Pass"]
    assert is_blocked(["opt1password1password"], blocked)
    assert is_blocked(["usrlibprotonpassprotonpass"], blocked)
    assert not is_blocked(["usrbinprotonvpnapp"], blocked)
    assert not is_blocked(["usrbinfirefox"], ["", " "])
