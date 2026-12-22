# Hilli in Paperless (MSI test build)

The Paperless UI posts to the same-origin `POST /api/hilli/chat/` endpoint. The browser never receives an upstream URL or token. The Django view requires a signed-in user and checks document view permission before forwarding a document ID and title. Document contents are not forwarded.

Configure the Paperless container with `HILLI_CHAT_URL` (HTTPS endpoint) and `HILLI_CHAT_TOKEN` (server-side bearer credential). The upstream adapter contract is JSON request `{ "message": "...", "source": "paperless-ngx", "document": { "id": 123, "title": "..." } }` and JSON response `{ "reply": "..." }`. The `document` member is absent outside document pages. The adapter can select a Hilli agent harness internally; Paperless need not change when that selection changes. Until an adapter is deployed and configured, the chat reports that Hilli is not connected.

The MSI test image is based on Paperless 3.1.3 and copies only the Angular frontend plus `paperless/urls.py` and `paperless/hilli_chat.py`. It leaves the document model, migrations, and data volumes unchanged. The source branch is `feature/hotti-hilli-paperless`, based on upstream v3.1.3, with Hotti74's fork configured as the `hotti` remote. The fork's `dev` branch is newer and should be merged deliberately after this test build is accepted.

## MSI deployment and rollback

The test deployment adds `E:\docker\paperless-ngx\docker-compose.hotti.yml`, selecting local image `hotti-paperless-ngx:3.1.3-test` for the `paperless` service. Original Compose and env files were copied to `docker-compose.pre-hotti.yml` and `docker-compose.pre-hotti.env`. Restart only `paperless` with project name `paperlessv2` and the base plus test override files. To roll back, run the same Compose command with only the base file and `--force-recreate --no-deps paperless`. Keep project name `paperlessv2` so existing volumes are selected.

Only the `en-US` and `de-DE` frontend assets were copied into the MSI overlay image. Other Paperless locales use the original 3.1.3 assets until a complete locale image is built. No Hilli upstream is configured in the MSI test container yet; authenticated requests receive HTTP 503 with a clear UI message.
