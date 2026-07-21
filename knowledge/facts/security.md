# Security Basics

## Identity and access

- Authentication proves identity.
- Authorization decides allowed actions.
- Sessions and tokens should expire.
- Least privilege limits damage.
- Multi-factor authentication strengthens account protection.

## Data protection

- Hashing is one-way and suitable for password verification.
- Encryption is reversible with a key.
- Passwords require slow salted password-hashing algorithms.
- HTTPS protects data in transit.
- Sensitive data should be minimized and protected at rest.

## Common web risks

- SQL injection occurs when input changes query structure.
- Parameterized queries prevent SQL injection.
- XSS occurs when untrusted content is executed in a page.
- CSRF abuses authenticated browser requests.
- Path traversal accesses files outside an allowed directory.
- Unsafe file uploads can introduce malware or executable content.

## API security

- Validate input and enforce size limits.
- Apply rate limiting to expensive or sensitive endpoints.
- Avoid detailed internal errors in public responses.
- Store API keys in environment variables or secret stores.
- Rotate compromised credentials.
- Log security events without logging secrets.

## Interview signals

- A junior candidate should distinguish hashing, encryption, authentication, and authorization.
- A mid-level candidate should explain injection, XSS, CSRF, and secure storage.
- A senior candidate should discuss threat modeling, defense in depth, and incident response.
