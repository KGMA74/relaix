<div align="center">

# relaix

**Your Android phones, as an SMS and USSD gateway you run yourself.**

Send SMS, run USSD codes (balances, bundles, mobile money), read the SMS your phones receive and let
automations on the phones act on them, from a REST API, a dashboard or an AI assistant.

[![Server CI](https://github.com/KGMA74/relaix-server/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/KGMA74/relaix-server/actions/workflows/ci.yml)
[![Android CI](https://github.com/KGMA74/relaix-agent/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/KGMA74/relaix-agent/actions/workflows/ci.yml)
[![Android app](https://img.shields.io/github/v/release/KGMA74/relaix-agent?label=android%20app&color=1d6b45)](https://github.com/KGMA74/relaix-agent/releases/latest)
[![License: Apache 2.0](https://img.shields.io/badge/license-Apache%202.0-2c5a8a)](LICENSE)
<br/>
[![Go](https://img.shields.io/badge/Go-1.26-00ADD8?logo=go&logoColor=white)](https://github.com/KGMA74/relaix-server/blob/main/go.mod)
[![Kotlin](https://img.shields.io/badge/Kotlin-Jetpack%20Compose-7F52FF?logo=kotlin&logoColor=white)](https://github.com/KGMA74/relaix-agent)
[![Android 8.0+](https://img.shields.io/badge/Android-8.0%2B%20(API%2026)-3DDC84?logo=android&logoColor=white)](https://github.com/KGMA74/relaix-agent)
[![gRPC](https://img.shields.io/badge/contract-gRPC%20%2B%20protobuf-244c5a)](proto/smsgateway/v1)
[![MCP](https://img.shields.io/badge/AI%20assistants-MCP-1b1a17)](#features)
[![Docker image](https://img.shields.io/badge/image-ghcr.io%2Fkgma74%2Frelaix--server-2496ED?logo=docker&logoColor=white)](https://github.com/KGMA74/relaix-server/pkgs/container/relaix-server)

[Quick start](#quick-start) · [USSD](#ussd-not-only-sms) · [Features](#features) · [Architecture](#architecture) · [Protocol](docs/protocol.md) · [Hosted version](https://relaix.kgmadev.com)

</div>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/img/architecture-dark.svg">
  <img alt="Relaix architecture: your application, the dashboard and AI assistants call gatewayd over REST and MCP; the scheduler picks a ready phone; the hub pushes the job down the gRPC stream the phone opened; the phone sends the SMS through its SIM; results and received SMS come back up the stream; signed webhooks go back to your application." src="docs/img/architecture-light.svg" width="100%">
</picture>

## Quick start

```sh
git clone --recurse-submodules https://github.com/KGMA74/relaix.git
cd relaix
docker compose up --build        # Postgres + gatewayd, dashboard included
```

1. Open the dashboard at <http://localhost:8080/ui> and sign in with `RELAIX_API_KEY` (`dev-api-key` unless your
   `.env` sets one; see `.env.example`).
2. Install the [Android app](https://github.com/KGMA74/relaix-agent/releases/latest) on a phone with a SIM, then
   **Appareils → Ajouter un téléphone** and scan the QR code.
3. Send your first SMS:

```sh
curl -X POST http://localhost:8080/api/v1/send \
  -H "Authorization: Bearer dev-api-key" -H "Content-Type: application/json" \
  -d '{"recipient": "+22670000000", "body": "Hello from Relaix"}'
```

## USSD, not only SMS

The phones also dial USSD codes, so whatever a SIM can do from its keypad (check a balance, buy a bundle, use a
mobile money menu) becomes an API call:

```sh
curl -X POST http://localhost:8080/api/v1/ussd \
  -H "Authorization: Bearer dev-api-key" -H "Content-Type: application/json" \
  -d '{"deviceId": "<phone id>", "code": "*144#", "replies": ["1"]}'
```

- **The network's answer comes back** on the job, on its signed webhook and on the live stream.
- **Menus are answered for you**: `replies` are typed in order into the screens the code opens, once the accessibility
  service is switched on in the app.
- **PINs stay on the phone**: write `{pin}` and the phone fills it in from its own vault, only for the codes approved
  there. A code marked `sensitive` is hidden from the history, and wiped once the job is over.
- **From anywhere**: the API, the dashboard, an automation on the phone or an AI assistant.

Codes and menus differ from one operator to the next: try yours on the phone first. Details in
[protocol.md §10](docs/protocol.md#10-ussd-and-received-sms).

## Hosted version

Rather not run it yourself? A hosted version runs at <https://relaix.kgmadev.com>, signed in with
[Thil](https://account.kgmadev.com).

## Status

**Working end to end, single instance — not yet hardened for production.**

An Android phone running the agent enrolls by scanning a QR code
from the dashboard, holds its gRPC stream open, and carries out the jobs it is handed — from a
named SIM on a dual-SIM handset — reporting results back.

<a id="features"></a>

### Features

- **REST API, under `/api/v1`** — `POST /api/v1/send` (one or many recipients, queued or
  immediate, scheduled, expiring, pinned to a device or SIM), `POST /api/v1/ussd`, job history
  with filters and keyset paging, per-job timeline, cancellation, received SMS, devices and
  their rules, fleet stats, live events (`GET /api/v1/events`, server-sent). The unprefixed
  paths still answer, for integrations written before.
- **Webhooks** — one envelope for all, `{"event": "sms.delivered", "data": {…}}`, signed
  (HMAC-SHA256 of timestamp and body) and retried until acknowledged.
- **Dashboard** — overview, send and USSD (each showing the matching curl command), history,
  received SMS, devices, automations, integration guide with samples in curl, JavaScript,
  Python, Go, Rust and Java; light and dark themes, live updates.
- **Fleet** — one entry per physical phone (an HMAC of its hardware id), enable / disable /
  retire, and a phone can leave the fleet itself when its enrollment is forgotten.
- **Rules per device and per SIM** — availability hours, accepted countries, a number
  pattern, and send caps per hour and per day, edited from the dashboard, the phone or an
  assistant, and enforced by the scheduler. See [protocol.md §9](docs/protocol.md#9-device-rules).
- **USSD** — codes run on a named phone and SIM, menus included. See [USSD, not only SMS](#ussd-not-only-sms).
- **Received SMS** — a phone forwards the SMS its rules name (e.g. `OrangeMoney`), kept until
  the server has them; listed by `GET /api/v1/inbox` and posted to a signed webhook.
  See [protocol.md §10](docs/protocol.md#10-ussd-and-received-sms).
- **Automations on the phone** — on a received SMS that matches (senders, a pattern with named
  fields, conditions), the phone itself forwards it with the extracted fields, replies by SMS,
  posts a signed webhook or runs a USSD code — offline included — and reports what it did.
  Each has a description, and can be viewed as a flow. SIM PINs stay on the phone: `{pin}` is
  filled in there, only for codes approved there, within caps.
  See [protocol.md §11](docs/protocol.md#11-automations-and-the-pin-vault).
- **Automation library** — ready-made templates installed like plugins: pick one, fill in a
  value or two (`GET /api/v1/automations/library`). The gateway ships some; the hosted
  platform's administrator publishes more, from the dashboard or an assistant.
- **AI assistants** — `/mcp` is a Model Context Protocol server: an assistant lists the phones,
  sends SMS, runs USSD codes, reads received SMS, sets each phone's rules, installs automations
  from the library or writes and tests its own. Every tool is a request to the API with the
  caller's key, so the key's account, permissions, rules and caps apply. Claude Code sends the
  key as a header; claude.ai connects by OAuth (the key pasted once, tokens sealed around it,
  nothing stored). For coding assistants, the dashboard also hands out a `SKILL.md` that
  teaches them the API.
- **Hosted platform** ([relaix-cloud](https://relaix.kgmadev.com), private) — accounts and
  users, monthly invoices, and API keys limited to chosen permissions (`sms:send`,
  `ussd:run`, `messages:read`, `inbox:read`, `devices:read`, `devices:write`) like
  fine-grained tokens.

Not there yet: more than one `gatewayd` instance (the hub is in-process; see
[architecture.md §9](docs/architecture.md#9-multi-instance-v2)), and the operational
hardening a public deployment needs — TLS is supported but not set up for you, and a
self-hosted gateway has a single shared key.

## Architecture

Relaix borrows the shape of the Kubernetes control plane. A Go server, `gatewayd`, holds the registry of known
devices, receives heartbeats and schedules work; each Android phone runs an agent that dials out and holds an open
gRPC bidirectional stream. Phones sit behind carrier NAT and are never reachable from the internet, so the device
always opens the connection and the server pushes jobs down the stream it already has. The drawing at the top of
this page follows one message from your application to a phone and back.

| Piece | Role |
| --- | --- |
| **REST API** (`/api/v1`) | Send, USSD, history with keyset paging, received SMS, devices and their rules, live events (SSE). |
| **MCP server** (`/mcp`) | The same API as tools for AI assistants, with the caller's key, permissions and caps. |
| **Scheduler** | A 1 s tick: picks a ready phone and SIM for each job, within each phone's hours, countries and send caps. |
| **Hub** | One actor goroutine owns the registry of connected phones: liveness, health, and a breaker that sets aside a phone whose SMS fail one after another, then tries it again with one job at a time. |
| **gRPC server** | One bidirectional stream per phone: jobs down; acks, results, heartbeats and received SMS up. |
| **Callback watcher** | Posts signed webhooks (HMAC-SHA256) and retries them until acknowledged. |
| **PostgreSQL** | Jobs and their timeline, devices and rules, received SMS, accounts and keys. |
| **Android agent** | Sends SMS and dials USSD codes from a named SIM, runs automations on received SMS, keeps PINs in its own vault. |

Full write-up, including the gRPC-vs-WebSocket decision and the known limitations:
**[docs/architecture.md](docs/architecture.md)**.

## Repository structure

| Path | Contents |
| --- | --- |
| `server/` | Go control plane — submodule → [relaix-server](https://github.com/KGMA74/relaix-server). |
| `android/` | Android agent — submodule → [relaix-agent](https://github.com/KGMA74/relaix-agent). |
| `proto/` | Protobuf contract shared by server and agent (`proto/smsgateway/v1/`). |
| `buf.yaml`, `buf.gen.yaml` | Lint and codegen for the contract. |
| `docs/` | Architecture and wire protocol. |
| `docker-compose.yml` | Local development stack: Postgres and `gatewayd`, dashboard included. |

Clone with the submodule:

```sh
git clone --recurse-submodules https://github.com/KGMA74/relaix.git
```

This repository holds **no Go module**. `proto/` is the single source of truth for the
contract, and `buf.gen.yaml` writes the generated Go into `server/`, where it is committed
in `relaix-server`. Each consumer repository owns the code generated from the contract:

```sh
buf lint && buf generate   # from this directory
```

## Docs

- [Architecture](docs/architecture.md) — components, design decisions, and their rationale.
- [Protocol](docs/protocol.md) — the gRPC service and every message on the wire.

## Author

Relaix is built by **[KGMA74](https://github.com/KGMA74)** — more work, write-ups and
contact details at **[kgmadev.com](https://kgmadev.com)**.

## License

[Apache License 2.0](LICENSE).
