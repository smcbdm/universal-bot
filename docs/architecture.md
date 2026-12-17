# Architecture

## Runtime boundaries

- `channels/*`: platform-specific webhook verification, event parsing and outbound API clients.
- `conversations/*`: normalized contacts, conversations and messages.
- `ai/*`: provider abstraction, routing and response generation.
- `workflows/*`: deterministic rules and state machines.
- `memory/*`: consent-aware retrieval and retention.
- `tools/*`: allowlisted actions with explicit authorization.
- `security/*`: secrets, signature checks, rate limits and access control.
- `audit/*`: immutable records of consequential actions.

## Inbound message path

1. Receive HTTPS webhook.
2. Verify platform signature and subscription challenge.
3. Persist the raw event and acknowledge quickly.
4. Enqueue normalized event.
5. Deduplicate by platform event/message identifier.
6. Resolve contact and conversation within the same channel identity.
7. Apply safety, opt-out and workflow rules.
8. Route to a model only when needed.
9. Validate response and any proposed tool call.
10. Send through the originating channel adapter.
11. Persist delivery result and audit record.

## Hybrid AI routing

The AI orchestrator selects a provider using policy, task complexity, privacy class, latency and cost. The local provider is not assumed to be more private unless logs, telemetry and model hosting are also controlled. Secrets are never included in prompts.

## Identity and privacy

A Messenger PSID and an Instagram-scoped ID are separate identifiers. Do not merge contacts based on names, avatars or message similarity. Cross-channel linking requires explicit user verification and a recorded consent basis.

## Operational security

- HTTPS only for public webhooks.
- Verify Meta webhook signatures.
- Store access tokens encrypted at rest.
- Keep secrets outside Git.
- Apply least-privilege Meta permissions.
- Use idempotency and replay protection.
- Log administrative and external side effects.
- Provide retention and deletion controls.
