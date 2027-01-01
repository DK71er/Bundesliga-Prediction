@AGENTS.md

# Agent workflow (Claude Code)
This section is for the main session. Subagents do only their own role.

| Change | Workflow |
|---|---|
| Trivial: typos, comments, docs (including the `AGENTS.md` update before a merge), or a few lines without effect on behaviour | Main session does it directly and runs the checks |
| Small and clear: one place, obvious solution | `coder`, then `reviewer` |
| Everything else, and always for features, models, data handling, dependencies, CI or agent settings | `architect`, owner agrees to the plan, `coder`, `reviewer` |

- If unsure, use the larger workflow. The owner can always choose another one.
- Give each subagent the full task or plan; it does not see this conversation.
- Do not pass a `model` when starting these agents; it would override their configured model.
- Send "must fix" findings back to `coder`, then review again. After two rounds, ask the owner.
