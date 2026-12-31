"""Where jig's own files live in a repo, and which files jig brings."""
from __future__ import annotations

import re
from pathlib import Path

from jig.base.git import git, git_common

DIR = ".jig"
# jig.py alone sits at DIR's root; every other file is in one of three folders, by what it is
# for: what the product is and why, what gets built and when, how the work is carried out.
PRODUCT_DIR = f"{DIR}/product"
PROJECT_DIR = f"{DIR}/project"
PROCESS_DIR = f"{DIR}/process"
# The board is two files: what rarely changes, and the open jobs, which churn. Both are read
# from trunk and written only there.
CONFIG = f"{DIR}/process/config.json"
JOBS = f"{DIR}/project/jobs.json"
# A repo keeps two kinds of file. A record is written once and never edited but on its status
# line: a decision, a handoff, a retro. A decision record is deleted once a later record
# replaces it, and git keeps its text: one record per decision in force. A ledger holds an item only while it is open
# (an idea, a workaround, a job's deferred findings): settled, the file is
# deleted and git keeps it.
DECISIONS = f"{DIR}/product/decisions"
# A job names a new record `new-<slug>.md`, numbered at its merge. In text the missing number is
# `?` (`D-?<slug>`), which Windows allows in no file name.
SLUG = r"[a-z0-9]+(?:-[a-z0-9]+)*"
DECISIONS_INDEX = f"{DECISIONS}/README.md"
IDEAS = f"{DIR}/product/ideas"
WORKAROUNDS = f"{DIR}/process/workarounds"
DEFERRED_DIR = f"{DIR}/process/deferred"
RETROS = f"{DIR}/process/retros"
# The release notes, Keep a Changelog's file at the root: change lines under ## Unreleased.
CHANGELOG = "CHANGELOG.md"
# How the repo is worked where no other home takes it (rules-docs.md, Homes): the repo's text, not jig's.
PROCESS = f"{DIR}/process/process.md"
# Every record's shape, a skeleton for prose and an example for JSON, written into the repo from
# this copy so a session copies the repo's own and never the plugin's.
TEMPLATES = f"{DIR}/process/templates"
PAGE_TEMPLATE = f"{TEMPLATES}/page.md"
# Copied from this copy's templates/ folder into every repo.
TEMPLATE_FILES = ("page.md", "spec.md", "process.md", "hardware.md", "deferred.md",
                  "decision.md", "idea.md", "workaround.md", "retro.md", "glossary-term.md",
                  "glossary-product.md", "cites.json", "check.sh")
# A template an older jig copied that none replaces by name: update takes it out of the tree.
GONE_TEMPLATE_FILES = ("skill.md", "buffer.md")
# The rulebook, one ruleset a file, copied from this copy's rules/ folder. Every repo gets each
# one but the data ruleset, kept only where the config sets `data`, and the firmware ruleset with
# its check, kept only in a firmware repo (firmware_repo): a repo with neither loads no rules for them.
RULES_DIR = f"{DIR}/process/rules"
RULE_FILES = tuple(f"rules-{n}.md" for n in ("jobs", "systems", "docs", "handoff", "workflow", "roadmap", "decisions",
                                              "staging", "inbox", "release", "repos", "export", "data", "firmware"))
# Rulesets an older jig copied that none replaces by name: update takes them out of the tree.
GONE_RULE_FILES = ("rules-pairs.md", "rules-metarepo.md", "rules-pararepo.md")
DATA_RULES = "rules-data.md"
FIRMWARE_RULES = "rules-firmware.md"
FIRMWARE_CHECK = f"{DIR}/process/scripts/elf_ksf_check.py"
# A role loads each ruleset it reads whole, so survey names one past this many lines. Reported,
# never refused: what makes a ruleset good is how it reads, not its size.
RULES_CAP = 200
# Built from jig.py itself: the JSON records' one example, and the handoff note `jig handoff`
# writes.
JSON_TEMPLATES = {"phase.json": "phase", "scope.json": "scope", "no-phase-item.json": "no_phase"}
# The repos a private repo exports to, and what each gets (rules-export.md). A repo with this file
# exports, and one without it doesn't. A job may change it on its branch (R5 keeps the config trunk's).
EXPORT = f"{DIR}/product/exports.json"
# Where the list was: nothing reads it, and update and survey name one left behind.
OLD_EXPORT = f"{DIR}/process/export.json"
# The line every git hook jig writes carries: a hook without it is someone else's to keep.
HOOK_MARKERS = ("# jig hook",)

DERIVE = f"{DIR}/process/scripts/derive.sh"
CHECK = f"{DIR}/process/scripts/check.sh"
CHECK_TEMPLATE = f"{TEMPLATES}/check.sh"
# A repo with nothing to check has no CHECK: jig starts none, asks for none and refuses nothing.
NO_CHECK = "no check: this repo has none"
ADD_CHECK = f"copy {CHECK_TEMPLATE} to {CHECK} and put its command there"

