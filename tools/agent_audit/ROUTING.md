# Role routing v1

Read the [entry point](../../AGENT_START.md) and current owner decisions first.
Use the registered Concord role and actual task ID. A role card narrows method
selection. It grants no permissions and its scenario is a fixture, never a task.
The map package does not assign work to another role. Resolve scope against the
specific assignment. Stop only conflicting operations and continue independent checks.

Run `python tools/agent_audit/routes.py zone80-buildings EXAMPLE` with the actual
role and task. Keep output private. Load only relevant methods from the returned
list. Add --native for approved Arma QA. The installed launcher governs preflight,
resource leases, evidence and cleanup. Resolve modeling and navigation from the
installed Codex skills, tool workflow from the local project and tracked methods
from the reviewed reference revision. Retain the global modeling additions for
small print and launcher routing. Ignore historical instructions where superseded.

Before transfer record the task, request UUID, owner decision scope, input hashes,
last verified artifact, open blockers and next gate in the existing handoff.
Follow Concord CHAT_HANDOFF and SUPERVISION_PROTOCOL. Compare the saved route with
--previous in the receiving chat. A mismatch requires reconciliation. A match
does not authenticate a chat or prove task ownership. Confirm live binding and
review outstanding messages before acting. Avoid duplicate dispatch on retries.

Distribute the reviewed revision in a separate checkout. Retain prior revisions
for rollback, and never overwrite another agent's index or private references.
Increment release on routing changes and run both audit test suites. For rollback
select the previous reviewed checkout and reconcile any handoff made since then.

## Private instruction snapshot

Run `python tools/agent_audit/stage.py NEW_DIRECTORY --local GLOBAL_SKILLS --local PROJECT_SKILLS`
in the reviewed checkout. Use a new private directory outside the repository.
The command stages the manifest and 13 verified instruction texts only. Use the
original approved installation for supporting scripts, relative references and
native tools. Never run a script from the snapshot or publish private files.
Changing a pinned digest requires reviewing its method changes and updating the
manifest. Verify all consumers before retiring a prior revision.
