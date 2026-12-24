---
name: autostart
description: Show the owner the run card - a one-line shell command they run themselves - that lets their desktop app start the sessions `jig next` names without a permission prompt, one entry per major desktop app. Use on "/jig:autostart", or when the owner asks how to stop the hubnode asking before it starts a session. Shows the command; never runs it.
---

The hubnode starts each session `jig next` names without asking (`/jig:hubnode`, Assigning a
step). The desktop app may still stop each start at a permission prompt. One allow rule in the
owner's own settings lifts that prompt. This skill shows the command that adds it.

1. Find the app from the session's tools and settings. When you can't tell, ask the owner
   which app, naming the entries below.
2. Show that app's entry: its command in a `bash` block, then what it changes. An entry not
   filled in yet says so and shows no command.
3. Never run the command yourself. The settings are the owner's file, and the host blocks the
   agent from editing them. Once the owner has run it, the next start goes through without the
   prompt.

## Claude

Adds `mcp__ccd_session__start_session`, the session-start tool, to `permissions.allow` in
`~/.claude/settings.json`. An allow rule resolves before auto mode's check. The command creates
the file or the section when either is missing, keeps every other setting, adds nothing twice,
and copies the old file to `settings.json.bak` before it writes. Text outside ASCII stays as
written. A file that isn't valid JSON stops it with an error, and nothing is written.

```bash
python3 -c 'import json,os,shutil;p=os.path.expanduser("~/.claude/settings.json");r="mcp__ccd_session__start_session";e=os.path.exists(p);d=json.load(open(p,encoding="utf-8")) if e else {};a=d.setdefault("permissions",{}).setdefault("allow",[]);n=r not in a;a+=[r]*n;e and n and shutil.copy(p,p+".bak");os.makedirs(os.path.dirname(p),exist_ok=True);n and open(p,"w",encoding="utf-8").write(json.dumps(d,indent=2,ensure_ascii=False)+"\n");print("added "+r if n else r+" is already allowed")'
```

## Cursor

Not filled in yet: no command.

## Codex

Not filled in yet: no command.

## Windsurf

Not filled in yet: no command.

## VS Code

Not filled in yet: no command.
