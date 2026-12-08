#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
GATEWAY="$ROOT/infrastructure/gateway"
SERVICE="AMA_N8N_WEBHOOK_AUTH_TOKEN"
VERIFY_SERVICE="AMA_WHATSAPP_VERIFY_TOKEN"
LOG_DIR="$HOME/Library/Logs/AMA-Community"
mkdir -p "$LOG_DIR"
TUNNEL_LOG="$LOG_DIR/cloudflared.log"

if ! command -v node >/dev/null 2>&1; then
  echo "Node.js is required. Install Node.js 20 or later, then run this script again."
  exit 1
fi
NODE_MAJOR="$(node -p 'Number(process.versions.node.split(".")[0])')"
if [ "$NODE_MAJOR" -lt 20 ]; then
  echo "Node.js 20 or later is required; found $(node --version)."
  exit 1
fi

if ! command -v cloudflared >/dev/null 2>&1; then
  if ! command -v brew >/dev/null 2>&1; then
    echo "cloudflared is missing and Homebrew is not installed."
    echo "Install Homebrew, then run: brew install cloudflared"
    exit 1
  fi
  brew install cloudflared
fi

if ! security find-generic-password -a "$USER" -s "$SERVICE" -w >/dev/null 2>&1; then
  SECRET="$(openssl rand -hex 32)"
  security add-generic-password -a "$USER" -s "$SERVICE" -w "$SECRET" >/dev/null
  unset SECRET
  echo "Created a gateway secret in your macOS login Keychain."
fi
if ! security find-generic-password -a "$USER" -s "$VERIFY_SERVICE" -w >/dev/null 2>&1; then
  SECRET="$(openssl rand -hex 32)"
  security add-generic-password -a "$USER" -s "$VERIFY_SERVICE" -w "$SECRET" >/dev/null
  unset SECRET
  echo "Created a separate Meta webhook verification token in your macOS login Keychain."
fi

export N8N_WEBHOOK_AUTH_TOKEN
N8N_WEBHOOK_AUTH_TOKEN="$(security find-generic-password -a "$USER" -s "$SERVICE" -w)"
export N8N_ORIGIN="http://127.0.0.1:5678"
export PORT="8080"

if [ ! -d "$GATEWAY/node_modules" ]; then
  (cd "$GATEWAY" && npm install --omit=dev)
fi

if ! curl -fsS http://127.0.0.1:5678/healthz >/dev/null 2>&1; then
  echo "Warning: local n8n health endpoint did not respond at http://127.0.0.1:5678/healthz."
  echo "The gateway can start, but forwarding will fail until n8n is running."
fi

cd "$GATEWAY"
node server.js &
GATEWAY_PID=$!
TUNNEL_PID=""

cleanup() {
  kill "$GATEWAY_PID" 2>/dev/null || true
  if [ -n "$TUNNEL_PID" ]; then kill "$TUNNEL_PID" 2>/dev/null || true; fi
  wait "$GATEWAY_PID" 2>/dev/null || true
  if [ -n "$TUNNEL_PID" ]; then wait "$TUNNEL_PID" 2>/dev/null || true; fi
}
trap cleanup EXIT INT TERM

for i in $(seq 1 20); do
  if curl -fsS http://127.0.0.1:8080/health >/dev/null 2>&1; then break; fi
  sleep 1
done
if ! curl -fsS http://127.0.0.1:8080/health >/dev/null 2>&1; then
  echo "Gateway failed its local health check."
  exit 1
fi

cloudflared tunnel --no-autoupdate --url http://127.0.0.1:8080 >"$TUNNEL_LOG" 2>&1 &
TUNNEL_PID=$!

echo
echo "AMA local gateway is running. Keep this Terminal window open."
echo "Waiting for a Cloudflare Quick Tunnel URL..."
for i in $(seq 1 60); do
  URL="$(grep -Eo 'https://[a-z0-9-]+\.trycloudflare\.com' "$TUNNEL_LOG" | head -n 1 || true)"
  if [ -n "$URL" ]; then
    echo
    echo "Tunnel URL: $URL"
    echo "Render N8N_WEBHOOK_URL must be set to:"
    echo "$URL/webhook/ama-whatsapp-incoming"
    echo
    echo "Copy the gateway secret into Render's N8N_WEBHOOK_AUTH_TOKEN field:"
    echo "security find-generic-password -a \"\$USER\" -s \"$SERVICE\" -w | pbcopy"
    echo "Copy the verification token into Render's WHATSAPP_VERIFY_TOKEN field:"
    echo "security find-generic-password -a \"\$USER\" -s \"$VERIFY_SERVICE\" -w | pbcopy"
    echo "Do not paste that secret into chat, a GitHub file, or a screenshot."
    echo
    echo "Gateway health: http://127.0.0.1:8080/health"
    echo "Public health: $URL/health"
    echo "Stop the gateway and tunnel with Ctrl+C."
    break
  fi
  if ! kill -0 "$TUNNEL_PID" 2>/dev/null; then
    echo "cloudflared exited. Recent log:"
    tail -n 30 "$TUNNEL_LOG"
    exit 1
  fi
  sleep 1
done

if [ -z "${URL:-}" ]; then
  echo "No Quick Tunnel URL appeared. Check $TUNNEL_LOG"
  exit 1
fi

wait "$TUNNEL_PID"
