# SIK — Local ↔ Online Agentic Gateway Protocol (`proposal-only`)

This specification documents the reference procedure to connect a **local proactive agentic instance** (running behind NAT on an operator's machine) with an **online agentic instance** (e.g. cloud-hosted SPEACE cell) under **SIK-I0** and **SIK-I9** governance.

## 1. Architecture & Trust Model

- **Asymmetric reachability:** The online instance initiates outbound HTTPS requests to the local gateway exposed via an authenticated HTTPS tunnel (e.g. `ngrok`, `cloudflared`, or Tailscale).
- **Untrusted transport:** The HTTPS tunnel and Bearer token are transport-level controls only. Cryptographic trust comes exclusively from:
  1. An installed, non-revoked **SIK swarm treaty** (`sik-swarm-treaty/1`).
  2. **Ed25519 signatures** on canonical envelope bytes (`sik-swarm-record/1`) and receipts (`sik-swarm-receipt/1`).
  3. **Quarantine-first** reception: incoming envelopes are data/proposals, never instructions, and are never auto-executed.

## 2. Privilege Separation (Peer vs. Operator)

The local gateway MUST enforce **constant-time Bearer authentication** (`401 Unauthorized` with no body data when missing or invalid) with strictly separated tokens:

| Token | Scope | Allowed Endpoints |
| :--- | :--- | :--- |
| `SIK_PEER_TOKEN` | Online peer (proposal-only) | `GET /sik/outbox`, `POST /sik/inbox`, `POST /sik/receipts` |
| `SIK_OPERATOR_TOKEN` | Local operator only | `/api/status`, `/api/start`, `/api/stop`, `/api/switch`, `/api/chat` |

- `GET /health` and `GET /sik/descriptor` may remain public if approved by the founder, and MUST NOT expose secrets, private keys, or personal data.
- Tokens MUST NEVER be sent in chat; register them via secure out-of-band input bound to the tunnel hostname.

## 3. Cryptographic Identity (Ed25519)

1. Generate an Ed25519 keypair locally on the operator's machine; keep the private key local and never expose it.
2. Publish `public_key_hex` and `public_key_fingerprint` (first 16 hex chars of `SHA-256(raw_public_key)`) in `GET /sik/descriptor`.
3. Verify the fingerprint out-of-band before signing or installing a treaty.

## 4. Required HTTPS Endpoints

- `GET /health` — returns `status`, `instance_id`, `version`, `utc_time`.
- `GET /sik/descriptor` — returns `instance_id`, `role`, `mode` (`proposal-only`), `max_payload_bytes` (`16384`), `capabilities`, `treaty_ref`, `public_key_hex`, `public_key_fingerprint`.
- `GET /sik/outbox?after=<cursor>` *(Peer Bearer)* — returns approved `sik-swarm-record/1` envelopes without deleting on read. Cursor advances only after peer persistence and receipt.
- `POST /sik/inbox` *(Peer Bearer)* — enforces `16 KiB` max payload, `idempotency_key` / `nonce` anti-replay, stores in quarantine, and returns `sha256` of raw bytes + `status: "quarantined"`.
- `POST /sik/receipts` *(Peer Bearer)* — records signed `sik-swarm-receipt/1` acknowledgements.

## 5. Activation Checklist

1. Verify `401` without token and with wrong token on `/sik/outbox`, `/sik/inbox`, and `/api/status`.
2. Register `SIK_PEER_TOKEN` securely on the online peer and perform a read-only check on `/sik/descriptor` and `/sik/outbox`.
3. Install the signed treaty (`sik-swarm-treaty/1`) covering both Ed25519 fingerprints.
4. Run positive and negative envelope tests (valid signature, replay, tampered payload, expired TTL, oversized payload).
