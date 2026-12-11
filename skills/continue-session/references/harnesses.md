# Harnesses

Where each harness keeps a session's transcript, and how long its prompt cache lasts.
A harness not listed here counts as cold after 5 minutes, and its transcript is the file named after the session id in its folder in the home directory.

| Harness | Transcript | Prompt cache |
|---|---|---|
| Claude Code | `~/.claude/projects/<project>/<session-id>.jsonl`, where `<project>` is the working directory with `/` and `.` turned into `-` | about an hour for a session in a tab, 5 minutes for a subagent |
| Codex | `~/.codex/sessions/<year>/<month>/<day>/rollout-<time>-<session-id>.jsonl`; decompress an older `.jsonl.zst` with `zstd -d` before reading | not documented: cold after 5 minutes |
| Grok Build | `~/.grok/agent-host/projects/<project>/agent-transcripts/<session-id>/<session-id>.jsonl`; find `<project>` with `ls ~/.grok/agent-host/projects/*/agent-transcripts/<session-id>/` | not documented: cold after 5 minutes |
