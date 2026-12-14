# Agentverse Conflict Reviewer integration (isolated candidate)

## Current design

The optional API route is `POST /api/conflict-review`. It accepts an original brief, a client reply, and an optional focused reviewer question. It does not change `POST /api/briefs/analyze` or the existing Gemini/Groq analysis path.

FastAPI calls a separately hosted bridge at `AGENTVERSE_BRIDGE_URL` using a bearer token stored in `AGENTVERSE_BRIDGE_TOKEN`. The bridge is in `agentverse_bridge/`: an authenticated FastAPI service that runs a persistent uAgents mailbox client on the same asyncio event loop and forwards each request to the Agentverse reviewer over Agent Chat Protocol 0.3. Requests are processed sequentially through a bounded queue so a single bridge identity does not issue overlapping request/response queries.

The existing public Agentverse profile was verified read-only:
- Name: `BriefLens Conflict Reviewer`
- Address: `agent1q00tugeuv24l4xkgqvcyn49c8q4vgd2daeec5ktq6wxyg0th6uyjc8acmch`
- Public profile: `https://agentverse.ai/v1/agents/agent1q00tugeuv24l4xkgqvcyn49c8q4vgd2daeec5ktq6wxyg0th6uyjc8acmch/profile`

The public profile confirms the agent accepts the two-message flow or a single message containing `ORIGINAL BRIEF:` and `CLIENT REPLY:` markers. It does not prove that the mailbox is currently online or that an ACP round-trip succeeds.

## Bridge HTTP contract

- `GET /health` — liveness.
- `POST /v1/conflict-review`
- Authorization: `Bearer <AGENTVERSE_BRIDGE_TOKEN>`
- JSON request: `original_brief`, `client_reply`, optional `reviewer_question`
- JSON response: `{"report":"<reviewer report>" }`
- Request limits: 10,000 characters per brief/reply and 300 characters for reviewer question.
- Bounded queue and bounded request timeout.
- Blank required inputs rejected; blank optional question normalized to null.
- Sanitized errors; brief/reply text, bearer token, and seed phrase are not logged.

## Runtime configuration

Set these only in deployment secret/environment configuration:

Bridge service:
- `AGENTVERSE_REVIEWER_ADDRESS`: the public Agentverse address above.
- `AGENTVERSE_BRIDGE_TOKEN`: high-entropy shared secret.
- `UAGENTS_SEED`: a new identity seed generated specifically for the bridge; never reuse the hosted reviewer identity.

Optional bridge settings:
- `UAGENTS_PORT` (default 8001)
- `AGENTVERSE_REQUEST_TIMEOUT` (default 50 seconds)
- `AGENTVERSE_MAX_QUEUE_SIZE` (default 20)

BriefLens backend:
- `AGENTVERSE_BRIDGE_URL`: deployed bridge HTTPS origin.
- `AGENTVERSE_BRIDGE_TOKEN`: same shared secret.

Never commit these values or paste them into chat.

## Remaining acceptance gates

1. Connect to the Agentverse dashboard to inspect the hosted agent's protocol and mailbox status. The public profile was inspected without login; private dashboard state remains unverified.
2. Deploy the bridge as a separate service and configure the runtime secrets above.
3. Configure the BriefLens backend with the bridge URL and shared token.
4. Run a real end-to-end request and verify exact response correlation and verbatim quotes.
5. Test two simultaneous API callers, timeout, unavailable agent, malformed reply, queue saturation, and input limits.
6. Verify browser UI integration and confirm human review is always required.

The endpoint intentionally returns HTTP 503 until bridge configuration exists. It must not silently fall back to another AI provider.
