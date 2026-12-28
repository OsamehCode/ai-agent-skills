---
name: security-review
description: Audit code or a design for security vulnerabilities — injection, broken authz/authn, secret handling, SSRF, unsafe deserialization, and data exposure — with exploit scenarios and concrete fixes. Use when shipping user-facing features, handling untrusted input, or touching auth, payments, or personal data.
---

# Security Review

Think like the attacker who will read this code with hostile inputs. Every
finding needs a plausible exploit path, not just a scary category name.

## When to use

- New endpoints, file uploads, webhooks, or anything parsing untrusted input.
- Changes to authentication, authorization, sessions, tokens, or payments.
- Handling personal, health, or financial data; adding a third-party
  integration or dependency.
- Not a substitute for: a professional penetration test or compliance
  audit where those are required — say so when they are.

## Workflow

1. **Map the trust boundaries.** List entry points (HTTP, CLI args, files,
   queues, env), where untrusted data crosses into your system, and what
   assets sit behind each boundary (DB, filesystem, internal network,
   other users' data).
2. **Injection sweep.** SQL/NoSQL (parameterized queries only), shell
   (argument arrays, never string interpolation), HTML/XSS (contextual
   escaping, no raw `innerHTML` with user data), path traversal
   (canonicalize + prefix-check), template injection, log injection.
3. **AuthN/AuthZ on every object.** Authentication proves who; authorization
   proves *this* user may touch *this* record. Check IDOR: swap the ID in
   the request — does the server verify ownership server-side, every time,
   including list/export/bulk endpoints?
4. **Secrets and crypto.** No secrets in code, logs, error messages, or
   client bundles. Passwords hashed with a slow KDF (argon2/bcrypt), never
   MD5/SHA-1/plain. Tokens random from a CSPRNG, compared in constant time,
   with expiry and revocation. TLS verified, never `verify=False`.
5. **SSRF and outbound calls.** User-controlled URLs fetched server-side
   need an allowlist, private-IP/metadata-endpoint blocking, and redirect
   limits. Same care for webhooks and image/avatar importers.
6. **Deserialization and uploads.** Never unpickle/eval untrusted data.
   Uploads: type sniffing beyond the extension, size limits, stored
   outside the web root, served with safe content types.
7. **Abuse controls.** Rate limiting on auth and expensive endpoints,
   lockout/backoff on credential stuffing, pagination caps, request size
   limits, timeouts on every outbound call.
8. **Dependencies and config.** Known-vulnerable versions, debug mode off
   in production, permissive CORS (`*` with credentials), verbose errors
   leaking stack traces or schema.
9. **Write findings as exploit scenarios.** Attacker, entry point, payload
   shape, impact, then the fix. Rank by exploitability × impact.

## Checklist

- [ ] Trust boundaries and entry points enumerated
- [ ] All queries parameterized; no shell/HTML/path string interpolation
- [ ] Per-object authorization verified server-side (IDOR tested)
- [ ] Secrets out of code/logs/client; strong password hashing; token expiry
- [ ] SSRF defenses on user-controlled outbound URLs
- [ ] No unsafe deserialization; uploads validated and safely stored
- [ ] Rate limits, size limits, and timeouts on abuse-prone paths
- [ ] Dependencies patched; debug off; CORS and error verbosity sane

## Anti-patterns

- **Security through obscurity** — hiding the admin URL is not access control.
- **Client-side-only checks** — anything enforced only in the browser is a
  suggestion to the attacker.
- **Rolling your own crypto/auth** — use the platform's vetted primitives
  and protocols (OIDC, WebAuthn, libsodium) instead of inventing them.
- **Blocklist sanitization** — stripping `<script>` invites `<scr<script>ipt>`.
  Validate against an allowlist; encode on output.
- **"Internal only, so it's fine"** — internal services get reached through
  SSRF, compromised hosts, and curious insiders.

## Verification

- For each serious finding, demonstrate it safely in a dev environment
  (crafted request, swapped ID, traversal path) or label it unproven.
- After fixes, re-run the same probes and confirm they now fail closed.
- Add regression tests for authz and injection cases so the hole cannot
  quietly reopen.
