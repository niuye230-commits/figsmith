# Optional Claude Code Power-User Adapter

The main `skills/figsmith/SKILL.md` strictly adheres to the cross-platform
`agentskills.io` frontmatter intersection so it loads cleanly in Antigravity,
OpenAI Codex, and Claude Code without parser warnings.

If you run `figsmith` exclusively inside **Claude Code** and want to auto-approve
read-only retrieval/validation commands without repeated permission prompts, you
can optionally add Claude Code's `allowed-tools` field to your local installed
copy (`~/.claude/skills/figsmith/SKILL.md` or `.claude/skills/figsmith/SKILL.md`):

```yaml
allowed-tools: Read Write Bash(python3:*)
```

Do **not** commit host-specific extensions into the upstream shared `SKILL.md`.
