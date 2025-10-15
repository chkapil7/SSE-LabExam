# Software Requirements Specification (SRS)

## 1. Purpose
Build a CLI tool to securely encrypt/decrypt files. Emphasis on **key management** and **error handling**.

## 2. Scope
- Generate key, rotate key, encrypt, decrypt, verify token.
- Single-user local use, can be containerized and run in K8s job/Pod.

## 3. Definitions
- **Fernet**: Symmetric encryption providing confidentiality and integrity (AES + HMAC).

## 4. Functional Requirements
- FR1: Key Generation.
- FR2: File Encryption.
- FR3: File Decryption.
- FR4: Verification.
- FR5: Error handling (missing key/file, wrong key, corrupt token).

## 5. Non-Functional Requirements
- NFR1: CLI UX with clear messages.
- NFR2: Security: key file permissions 0600; no key printed to console.
- NFR3: Reliability: deterministic behavior; tests provided.
- NFR4: Portability: Docker image; K8s manifest.

## 6. Assumptions & Constraints
- Symmetric scheme; streaming for very large files is out of scope for the lab.
- Users responsible for safeguarding keys and backups.

## 7. Interfaces
- CLI via argparse; environment variable `KEY_PATH` supported.

## 8. Acceptance Criteria
- All core commands work; tests pass; container builds.
