# Security — deep reference

Load when: building web/API/cloud features, handling auth or user data, or reviewing changes at trust boundaries. The SKILL.md checklist is the minimum; this adds the bypass cases attackers actually use.

## Access control

- IDOR: every object access checks ownership server-side. Sequential IDs (1, 2, 3...) are enumerable — UUIDs help but are NOT authorization.
- Vertical escalation: admin routes gated by role check in middleware, never by hiding the UI link.
- Mass assignment: bind request fields to an explicit allowlist; reject unknown fields.
- Token revocation: logout and password change must invalidate sessions/tokens, server-side where possible.
- Deny by default; fail closed (error ≠ allow).

## Injection

- SQL: parameterized queries everywhere — including ORDER BY/LIMIT (whitelist column names; placeholders don't work there). ORM raw fragments count as string-building.
- Command injection: avoid the shell entirely; use argv arrays. If a shell is unavoidable, strict allowlist on the input.
- Never pass user input to `eval`, `exec`, `new Function`, template engines in "unsafe" mode, or `yaml.load` (use safe_load), `pickle` on untrusted data.

## XSS

- Escape by output context: HTML body, attribute, JS, URL — each has different rules. One escaping function does not fit all.
- DOM sinks: `innerHTML`, `document.write`, `eval`, `setTimeout(string)` — treat as code execution. Prefer `textContent`.
- Defense layers: CSP header, HttpOnly+Secure+SameSite cookies, framework auto-escaping (don't bypass it with `dangerouslySetInnerHTML`/`v-html` without sanitizing).

## CSRF

- SameSite=Lax/Strict cookies PLUS a CSRF token on state-changing routes.
- Method alone is not protection (GETs get side effects when people are lazy).

## SSRF

- Allowlist scheme (https only) and destination hosts.
- Block link-local/metadata ranges: 169.254.169.254 (AWS/GCP/Azure metadata), 127.0.0.0/8, ::1, 10/172.16/192.168 private ranges — resolve DNS FIRST, validate the IP, then connect (DNS rebinding defeats hostname checks).
- Don't follow redirects blindly; fragments and unicode tricks in URL parsers bypass naive prefix checks.

## Path traversal & file upload

- Never build paths from raw user input. Normalize (`realpath`) and verify the result stays inside the intended root.
- Uploads: validate extension AND MIME AND content sniff; cap size; store with random names outside the webroot; never trust the client-provided filename. Watch for polyglot files (valid image AND valid script).

## Auth, sessions, JWT

- Passwords: bcrypt or argon2 only. Constant-time comparison for tokens.
- JWT: pin the algorithm; explicitly reject `alg: none` and algorithm-confusion (asymmetric key accepted as HMAC secret).
- Short-lived access tokens + rotation; revocation story exists before launch.
- Rate-limit and lockout on login/reset/register endpoints.

## Secrets, headers, CORS

- No secrets in client bundles, repos, logs, or error messages. Scan before commit.
- Headers by default: CSP, HSTS, X-Content-Type-Options, Referrer-Policy.
- CORS: least privilege. Never `Access-Control-Allow-Origin: *` together with credentials.

## APIs

- Reject unknown fields; validate types/ranges/enums at the boundary with a schema.
- Rate limiting per IP AND per account on anything expensive or auth-related.
- GraphQL: depth and complexity limits; introspection off in production.
- Errors to clients: generic message, details to logs only (stack traces leak internals).
