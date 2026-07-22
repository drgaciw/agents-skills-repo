---
name: mfe-container-delivery
description: >-
  Containerized delivery for micro-frontends on a dedicated frontend layer, separate from
  backend service containers: per-remote nginx images, runtime environment config,
  manifest-driven composition, caching and cache-busting, CSP, health/version endpoints,
  and Kubernetes deployment shape. Use when building or reviewing the MFE build/deploy
  pipeline or frontend container infrastructure. Triggers: frontend container, nginx
  image, MFE deployment, static asset caching, CSP, frontend kubernetes.
---

# MFE Container Delivery

Each remote and the shell ship as independent container images of static assets behind
nginx, deployed on a **frontend container layer** — its own namespace/node pool, its own
scaling and release cadence — fully decoupled from the backend service containers. The
frontend layer reaches the backend only through the published gateway, like any other
client.

## Image shape (per remote and shell)

- Multi-stage build: Nx build (affected only) → `nginx:alpine`-based final image holding
  that one project's `dist/`. One remote = one image = one release unit; no fleet image.
- **Runtime config, not build config:** the image is environment-agnostic. Environment
  values (gateway URL, flag-service URL, manifest URL) land via an entrypoint that
  templates `env.json`/`env.js` from container env vars at startup; the app fetches it at
  bootstrap. Rebuilding to change an endpoint is a pipeline smell.
- nginx per image serves: the assets with correct caching (below), gzip/brotli
  pre-compressed files, SPA fallback (`try_files ... /index.html`) — shell only; remotes
  serve bundles, they don't own navigations — and two endpoints: `/healthz` (static 200)
  and `/version.json` (git SHA, build time, contract version — the gatekeeper and the
  composition smoke read this).

## Composition at deploy time

The shell's `federation.manifest.json` is **deploy-layer configuration** (ConfigMap or
config service), mapping each remote name → that environment's remote URL + version. A
remote release = push image, update its manifest entry; the shell redeploys never.
Environment promotion = promoting image + manifest entry together. Keep the previous
remote version's assets live during the overlap window (below) so in-flight sessions
finish on the bundle they started with.

## Caching and cache-busting

- Hashed bundle filenames: `Cache-Control: public, max-age=31536000, immutable`.
- `index.html` (shell), `remoteEntry`/manifest files, `env.json`, `version.json`:
  `no-cache` (revalidate always) — these are the moving pointers into the immutable pile.
- **Overlap window:** old hashed bundles remain served for N hours after a release
  (don't rm -rf the old dist from the image's predecessor while sessions reference it —
  in practice: keep the prior image's ReplicaSet routable during the window, or publish
  assets to a CDN/bucket where versions accumulate and images only carry pointers).
  Lazy-chunk 404s after deploys are the classic MFE outage; the overlap window is the cure.
- CDN in front where available; the container layer is then origin.

## Security

- CSP set at the shell's nginx (the document origin): `script-src` limited to self + the
  remotes' origins from the manifest (no `unsafe-eval` — esbuild/Native Federation output
  doesn't need it), `connect-src` limited to the gateway + telemetry, `frame-ancestors`
  per embedding policy. Keep the manifest and CSP in sync mechanically — a remote origin
  added to one but not the other fails loudly in staging, not production.
- Standard headers on every image: `X-Content-Type-Options`, `Referrer-Policy`, HSTS at
  the edge. Auth tokens never in `localStorage` if the org standard says cookie-based —
  follow the shell contract; nginx adds `Cache-Control: no-store` on `env.json` if it
  ever carries anything sensitive (better: it never does).

## Kubernetes shape (frontend layer)

Per remote: Deployment (2+ replicas, tiny requests — nginx serving statics is cheap),
Service, and an Ingress/gateway-route under the single frontend host with path-based
routing where the edge serves legacy vs. shell during increment zero. Rolling updates
with maxUnavailable=0; readiness = `/healthz`. The frontend namespace has no egress to
backend pods — only to the gateway — making the layer separation a network policy, not a
convention.

## CI/CD flow

PR: `nx affected -t lint,test,build` + boundary and contract fitness. Merge: affected
remotes → image build → staging deploy → composition smoke (shell + deployed manifest
walks one route per remote, reads `/version.json`s) → manifest promotion per environment
with the increment's flag ramps. Release cadence per remote is independent by
construction; the pipeline's job is to keep it that way — any step that serializes the
fleet (a shared image, a manifest rebuild step that touches all entries) is debt to
remove.
