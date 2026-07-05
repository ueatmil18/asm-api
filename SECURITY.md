# Security Policy

## Supported release line

- `0.1.x`

## Reporting

Do not report security issues publicly first. Include:

- affected endpoint or route
- request payload used
- observed impact
- whether the issue could bypass read-only behavior or write outside `exports/`

## Security priorities

- maintain read-only image handling
- preserve export path restrictions
- avoid leaking filesystem details beyond intended diagnostics
- keep CORS configuration explicit and minimal

## Response goals

- acknowledge receipt within 5 business days
- reproduce and classify the impact
- ship a fix and notes before public disclosure
