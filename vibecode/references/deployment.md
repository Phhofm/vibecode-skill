# Deployment — build locally, ship images, keep servers clean

Load when: the user discusses deployment, asks how to ship an app, or a
project reaches the point where it should run on a server.

## The default (discuss first, then apply unless the code argues better)

- **Dockerize first.** Propose containerization when a project is
  deployable — the exception needs an argument (e.g. a local vLLM
  instance on the server), not the other way around.
- **Dev/prod separation is a build property, not a folder.** Dev
  dependencies live in dev groups; production images are built
  multi-stage so they carry only runtime needs. Two compose files:
  `docker-compose.yml` (dev: binds source, dev deps) and
  `docker-compose.prod.yml` (prod: registry images, prod env).
- **Build locally, push to the registry.** Production images are built
  on the dev machine and pushed to the GitLab container registry —
  never built on the server.
- **Test the built image before tagging it.** The prod image runs
  locally against the dev compose stack — a containerized local
  database (e.g. MariaDB) with mockup/simulated data, never the live
  one. Smoke test: healthcheck green, the primary flow works (browser
  pass per visual-ux.md when a tool is available). The image that
  passed is the image that ships — same digest, no rebuild between
  test and push.
- **Tag every image with the commit hash** (plus the semantic version):
  a bad deploy rolls back with a `docker compose pull` of the previous
  tag and `up -d`. Rollback is a two-command story, not an
  investigation.
- **The server stays clean.** One folder per app with exactly:
  `docker-compose.yml` (prod, Traefik labels included), `.env`,
  volumes (public/static files, user uploads). No source code, no dev
  trees, no build artifacts on the server — a full dev checkout in
  production is the anti-pattern this rule exists for.
- **Deploy = pull + up**: `docker compose pull && docker compose up -d`.
  Traefik routes via labels; each app is its own subdomain entry.

## Discuss with the user

- Before a first deployment, ask how they ship (registry? server
  layout? Traefik?) — the team's existing standard wins over this
  default.
- Propose dockerization when a project has none, with the compose
  split above as the concrete offer.

## Hardening worth adding by default

- `healthcheck` in the prod compose + `docker compose up -d --wait` —
  a deploy only counts when the container is actually healthy.
- `.env` with 600 permissions; never committed.
- `docker image prune -f` on the server after a successful deploy —
  old tags stay in the registry for rollback.

## Honesty

- Native-process exceptions (LLM runtimes, GPU workloads) are
  legitimate — argue them, don't dockerize for doctrine.
