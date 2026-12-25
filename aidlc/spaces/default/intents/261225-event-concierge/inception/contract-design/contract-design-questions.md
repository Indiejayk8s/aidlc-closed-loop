# Contract Design Questions

Already settled by the shared context and not asked: JSON REST under `/api/v1` with OpenAPI, errors as `{ "error": { "code", "message" } }`, only the web app and the security tests call the API, additive changes only within v1.

## Q1. [Safety] How long can a confirmation card still be used?
A. 5 minutes, then the member asks again (recommended)
B. Until the member sends another message, with no time limit
C. 1 hour
X. Other (please specify)

[Answer]: A

## Q2. [Safety] Who keeps the chat history within one visit?
A. The server, keyed by a conversation ID, so the browser cannot rewrite what was said (recommended)
B. The browser sends the earlier messages with each new one
C. No history: each message is answered on its own
X. Other (please specify)

[Answer]: A

## Q3. [Reliability] What should the screens do when a request fails or times out?
A. No automatic retry: show a message with a Retry button; repeating a booking changes nothing (recommended)
B. Retry reading requests once automatically, never booking or chat requests
X. Other (please specify)

[Answer]: A

## Consolidated Summary Confirmation

- A confirmation card stays usable for 5 minutes, and only the latest one works.
- The server keeps the chat history for a visit.
- A failed request shows a Retry button; nothing retries automatically.
- Settled by context: JSON REST under /api/v1, one error shape, additive changes only.

Does this all look correct before I generate the artifact?

- Looks correct
- Request changes

[Answer]: Looks correct
