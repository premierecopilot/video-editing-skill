# Evals

Three scenarios that check the skill changes what the AI does, not just what it says. Each prompt runs twice, **with and without the skill**, on every model you use. A behavior passes when the transcript shows it; the wording is free.

| id | editor needed | what it proves |
|---|---|---|
| `reel-plan-from-transcript` | no | the genre rules (hook, pacing, captions) shape the plan, and the AI asks before editing |
| `compare-export-to-profile` | no | targets come from measured profiles, fixes are ordered |
| `live-podcast-clip` | yes | safe editing through the MCP: read first, backup, ask before paying |

Run with Claude Code from this repository's root:

```bash
claude -p "$(jq -r '.evals[0].prompt' evals/evals.json) The file is evals/files/reel-transcript.txt."
```

For the run without the skill, use a session where the plugin is disabled. Score each expected behavior 0 or 1 and compare the totals.
