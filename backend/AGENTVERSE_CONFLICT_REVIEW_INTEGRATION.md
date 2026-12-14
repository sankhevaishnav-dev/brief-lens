# Agentverse Conflict Reviewer integration (isolated candidate)

## Current design

The optional API route is `POST /api/conflict-review`. It accepts an original brief, a client reply, and an optional focused reviewer question. It does not change `POST /api/briefs/analyze` or the existing Gemini/Groq analysis path.

FastAPI calls a separately hosted bridge at `AGENTVERSE_BRIDGE_URL` using a bearer token stored in `AGENTVERSE_BRIDGE_TOKEN`. The bridge is responsible for running a persistent uAgents mailbox client, sending an Agent Chat Protocol message to the Agentverse reviewer, correlating the reply to the request, and returning JSON containing a non-empty `report` string.

## Required bridge contract

- `POST /v1/conflict-review`
- Authorization: `Bearer <AGENTVERSE_BRIDGE_TOKEN>`
- JSON request: `original_brief`, `client_reply`, optional `reviewer_question`
- JSON response: `{"report":"<reviewer report>" }`
- Enforce a bounded request timeout and reject oversized input.
- Use one request-specific correlation ID; never use shared pending-brief state across web users.
- Do not log brief/reply content, bearer tokens, or uAgents seed material.
- Return a sanitized non-2xx response on agent timeout, malformed reply, or transport failure.

## Runtime configuration

Set these only in the backend runtime's secret/environment configuration:

- `AGENTVERSE_BRIDGE_URL`: private/internal HTTPS URL of the bridge.
- `AGENTVERSE_BRIDGE_TOKEN`: high-entropy shared secret.

The bridge's uAgents identity seed must be configured only in its own secret store. Never commit it or send it in chat.

## Acceptance gates still outstanding

1. Implement and deploy the persistent uAgents bridge with Agent Chat Protocol 0.3 compatibility.
2. Verify the target agent address and protocol support from Agentverse.
3. Run a real end-to-end request and verify the response correlation.
4. Test concurrent requests from separate users, timeout, unavailable agent, malformed response, and input limits.
5. Confirm report quotes are verbatim and classifications remain subject to human review.
6. Run backend tests and full candidate regression suite before opening or merging any PR.

The endpoint intentionally returns HTTP 503 until bridge configuration exists. It must not silently fall back to a different AI provider.
