# hotti-ai-network Paperless test build

The Angular UI keeps Hilli in the Paperless application shell. Its request goes to same-origin `POST /api/hilli/chat/`; no upstream URL or credential reaches the browser. The Django view requires a signed-in user and checks document view permission before forwarding a document ID and title. It does not send document contents.

The bridge source is in `integrations/hilli-paperless-bridge/`. It listens only on the VPS Tailscale address in the MSI test deployment and requires a random bearer token. The MSI Paperless container reaches it over the encrypted Tailscale network. Django permits HTTP only to a literal address in Tailscale's `100.64.0.0/10` range; other endpoints must use HTTPS. The token exists only in server-side files and container environment. Do not copy it into Git or the browser.

Request contract: `{ "message": "...", "source": "paperless-ngx", "document": { "id": 123, "title": "..." } }`. Response: `{ "reply": "..." }`. The `document` key is absent outside a document page. The bridge currently uses AgentOS with `litellm:deepseek-flash` and a restricted Hilli system prompt. It does not have Paperless document contents or Hilli's other tools. To switch the model or agent harness later, change the VPS bridge configuration or implementation while keeping the Paperless contract stable.

## MSI deployment

The test image is based on Paperless 3.1.3. It replaces the Angular frontend, adds the Django bridge route, and changes the Django index template so CSS and JavaScript have a cache version. The final image also removes stale precompressed `.gz` and `.br` versions of the changed frontend files; otherwise browsers can receive the original Paperless UI despite the new uncompressed files being present.

On the MSI, `E:\docker\paperless-ngx\docker-compose.hotti.yml` selects `hotti-paperless-ngx:3.1.3-hotti`. The latest image was built as `3.1.3-dashboard4` and then tagged `3.1.3-hotti`. The original Compose and env files were copied to `docker-compose.pre-hotti.yml` and `docker-compose.pre-hotti.env`. `hilli.env` supplies the bridge token to Compose. Use project name `paperlessv2` and both the base and test override files when recreating only the `paperless` service. To roll back, run Compose with just the base file and `--force-recreate --no-deps paperless`. The existing document, database, and media volumes remain attached.

Only `de-DE` and `en-US` assets were copied into the MSI overlay. Other languages still use the original 3.1.3 UI. The source branch `feature/hotti-hilli-paperless` is based on upstream v3.1.3 with Hotti74's fork configured as remote `hotti`. That fork's `dev` branch is newer and needs a deliberate merge when updating Paperless.
