# Paperless / Hilli checkpoint — 22 December 2026

## Status and source

This is an **unfinished test build** on the user's MSI. The latest running container was inspected as `healthy` after deployment. The public Angular `de-DE` JavaScript and CSS hashes matched the latest local build. A fresh signed-in visual check of this exact last build did **not** complete because the browser automation was interrupted. Earlier signed-in checks showed the new dashboard, a live Hilli reply, and the document list and detail pages; those checks preceded the final logo and list-width fix. The user says the UI still does not closely match `Beispieldashboard.jpeg`; that assessment is correct.

Source checkout: branch `feature/hotti-hilli-paperless`, based on upstream Paperless-ngx `v3.1.3`, with remote `hotti` pointing at `git@github.com:Hotti74/paperless-ngx.git`. The user's `dev` branch is newer (3.6.3) and has not been merged. The local source is under `work/paperless-ngx` in this Codex workspace. The branch includes the Angular dashboard, persistent Hilli panel, Django adapter, VPS bridge source and these notes. No credentials are committed.

## Deployment and verification

- Public test URL: `https://paperless.hotti-ai-network.de/dashboard` (Authelia sign-in required).
- MSI access from the Mac used Tailscale `100.127.116.118` through the `vps` SSH jump host. The old LAN address `192.168.2.97` was unreachable.
- MSI Compose project: `paperlessv2`. Base files in `E:\docker\paperless-ngx\docker-compose.yml` and `docker-compose.env`; added override `docker-compose.hotti.yml` and server-side `hilli.env`.
- Existing base backups: `docker-compose.pre-hotti.yml` and `docker-compose.pre-hotti.env` in the same folder. The original bind mounts for `data`, `media`, `consume`, `export` and `tmp` remained attached. Do not delete these folders or volumes.
- Current test image: `hotti-paperless-ngx:3.1.3-hotti`, equivalent to build tag `3.1.3-dashboard4`. Build context on MSI: `E:\docker\paperless-ngx\hotti-build-dashboard4` from `hotti-paperless-msi-dashboard4.tar.gz`. The image is based on official Paperless 3.1.3; it overlays `de-DE` and `en-US` UI assets, Django route/view, and index template.
- Final local `pnpm build` exited 0. Final public SHA-256 for `de-DE/main.js` matched local `4aa8619b...` and `styles.css` matched `c8f9e941...`; logo URL returned HTTP 200. The public dashboard HEAD request redirected to Authelia, as expected. MSI container health became `healthy` after recreation. A previous signed-in browser/API check returned a real Hilli reply through the bridge. The final build needs a fresh signed-in visual and chat check.
- The previous UI looked unchanged because the official image served stale precompressed `.br`/`.gz` frontend files. The Dockerfile removes those stale variants for `de-DE` and `en-US`; the Django template also adds `?hotti=20261222-dashboard4` to changed asset URLs.
- A previous signed-in Paperless check showed 156 documents, 75 in inbox and 105 tags. The final deployment kept the same mounts; those counts were not refreshed after the last restart.

To inspect on MSI: `docker inspect paperlessv2 --format "{{.State.Health.Status}} {{.Config.Image}}"`. To recreate with the test override, run `docker compose -p paperlessv2 --project-directory E:\docker\paperless-ngx -f E:\docker\paperless-ngx\docker-compose.yml -f E:\docker\paperless-ngx\docker-compose.hotti.yml --env-file E:\docker\paperless-ngx\docker-compose.env --env-file E:\docker\paperless-ngx\hilli.env up -d --force-recreate --no-deps paperless`. To roll back, use only the base Compose file and `docker-compose.env` with `up -d --force-recreate --no-deps paperless`; retain all mounts and the test files for later comparison. The base image tag is selected by the base Compose file.

## Hilli connection

The Angular panel is inside the Paperless app frame and sends same-origin `POST /api/hilli/chat/`. Django requires a signed-in user and checks Paperless document view permission before forwarding only a document ID and title. Document contents are **not** forwarded. The server-side adapter reads `HILLI_CHAT_URL` and `HILLI_CHAT_TOKEN`; neither belongs in the browser or Git. On this test deployment the URL reaches the VPS over Tailscale. The VPS bridge source is under `integrations/hilli-paperless-bridge/` and its deployment is in `/opt/hilli/paperless-bridge/`, bound to the VPS Tailscale address on port 8127, with the bearer token stored as a server-side secret. It calls AgentOS with `litellm:deepseek-flash` and a restricted Hilli persona. A real request returned `Hilli verbunden.` through the bridge and through a signed-in Paperless test. This is a working text chat bridge, **not** Hilli's full tool and memory system. A fixed interface allows a different backend/harness to be substituted in the VPS bridge, but there is no user-facing harness picker yet.

## Gap to the reference design

Reference: `/Volumes/ScanDisk_2TB/hotti-ai-network/Beispieldashboard.jpeg` and `design full.md`. The image is a concept with fabricated numbers, agent activity and document claims. Those must not be copied as live facts.

- Implemented: dark indigo surfaces, amethyst/rose accents, 260px sidebar and 68px topbar styling, Paperless data KPIs, latest real documents, upload widget, and persistent right-side Hilli chat. The final build also fixes the broken logo URL and reduces document-card columns when the chat occupies the right side.
- Still different: the reference has four KPI cards in one row, a wide document table with category/filter tabs, a Hilli companion card and agent timeline in a fixed right column, a docked sidebar Hilli entry, richer topbar actions, and a redesigned navigation hierarchy. The current dashboard uses a 2-by-2 KPI arrangement and stacked document/upload sections at common desktop widths. The chat is a fixed panel and the document list/detail still largely use original Paperless components with theme overrides. Some document titles in the source data are SHA-256-like filenames; the dashboard now falls back to `Dokument #ID` for these, but the normal list/detail still display source titles. No real agent activity or storage statistics were available for the concept's other cards.
- Mobile layout is only CSS-responsive so far. It was not visually verified on a phone viewport after the latest deployment. Document detail is cramped at ~1400px with both sidebar and chat open; further layout work is needed.
- Hilli document-context boundary, a truly useful document-aware answer, and switching between agent harnesses need more work. The current test sends only ID/title, so Hilli cannot summarize document contents.

## Next actions after switching computers

1. Open the public dashboard while signed in and force reload; verify the brand logo, 2-column KPI arrangement, and Hilli answer on the **latest** build.
2. Verify document-list cards at 1400px (should be three across with Hilli open), document detail, and a phone viewport. Fix remaining cramped layouts and align navigation/dashboard closer to the reference using real data only.
3. Decide which Paperless document fields Hilli may access, implement least-privilege retrieval if desired, and test with a document the signed-in user can view. Add server-side harness selection if needed.
4. Port the patch onto the user's newer `dev` branch after the test design and integration are accepted.
