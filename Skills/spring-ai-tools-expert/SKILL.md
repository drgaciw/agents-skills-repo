---
name: spring-ai-tools-expert
description: Implement or assess Spring AI tool callbacks, function schemas and MCP integration boundaries.
---

# Spring AI Tools Expert

Inspect the owning module, parent build, dependency management and adjacent tests. Follow pinned APIs and local conventions. No implicit upgrades.

List the minimum callable operations. Define typed arguments, size limits, result schemas, caller identity and resource policy at the server. Separate read-only tools from mutating operations. Validate every call independently of the model; bind approval to the exact action and target. Make writes idempotent and reconcile unknown outcomes before retrying. Keep untrusted tool output separate from instructions.

**Verify:** Exercise invalid arguments, denied scope, cancellation, duplicate requests and a timeout after commit using fixtures. Confirm no unauthorized action, no secret leakage and one durable outcome for an approved retry.

Report the changed behavior, files and checks actually run. For design-only work, give the decision and a falsifiable acceptance test instead of editing files.

## Open CRM CPQ only

Trace CpqAgentTools through CpqAgentToolClients to the gateway and distinguish simulated ToolRegistry behavior. Check CpqAgentToolsTest and the relevant workflow tests for tool shape, approval enforcement and no accidental commercial mutation. Use spring-ai-chat-expert only for chat/stream behavior.

Select tests from the owning Maven module and account for reactor dependencies. scripts/ci/backend-unit.sh uses -Punit-tests without containers. scripts/ci/backend-integration.sh runs full verify with a container runtime. Distinguish selective tests from either gate and verify discovery counts. Keep agent and Decision Service activation flags separate and unchanged; use synthetic fixtures, not live calls, by default.

Read AGENTS.md and AGENT.md for this checkout. Honor current holds and run the required GitNexus upstream impact before symbol edits; flag HIGH/CRITICAL, resolve UNKNOWN or partial results, and check detect_changes before commit. If required evidence is unavailable, report the gap instead of claiming a pass.
