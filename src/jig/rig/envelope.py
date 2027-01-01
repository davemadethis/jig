"""The fields each `--json` that another flavor reads carries beside its own (docs/interoperability.md)."""
from __future__ import annotations

from pathlib import Path

from jig.board.board import Board
from jig.pages.homes import document_rows
from jig.rig.rig import rig_state


def envelope(root: Path, board: "Board", state: dict | None = None) -> dict:
    """The `interop-v1` envelope, its waves and notes as STATE, `jig rig`'s picture, has them."""
    state = rig_state(root, board) if state is None else state
    return {"interop_version": 1, "flavor": "jig", "repo": board.data.get("name") or root.name,
            "open_jobs": [{"job": n, "state": j.get("state", ""), "spec": j.get("spec", "")}
                          for n, j in board.jobs.items()],
            "waves": state["waves"], "notes": state["notes"], "documents": document_rows(root)}
