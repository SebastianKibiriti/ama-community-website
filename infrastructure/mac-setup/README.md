# AMA Community — Mac gateway and Quick Tunnel

This development setup exposes **only** the local webhook gateway on port 8080. It does not expose the n8n editor on port 5678.

## Requirements
- macOS
- Node.js 20+
- Docker Desktop with the existing local `n8n` container running on port 5678
- Homebrew (used to install `cloudflared` if it is missing)

## Start
From the repository root:

```bash
chmod +x infrastructure/mac-setup/start-dev.sh
./infrastructure/mac-setup/start-dev.sh
```

The first run creates two separate 64-character secrets in the macOS login Keychain: one for gateway authentication and one for Meta webhook verification. They are not written to the repository or printed to the terminal. The script starts the gateway and a Cloudflare Quick Tunnel and prints the temporary public URL.

Keep the Terminal window open. Press Ctrl+C to stop both processes.

## Configure Render
In the Render dashboard for `ama-community-whatsapp-receiver-no5y`, set:

- `WHATSAPP_VERIFY_TOKEN`: the Keychain value named `AMA_WHATSAPP_VERIFY_TOKEN`. Copy it with the command shown by the launcher, or run `security find-generic-password -a "$USER" -s "AMA_WHATSAPP_VERIFY_TOKEN" -w | pbcopy`.
- `META_APP_SECRET`: Meta app → Settings → Basic → App Secret.
- `N8N_WEBHOOK_AUTH_TOKEN`: the Keychain secret created by the script. To copy it directly to the clipboard without displaying it, run:
  ```bash
  security find-generic-password -a "$USER" -s "AMA_N8N_WEBHOOK_AUTH_TOKEN" -w | pbcopy
  ```
- `N8N_WEBHOOK_URL`: the printed tunnel URL plus `/webhook/ama-whatsapp-incoming`.

Save all four variables in Render. Render will deploy automatically. Do not send secrets in chat, commit them, or include them in screenshots.

## Verify
After Render reports the deployment is live:
- Open `https://ama-community-whatsapp-receiver-no5y.onrender.com/health`.
- Open the printed tunnel URL plus `/health`.
- Both should return JSON with `ok: true`.

The public health endpoint proves the gateway is reachable; it does not prove that an n8n workflow is configured. The current backup query found zero active workflows. Create and activate the n8n webhook workflow at `POST /webhook/ama-whatsapp-incoming` before expecting message events to be processed.

## Limitations
- Quick Tunnel URLs are temporary and can change after a restart. Update Render's `N8N_WEBHOOK_URL` whenever the URL changes.
- This is a development bridge, not a production-grade reliable queue. A Mac sleep, network outage, cloudflared exit, or local n8n downtime interrupts delivery.
- Do not expose the n8n editor publicly. Do not change, recreate, or delete the existing n8n Docker container as part of this setup.