# Every kind of document a session writes has one home (rules-docs.md, Homes). A note is what a
# session leaves for the owner, kept until the owner deletes it. A document is a report the owner
# rules from, with the data it rests on, kept until specs take it in: then it is deleted, its map
# entry in DOCUMENTS_MAP is the light copy, and git holds the rest. The promises are the product's
# fixed lists, PROMISES, one file in five sections.
NOTES = f"{DIR}/project/notes"
DOCUMENTS = f"{DIR}/project/documents"
DOCUMENTS_MAP = f"{DOCUMENTS}/documents.json"
PROMISES = f"{DIR}/product/promises.md"

# rules-docs.md (Documentation): a repo's terms are a docs file, docs/glossary.md, so pages that cite
# a term point at a doc, never at the README, which is for outsiders. Its one form: the
# `# Glossary` title, `# Basic terms`, then a product per H1, a feature per H2 and a term per H3.
# Each heading below the title but `Basic terms` is a term, so `docs/glossary.md § <term>` names
# one at any of the three levels.
GLOSSARY = "docs/glossary.md"

# What this repo relies on in other repos' text (rules-docs.md, Cites): one row per cited file
# or section, stamped with the hash of the text as last read and the cited repo's commit it was
# read at. A row holding a tag of the cited repo (`hold`) is that repo's pin. No row records a
# difference: a repo working ahead of a cited text re-stamps the row and stages its request
# there, and the staged file is the only record of it.
CITES = f"{PRODUCT_DIR}/cites.json"

# A decision is a record of its own, `.jig/product/decisions/NNNN-<slug>.md`: written once,
# changed only on its status line. A later record whose Replaces names it supersedes it, and it
# is deleted, in that commit or a later one, so the folder holds only the decisions in force;
# git keeps its text, and the later record's Replaces says where it went. An open question is an idea, `.jig/product/ideas/NN-<slug>.md`, a
# ledger item: it changes in place and is deleted once decided or dropped. A release's change
# lines live in CHANGELOG.md, frozen once released.
#
# Every reader of decisions reads one text, the log: CHANGELOG.md, then each record rendered as
# an entry (`### D-0142 <title>`, a status line, a Touches line, its sections a level down), then
# the ideas alike. So the changelog's readers (releases, move lines) and the entries' readers
# (supersedes chains, Touches, peers) each read what they always read. D- and the record's
# number is jig's id for it, as a commit subject leads with it; the file carries the number.
LOG = CHANGELOG
RECORD_FILE = re.compile(rf"(\d{{4}}|new)-({SLUG})\.md")
IDEA_FILE = re.compile(rf"(\d{{2,}}|new)-({SLUG})\.md")


def is_record(path: str) -> bool:
    """A decision record's path: the decisions folder's NNNN-<slug>.md or new-<slug>.md."""
    d, _, name = path.rpartition("/")
    return d == DECISIONS and bool(RECORD_FILE.fullmatch(name))


def is_idea(path: str) -> bool:
    d, _, name = path.rpartition("/")
    return d == IDEAS and bool(IDEA_FILE.fullmatch(name))


RELEASE = f"{DIR}/process/scripts/release.sh"
PUBLISH = f"{DIR}/process/scripts/publish.sh"
VERSION = re.compile(r"^\d+\.\d+\.\d+$")

# How badly a move's `<path> § <section>` misses, in order.



# Where a chat drops a file meant for this repo, or another. Untracked: nothing in it is
# authoritative, and it can reach a contract only through `jig staging resolve`.
STAGING = f"{DIR}/project/staging"

# Every stand-alone repo and metarepo keeps a roadmap, its structure there even when empty, so
# work left for later always has a home; a pararepo plans from its metarepo's. Phases and scopes are the owner's decisions; their states are derived from specs and the
# handoffs that landed them, so the file never takes a progress edit.
ROADMAP = f"{DIR}/project/roadmap.json"
SPECS = f"{DIR}/project/specs/"
HANDOFFS = f"{DIR}/process/handoffs/"

# Written from the running copy, never renamed: their content is jig's, not the repo's.
TOOL_FILES = (f"{DIR}/jig.py", FIRMWARE_CHECK, *(f"{RULES_DIR}/{n}" for n in (*RULE_FILES, *GONE_RULE_FILES)),
              *(f"{TEMPLATES}/{n}" for n in (*TEMPLATE_FILES, *GONE_TEMPLATE_FILES, "handoff.md", *JSON_TEMPLATES)))
# Coded changes that are neither a move nor a missing board key: (what it does,
# needed(root, after) -> bool, apply(root, here) -> None), where `after` is the tracked paths
# once the moves are made and `here` is the folder holding the running jig.py. Each is keyed
# on something it can see in the repo, never on a version.
SETUP = f"{DIR}/process/scripts/setup.sh"

# One-way messages to this repo's hubnode, each a file its sender wrote. Untracked, as
# staging is: a message is read and done with, never landed, and what the hubnode records
# from it (a decision entry, a spec) is its durable home.
INBOX = f"{DIR}/project/inbox"


def node_dir() -> Path:
    return git_common() / "jig"


def skipped_file() -> Path:
    """Where the newest finished `jig queue --full` run in this checkout left the steps its check
    skipped, a line each: the checkout's own, so one checkout's run never speaks for another's."""
    return Path(git("rev-parse", "--absolute-git-dir")) / "jig" / "skipped"
