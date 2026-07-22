---
name: ui-journey-storming
description: >-
  Recover user journeys, screen flows, and UI-side domain events from a legacy Angular
  codebase: route trees, guards, navigation calls, form flows, and dispatched actions.
  Use during frontend discovery and context alignment to reconstruct what users actually
  do and where domain boundaries show up in the UI. Triggers: user journey, screen flow,
  UI event storming, navigation map, journey mapping from code.
---

# UI Journey Storming

The frontend sibling of reverse event storming: reconstruct the user journeys and the
domain events the UI initiates, from code rather than workshops. Journeys are to frontend
decomposition what transactions are to backend decomposition — the thing a boundary must
not cut carelessly.

## Where journeys hide in Angular code

| Source | What it reveals |
|---|---|
| Route tree + lazy chunks | the intended feature areas and their entry points |
| Guards/resolvers | preconditions and journey ordering (auth, wizard step gating, unsaved-changes) |
| `router.navigate(...)` call sites | the actual journey graph — who sends users where, and under what condition |
| `routerLink`s in templates | the navigational surface users see |
| Form groups + submit handlers | the commands users issue (each meaningful submit ≈ a domain command) |
| Dispatched actions/effects (NgRx etc.) | UI-side commands and the API calls they trigger |
| Dialogs/wizards/steppers | multi-step processes — journey segments that must stay atomic for the user |
| Query params/deep links | journey states that are bookmarkable contracts with users |

## Procedure

1. **Build the journey graph.** Nodes = routes (from the route map); edges = every
   `router.navigate`/`routerLink` with its trigger condition and source file:line. Include
   dialog/wizard pseudo-routes.
2. **Recover commands.** For each screen: submit handlers, dispatched actions, and the
   API calls they cause (join with the api-call-matrix). Name commands in business
   language (`SubmitClaim`, not `onSave()`), reusing the backend glossary where it exists.
3. **Recover UI-side events.** What the user learns happened: success toasts, status
   badges changing, list refreshes, notification bells. Map to backend domain events where
   they exist (`ClaimApproved` toast ↔ backend event); UI events with no backend
   counterpart are either polling hacks (note them) or missing backend events (escalate).
4. **Trace the top journeys end to end.** For the N business-critical journeys (ask the
   user which, or infer from route churn + guard density): the route sequence, commands
   issued, contexts touched (via API calls per step). Render each as a Mermaid sequence/
   flow diagram.
5. **Score boundary crossings.** Per journey: which proposed context boundaries it
   crosses, and how — *navigational* crossing (link to another area: cheap), *data*
   crossing (one screen renders another context's data: composition needed), *transactional*
   crossing (one submit mutates multiple contexts: the expensive kind — needs a backend
   saga or a boundary challenge).
6. **Find the pivots.** Screens where vocabulary, actor role, or backing API group changes
   (browse → checkout; self-service → back-office) — journey pivots corroborate context
   boundaries exactly like pivotal events do on the backend.

## Output format

`journey-map.md`: the journey graph (Mermaid), the command harvest table (command, screen,
handler file:line, API call, backend context), the top-journey traces, and the
boundary-crossing scorecard per journey (navigational / data / transactional counts per
boundary). Every row cites file:line.

## Pitfalls

- The route tree is the *intended* structure; `router.navigate` call sites are the
  *actual* one. When they disagree, trust the call sites.
- Menu/nav components link everywhere — exclude global chrome from crossing counts or
  every boundary looks violated.
- A wizard's steps are one journey segment, not candidates for different remotes, no
  matter what the route paths suggest.
- Deep-link contracts are invisible in code reviews but sacred to users (bookmarks,
  emailed links, ops runbooks) — harvest query-param usage deliberately.
