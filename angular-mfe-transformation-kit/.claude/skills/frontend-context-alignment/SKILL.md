---
name: frontend-context-alignment
description: >-
  Method for mapping a legacy SPA onto backend bounded contexts: the three-evidence rule,
  handling cross-context screens, composition pattern selection, state ownership, and when
  to challenge a backend boundary. Use during frontend alignment when assigning routes to
  micro-frontends or resolving screens that span domains. Triggers: frontend bounded
  context, route to context mapping, cross-context screen, micro-frontend boundaries,
  UI domain alignment.
---

# Frontend Context Alignment

The frontend inherits its boundaries from the backend context map (upstream truth) and
maps its UI onto them. The output is a route→context matrix, a cross-context screen
register, and a state ownership map — with contested cases handled honestly rather than
averaged away.

## The three-evidence rule

Every route gets three votes for its owning context:

1. **API vote** — which context's endpoints the route's components/effects call
   (dominant caller wins; mixed calls = split vote).
2. **Vocabulary vote** — whose glossary terms the components, models, and labels use.
3. **State vote** — whose state slice the route reads/writes.

3–0 or 2–1 with a weak dissent → `clean` / `leaning`. Genuine splits → `contested`, into
the cross-context screen register. Never resolve a contested row by fiat in the matrix —
the register is where the reasoning lives.

## Cross-context screens: the pattern menu

For each screen spanning contexts, choose deliberately:

| Pattern | Mechanism | Choose when | Cost |
|---|---|---|---|
| Primary-owner + navigation | screen belongs to its dominant context; other contexts' data reduced to links/summary chips | data crossing is shallow (ids, names, statuses) | occasional extra click |
| Composition via exposed component | owner remote embeds another remote's federated component | a rich foreign widget is genuinely needed in place (payment form in checkout) | a federation contract to version and test — budget these |
| Shell-level composition | shell route composes several remotes' outlets (dashboards) | genuinely cross-domain landing/overview pages | the screen has no single owner; shell contract grows |
| Backend aggregation | the owning context's API serves the combined view (its service composes) | data crossing is deep but interaction is single-context | pushes work to backend; needs backend agreement |
| Deliberate duplication | each context renders its own small copy of a trivial shared view | the shared bit is trivial (an address block) | drift risk, usually acceptable |

Default order of preference: navigation > backend aggregation > duplication > exposed
component > shell composition. Exposed components and shell compositions are coupling
budget — spend sparingly and record each in the decision log.

## State ownership

Classify every store/slice/singleton from the state inventory:

- **Context state** → moves into the owning remote; other readers replaced by API calls,
  events, or their own view-state.
- **Platform state** (auth/session, user profile & preferences, feature flags, theme,
  notifications badge) → shell-owned, exposed to remotes via the shell contract only.
- **Journey state** (checkout-in-progress) → owned by the journey's owning context;
  if the journey crosses contexts transactionally, that's a backend saga question, not a
  shared-store question — escalate rather than share the store.
- **Derived/cache state** → each remote caches its own; no shared cache stores between
  remotes.

The litmus test for any "we need shared state" claim: would two backend microservices
share a database table for this? If no, the remotes don't share a store for it either.

## Challenging a backend boundary

UI evidence justifies a boundary *challenge* (never a unilateral redraw) when: one atomic
user task (single submit) mutates two contexts; or a screen needs deep, interactive,
bidirectional data from two contexts such that every composition pattern above is ugly.
Write the challenge with the journey evidence and the cost of each composition workaround
— the joint decision log decides. Frequent navigation, shared lookup data, and dashboard
adjacency are *not* challenges; they are normal cross-context UX.

## Output conventions

`route-context-matrix.md` (route, owner, three votes with evidence file:line, confidence),
`cross-context-screens.md` (screen, contexts, chosen pattern, contract sketch, rejected
alternatives), `state-ownership-map.md` (store → classification → target owner →
replacement mechanism for other readers).
