# Security and Privacy

## What this repository deliberately excludes
`.env`, `auth.json`, OAuth/session token files, vault and credentials directories, both Chrome profiles (cookies, `Login Data`), Hermes `state.db`, memory files and session logs, OmniRoute `storage.sqlite` (contains OAuth tokens and call logs) and `.env`, Google OAuth client secrets, the Telegram bot token, user/chat identifiers, account e-mail labels, build output (`sim1/`, `node_modules`, `.venv`), and heap/report artifacts from browser tests.

## How the release was produced
An explicit **allowlist** of files was copied (no directory sync); machine paths were removed or parameterized (`HERMES_BROWSER_WORKSPACE`, `HERMES_GATEWAY_URL`, `HERMES_GATEWAY_API_KEY`); OmniRoute data was read read-only, credential columns never selected, account labels dropped. See `scripts/scan_release.py` and the pre-publication report for scan results.

## Runtime security posture (summary)
Local-only loopback between Hermes and the model gateway; read-only Google scope; allow-listed Telegram user; isolated automation browser profile; default-deny desktop gateway; no credential extraction. Prompts and tool results **do** leave the machine to LLM providers. See [threat-model.md](threat-model.md).

Report a vulnerability via [SECURITY.md](../SECURITY.md).
