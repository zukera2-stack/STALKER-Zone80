# Zone80 agent audit

Use Python 3.12 and install PyYAML 6.0.2. Run from the reference checkout.

```sh
python tools/agent_audit/cli.py
python tools/agent_audit/cli.py --roster team-roster.json --live agents.json --global-skills ~/.codex/skills --checkout ../other-copy
python -m unittest discover -s tests/agent_audit
```

Repeat --checkout for each working copy. Supply the Concord list_agents JSON array as agents.json.
The roster uses administrator.id and workers[].id. Keep these files private.
For offline comparison, --snapshot accepts an object with optional roster, live and hashes keys.
Each hashes entry maps a source label to skill folder names and lowercase SHA-256 digests
of SKILL.md encoded as UTF-8 without BOM with LF endings. The global label allows partial coverage.
Use a clean main checkout as the reference when checking drift against GitHub.

The CLI prints JSON and exits 1 on CRITICAL findings. WARNING and INFO are advisory.
Require the audit job in branch protection to enforce a merge gate. CI runs daily at 03:17 UTC,
on pull requests, on main pushes and on manual dispatch. Hosted CI validates repository inputs only.
Missing optional sources appear as INFO. No agents are contacted or modified.

Scope covers relative inline Markdown file links in the routing documents and skills,
mandatory routing references, skill metadata, role IDs, current package fields, issue URL format
and known D12 channel conflicts. It does not resolve remote links, interpret arbitrary prose,
verify task freshness, certify a handoff or grant permissions.
