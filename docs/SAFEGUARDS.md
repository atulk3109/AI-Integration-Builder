# Security safeguards and AI model rationale

## Proposed customer journey

1. Provide the public API documentation or paste a focused excerpt.
2. Gemini extracts documented authentication, users, usage and pagination into JSON.
3. Validate the plan against the input and render code using a fixed client template.
4. Inspect generated source and synthetic mock results.
5. For production: require an isolated, credential-scoped real API test and human sign-off.
6. Deploy an approved, immutable version with monitoring and a rollback mechanism.

## Implemented in the local prototype

| Risk | Prototype safeguard |
|---|---|
| Hallucinated endpoints | Require a literal documented GET method/path and base URL. Unsupported capabilities are explicit. |
| Documentation prompt injection | Treat documentation as data; do not execute output. Model JSON is normalized into an allowlisted plan and represented as Python literals. |
| Server-side request forgery | Public HTTPS only, port 443, reject private/reserved IPs, pin DNS result to the connection, verify TLS hostname, no redirects. |
| Huge documentation | 1 MB read cap, 150,000-character context boundary, network timeouts. |
| Credential exposure | Gemini key loaded from local environment file, SaaS token from SAAS_API_TOKEN, no real SaaS token in prototype, mock token is synthetic. |
| Unexpected writes | Generated template uses GET only and disables redirects. |
| Resource abuse by client | 10-second request timeout, three attempts, max 20 pages, repeated pagination token detection, bounded retry delays. |
| Sensitive logs | Only status codes and generic transport errors; provider errors are not returned verbatim. |
| Unsafe execution | Do not run arbitrary generated code. Test the trusted shared client with mock transport. |
| Accidental production deployment | UI explicitly states deployment is unavailable; API returns production_approved=false. |

Evidence checks are conservative syntactic checks, not semantic proof. Passing
mock tests does not prove that real endpoints, query fields, permissions or data
schemas work. The proxy is local-only and does not implement public-service quotas,
authentication, complete request deadlines or production abuse protection. A generated
client should not be run against a real API until its host, scopes and endpoints
are reviewed. The client retries with capped delays, so it is a demonstration
rather than a complete provider-specific rate-limit implementation.

## Recommended production safeguards (not implemented)

- Require tenant authentication, authorization, per-user quotas and rate limits.
- Fetch documentation through a dedicated restricted egress service with full deadlines,
  allowlisting, size limits and no internal network access.
- Store tenant secrets in a vault. Use scoped read-only test tokens, rotate/revoke them,
  inject only for a specific validated integration and redact them from logs.
- Ask users to authorize the exact API host, paths, methods and requested scopes.
- Test in an isolated container or microVM: no root, read-only filesystem, bounded CPU,
  memory, process count, execution time and logs, restricted network egress only to the
  approved SaaS API, no host filesystem or Docker socket access.
- Validate against a real test tenant and verify auth, data schemas, pagination,
  rate-limit behavior, permissions and user/usage mapping. Reject unsupported capabilities.
- Require human approval of the specific tested integration version; invalidate review
  on code/config change. Deploy with monitoring, audit logs, alerts and emergency disable.
- Keep sensitive source material out of external models unless approved by the organization.

## AI model selection

The prototype uses Gemini 3.5 Flash Lite (gemini-3.5-flash-lite).
It was selected for this constrained documentation extraction task because the
model is accessible with the development API key and supports JSON generation.
The Google GenAI Python SDK allows a simple integration without hosting or training
a model. Gemini extracts a structured integration plan; the application validates
that plan and renders Python code from a fixed template.

The model can be switched through GEMINI_MODEL without changing the application.
A low temperature is used to reduce variation, but this does not guarantee accuracy.
The initial Gemini 2.5 Flash model was unavailable to the development account for
content generation, so the prototype was switched to Gemini 3.5 Flash Lite.
No comparative latency or cost benchmark was performed.

## Prototype validation

Live Gemini generation was successfully demonstrated using fictional Workdesk API
documentation and a Calendly API reference excerpt supplied as text. Workdesk's
user and usage endpoints were extracted. Calendly's documented current-user
endpoint was used; it does not represent a complete organization-wide user list.
The supplied Calendly excerpt does not document usage metrics.

The original Calendly URL redirected, and the updated page did not pass the
conservative endpoint evidence check. The pasted-reference fallback was used.
Validation uses simulated API responses rather than real SaaS credentials.
Six automated tests passed, including a mocked model integration workflow.
A real tenant test and production security review remain necessary.

Reference: https://ai.google.dev/gemini-api/docs/structured-output
