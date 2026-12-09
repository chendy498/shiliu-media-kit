# Production security controls

This change adds a security-hardening baseline; it does not by itself certify the deployment as production-ready.

## Implemented in this branch

- Outbound fetch boundary: the worker is attached only to an internal Docker network. Its only external route is the Squid egress service. Squid permits the platform allowlist and denies loopback, link-local, private, carrier-grade NAT, reserved and non-HTTP(S) ports. yt-dlp is explicitly configured to use this proxy, including redirect requests.
- SSRF preflight: submitted URLs must use HTTP(S), contain no userinfo, use standard ports, match an allowlisted platform suffix, and resolve only to globally routable addresses. The proxy applies a second destination-IP policy when the worker follows redirects.
- Session revocation: JWTs carry a per-user token version. Logout and revoke-all increment the version, invalidating all existing tokens for that account.
- Email verification: registration sends a short-lived signed verification link. Production login and parsing are gated on verification. SMTP settings are required in production.
- MFA: TOTP enrollment, confirmation, disablement and login verification are provided. The TOTP secret is encrypted at rest using a key derived from JWT_SECRET; rotating that secret requires users to re-enroll MFA.
- Audit events: authentication, parse, download and administrator user changes are recorded in audit_logs; administrators can read the recent audit stream.
- Storage quotas: downloads are checked against a per-user byte quota before and after transfer. Media files are stored in per-user directories.
- Automatic cleanup: Celery Beat schedules hourly deletion of expired task records and their task directories.
- CI baseline: backend security unit tests run on pushes and pull requests.

## Required production configuration

Set APP_ENV=production, a random JWT_SECRET of at least 40 characters, COOKIE_SECURE=true, a real PUBLIC_BASE_URL served over HTTPS, SMTP settings, and a strict CORS_ORIGINS list. Configure a strong PostgreSQL password. Do not expose the database, Redis or Squid ports publicly.

The Compose network keeps the worker on an internal-only network; only the egress proxy has an outbound network. Keep EGRESS_PROXY=http://egress:3128 in the worker environment.

## Remaining deployment verification

Before production traffic, run the GitHub Actions checks and a staging deployment. Validate the actual Squid image/config on the target host, test redirects to private and link-local destinations, verify DNS-rebinding behavior, test SMTP delivery and authenticator enrollment, and exercise quota/cleanup behavior with concurrent downloads. Add a browser-to-API end-to-end suite and operational alerting/backup/restore tests. These require a running staging environment and cannot be truthfully marked passed by a source-only commit.
