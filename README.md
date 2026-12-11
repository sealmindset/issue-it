# /issue-it

A Claude Code skill that looks after the issues on your GitHub repos, up to the point where you decide.

## What it does

For each new problem reported on a repo you watch, it:

1. Reads the issue.
2. Finds the cause.
3. Writes a fix on a new branch.
4. Tests it.
5. Opens a pull request that links the issue.
6. Tells you, and stops.

It learns from what you accept and reject, and keeps those lessons on your computer.

## Install

macOS or Linux:

```bash
curl -fsSL https://raw.githubusercontent.com/sealmindset/issue-it/main/install.sh | bash
```

Or from a clone: `bash install.sh`. Windows (PowerShell): `.\install.ps1`.

It puts the command in `~/.claude/commands/issue-it.md` and its support files in `~/.claude/issue-it-support/`.
It does not turn anything on. Restart Claude Code afterwards.

## First use

In Claude Code:

```
/issue-it watch <owner/repo>
/issue-it on
```

The first says which repo to watch. The second starts the background check. Until you run it, nothing runs on
its own. The background job works on macOS only for now.

## Who it listens to

You (whoever is signed in to GitHub on the computer it runs on), plus any people you add. On a repo you
don't own, it names the owners and asks whether to listen to them too: saying yes lets them set an agent to
work on your computer by opening an issue. Everyone else gets a label,
`issue-it:needs-owner`, and nothing more: no comment, and their text is never read by the model. If it can't
work out who is trusted, it does nothing and says so.

## How far it goes

It stops at the open pull request. A repo can opt in to merging low-risk changes by itself; none does unless
you set it.

## Where your data lives

On your computer, in `~/.claude/issue-it/`: your settings, its notes on what it is working on, and its lessons.
None of it goes in a repo. The installer never reads, changes or removes that folder.

## Update

Type `/issue-it update` in Claude Code. It checks, shows what is new, installs, and checks again. Or run the
installer again. If you edited an installed file, the installer names it and leaves it alone; `--overwrite`
replaces it.

## Uninstall

By hand:

```bash
rm ~/.claude/commands/issue-it.md
rm -r ~/.claude/issue-it-support
```

If you turned the background job on, run `/issue-it off` first. Your data in `~/.claude/issue-it/` stays until
you delete it yourself.

## Tests

`bash tests/test-install.sh`
