# BriefLens Agentverse Bridge

A separately deployed service that exposes an authenticated HTTP endpoint to the BriefLens API and forwards requests to the hosted **BriefLens Conflict Reviewer v7** over the Agent Chat Protocol (ACP).

## Runtime configuration

Set these as deployment secrets (never commit them):

- `AGENTVERSE_REVIEWER_ADDRESS`: the public Agentverse address of BriefLens Conflict Reviewer v7.
- `UAGENTS_SEED`: a new seed phrase for this bridge agent. Generate and store it in the bridge host's secret manager; do not reuse the reviewer agent's identity.
- `AGENTVERSE_BRIDGE_TOKEN`: a long random bearer token shared with the BriefLens backend as `AGENTVERSE_BRIDGE_TOKEN`.

Optional settings:

- `UAGENTS_PORT` (default `8001`)
- `AGENTVERSE_REQUEST_TIMEOUT` (default `50` seconds)
- `AGENTVERSE_MAX_QUEUE_SIZE` (default `20`)

## HTTP contract

- `GET /health` — liveness check.
- `POST /v1/conflict-review` — requires `Authorization: Bearer <token>`.

Request JSON:

```json
{
  "original_brief": "Build a five-page bakery website.",
  "client_reply": "Please make it a three-page website.",
  "reviewer_question": null
}
```

Response JSON:

```json
{"report": "OVERALL RESULT: NEEDS_CLARIFICATION ..."}
```

The bridge sends both texts in one ACP ChatMessage using the explicit markers already supported by the reviewer agent. Requests are queued and processed by the running Agentverse proxy agent. The public `/submit` route forwards Agentverse traffic to the uAgent server on the internal port. The HTTP layer does not expose upstream exception details.

## Deploy

Build this directory as a standalone Docker service. Set the secrets above, deploy, then connect the bridge agent to Agentverse using the public HTTPS endpoint `https://<bridge-host>/submit` in the Agentverse Inspector's Proxy connection flow. The service uses Proxy mode; it does not require mailbox provisioning. Confirm the proxy registration succeeds before configuring the BriefLens backend with:

- `AGENTVERSE_BRIDGE_URL`: the bridge service's HTTPS origin.
- `AGENTVERSE_BRIDGE_TOKEN`: the same bearer token.

The BriefLens backend then calls `/v1/conflict-review`.

## Acceptance checks before enabling in production

1. Verify `GET /health` returns 200.
2. Verify a missing/incorrect bearer token returns 401.
3. Verify a valid request reaches the intended Agentverse address and returns a non-empty report.
4. Verify timeout, unavailable agent, queue saturation, and malformed responses fail closed.
5. Run backend and bridge tests, then test the complete browser-to-agent journey on a non-production environment.

The bridge does not change the hosted reviewer's prompt or code. Keep its seed phrase and bearer token in deployment secrets only.
