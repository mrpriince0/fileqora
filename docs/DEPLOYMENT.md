# Production deployment
The backend needs LibreOffice, long-running processes and local disk, so it cannot run on Vercel
serverless. Use a VPS (2 vCPU, 4 GB RAM is a sensible start) with Docker.

1. Point `example.com` and `api.example.com` at the server.
2. Create `backend/.env` from `.env.example`; set `CORS_ORIGINS=https://example.com`.
3. `NEXT_PUBLIC_API_URL=https://api.example.com NEXT_PUBLIC_SITE_URL=https://example.com docker compose up -d --build`
4. Put Caddy or Nginx in front for HTTPS. In compose, bind ports to `127.0.0.1:` only.
5. Behind a proxy, add `--proxy-headers --forwarded-allow-ips=<proxy ip>` to the uvicorn command,
   otherwise all visitors share one rate limit.
6. Make sure the proxy's body limit is at least `MAX_TOTAL_MB` and that it does not log query
   strings (they hold download tokens).

## Security before going public
- **Block outbound network access from the backend** (firewall rule). Document converters can be
  tricked into fetching URLs; the upload checks reduce this risk but do not remove it.
- Keep LibreOffice and Python packages updated.
- Leave `ENABLE_LEGACY_OFFICE=false`.
- Consider an antivirus scan (ClamAV) and a tmpfs or size-limited volume for job storage.
