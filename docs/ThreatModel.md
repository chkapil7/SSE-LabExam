# Threat Model (STRIDE)

| Category | Threat | Mitigation |
|---|---|---|
| Spoofing | Fake key file injected | Restrict perms (0600), use Secrets in Kubernetes |
| Tampering | Encrypted token modified | Fernet HMAC detects tampering |
| Repudiation | Lack of audit | Console logs with clear actions |
| Information Disclosure | Key leakage | Never print key; mount as secret; .gitignore |
| Denial of Service | Overwrite outputs | `--force` flag required to overwrite |
| Elevation of Privilege | Running as root in container | Use non-root user in Docker (future hardening) |

## Additional Risks
- Losing key makes decryption impossible.
- Very large files → memory usage. (Future: stream-chunking envelope encryption)
