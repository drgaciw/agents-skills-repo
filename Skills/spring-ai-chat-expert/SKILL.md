---
name: spring-ai-chat-expert
description: Implement Spring AI chat, streaming, typed responses, conversation memory and provider error handling.
---

# Spring AI Chat Expert

Inspect the owning module, parent build, dependency management and adjacent tests. Follow pinned APIs and local conventions. No implicit upgrades.

Use the installed ChatClient API and existing application adapter. Separate trusted instructions from messages and retrieved text. Bind memory to the authorized tenant and conversation, with retention limits. Validate typed responses before use. Bound context, streaming time and retries; do not silently switch providers or replay a write after partial output.

**Verify:** Use a deterministic model double for malformed responses, timeout, cancellation after a partial stream and concurrent conversations. Confirm no cross-tenant retrieval or duplicate action. Label real provider tests separately.

Report the changed behavior, files and checks actually run. For design-only work, give the decision and a falsifiable acceptance test instead of editing files.

## Open CRM CPQ only

Locate the actual adapter or direct client under backend/services/ai-service. Do not infer which provider ran from the dependency list. Check AgentRouterFeatureFlagTest and the selected concrete agent test; preserve the difference between cpq-agent-01 and cpq-agent-001. With the agents switch off expect invoke 503, an empty list, and a disabled notice followed by completion on stream, with no agent call. Decision Service has a separate disabled 403 code DECISION_SERVICE_DISABLED; do not mistake an identity refusal for this flag.

Select tests from the owning Maven module and account for reactor dependencies. scripts/ci/backend-unit.sh uses -Punit-tests without containers. scripts/ci/backend-integration.sh runs full verify with a container runtime. Distinguish selective tests from either gate and verify discovery counts. Keep agent and Decision Service activation flags separate and unchanged; use synthetic fixtures, not live calls, by default.

Read AGENTS.md and AGENT.md for this checkout. Honor current holds and run the required GitNexus upstream impact before symbol edits; flag HIGH/CRITICAL, resolve UNKNOWN or partial results, and check detect_changes before commit. If required evidence is unavailable, report the gap instead of claiming a pass.
