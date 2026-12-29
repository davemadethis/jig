"""The token that stands for a repo's name, and finding a name in text."""
from __future__ import annotations

import functools
import hashlib
import hmac
import re
from pathlib import Path

from jig.registry.registry import load_repos, repos_file


def token_key_file() -> Path:
    """The key every token is made with: beside identity.json, never in a repo. Copied to another
    machine, it makes every token agree there."""
    return repos_file().parent / "token-key"


@functools.cache
def token_key() -> bytes | None:
    """The token key's bytes, read once a run; None until `jig privacy identity --apply` writes it."""
    f = token_key_file()
    return f.read_bytes() if f.is_file() and f.stat().st_size else None


REPO_TOKEN = re.compile(r"\brepo-[0-9a-f]{8}\b")
# The tool's own name is public, and every repo's paths, commands and skills say it (`.jig/`,
# `jig sync`), so it stays plain everywhere: one constant, not a family exemption, and that
# covers a family named jig too. A path into the jig repo's folder is still refused outside its family.
TOOL_NAME = "jig"


def repo_token(name: str, key: bytes | None = None) -> str | None:
    """A repo, or a family name, as text outside its family writes it: keyed, so no one without
    the key can tell which it is, and the same on every machine holding the key
    (rules-workflow.md, What a push may hold)."""
    key = key or token_key()
    if not key or not name:
        return None
    return "repo-" + hmac.new(key, name.casefold().encode(), hashlib.sha256).hexdigest()[:8]


def token_names() -> dict[str, str]:
    """{token: `jig repos` name} for every listed repo, on this machine."""
    key = token_key()
    return {repo_token(n, key): n for n in load_repos()} if key else {}


def name_in(name: str | None, names: set[str]) -> bool:
    """A human types a repo's name, so `App` and `app` are one repo; and text outside a family
    names a repo by its token, so a token and the name it is made from are one repo too."""
    n, names = (name or "").casefold(), {x.casefold() for x in names - {""}}
    if not n or n in names:
        return bool(n)
    key = token_key()
    if not key:
        return False
    tokens = lambda s: {s} if REPO_TOKEN.fullmatch(s) else {repo_token(s, key)}
    return bool(tokens(n) & {t for x in names for t in tokens(x)})
