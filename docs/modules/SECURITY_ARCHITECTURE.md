# RoadEye — Security Architecture

## Controls Implemented
1. **Authentication:** SimpleJWT bearer tokens with refresh rotation and token blacklisting on logout.
2. **RBAC Authorization:** Server-side role permissions across 8 municipal roles (`super_admin`, `commissioner`, `engineer`, `inspector`, `supervisor`, `contractor`, `analytics`, `citizen`). Audit and error logs are strictly admin-only.
3. **Upload Hardening:** Extension allow-list, byte-size caps, and magic-byte header verification (`utilities/security.py`) blocking PE/ELF/HTML/script files disguised as images.
4. **Public Portal Isolation:** Public complaint tracking responses expose only non-PII status fields (never email, phone, or internal admin notes).
5. **Audit Trail & Error Capture:** `RequestAuditMiddleware` records mutating API calls and exceptions automatically.
6. **CI Hygiene:** `.github/workflows/security.yml` fails if `.env`, `.pem`, or `.key` files are tracked in Git.
