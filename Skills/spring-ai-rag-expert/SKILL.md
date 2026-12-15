---
name: spring-ai-rag-expert
description: Build or assess retrieval and grounding in Spring AI, including ingestion, access filters, citations and evaluation.
---

# Spring AI Rag Expert

Inspect the owning module, parent build, dependency management and adjacent tests. Follow pinned APIs and local conventions. No implicit upgrades.

Record source ID, version, tenant, access scope, splitter and embedding configuration. Make re-ingestion and deletion idempotent. Enforce authorization before retrieved text reaches the model. Keep retrieval separate from generation; treat passages as untrusted evidence rather than instructions. Cite stable source locations and abstain when support is insufficient.

**Verify:** Test retrieval on labeled questions, an unanswerable question, revoked access, a revised document and conflicting evidence. Measure retrieval quality and answer support separately; report model and index versions.

Report the changed behavior, files and checks actually run. For design-only work, give the decision and a falsifiable acceptance test instead of editing files.

## Open CRM CPQ only

First prove an active retrieval path in backend/services/ai-service. Do not add a vector store or send documents to a provider merely because a chat client exists. Separate rules and approved price evidence from retrieved explanatory text.

Select tests from the owning Maven module and account for reactor dependencies. scripts/ci/backend-unit.sh uses -Punit-tests without containers. scripts/ci/backend-integration.sh runs full verify with a container runtime. Distinguish selective tests from either gate and verify discovery counts. Keep agent and Decision Service activation flags separate and unchanged; use synthetic fixtures, not live calls, by default.

Read AGENTS.md and AGENT.md for this checkout. Honor current holds and run the required GitNexus upstream impact before symbol edits; flag HIGH/CRITICAL, resolve UNKNOWN or partial results, and check detect_changes before commit. If required evidence is unavailable, report the gap instead of claiming a pass.
