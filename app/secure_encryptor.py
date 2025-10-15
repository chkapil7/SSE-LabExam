#!/usr/bin/env python3
"""
Secure File Encryption Tool - Python CLI
Features:
- Key generation, rotation, and validation
- File encrypt/decrypt with robust error handling
- Optional key path via --key or env KEY_PATH
- Safe overwrite protection and integrity checks (Fernet includes HMAC)
"""
import argparse, os, sys
from pathlib import Path
from typing import Optional
from cryptography.fernet import Fernet, InvalidToken

DEFAULT_KEY_PATH = os.getenv("KEY_PATH", "key.key")

def _e(msg: str, code: int = 1):
    print(f"[ERROR] {msg}", file=sys.stderr)
    sys.exit(code)

def _i(msg: str):
    print(f"[INFO] {msg}")

def ensure_key_exists(key_path: str = DEFAULT_KEY_PATH) -> bytes:
    try:
        with open(key_path, "rb") as fh:
            key = fh.read().strip()
            Fernet(key)  # validate
            return key
    except FileNotFoundError:
        _e(f"Key not found at '{key_path}'. Generate one with: python secure_encryptor.py keygen --key {key_path}")
    except Exception as ex:
        _e(f"Invalid key file '{key_path}': {ex}")

def save_key(key: bytes, key_path: str):
    if os.path.exists(key_path):
        _i(f"Key path '{key_path}' already exists. Overwriting (backup created as {key_path}.bak).")
        try:
            os.replace(key_path, key_path + ".bak")
        except Exception:
            pass
    with open(key_path, "wb") as fh:
        fh.write(key)
    os.chmod(key_path, 0o600)
    _i(f"Key saved to '{key_path}' (0600 perms). Keep it secret!")

def cmd_keygen(args):
    key = Fernet.generate_key()
    save_key(key, args.key)

def cmd_rotate(args):
    old_key = ensure_key_exists(args.key)
    new_key = Fernet.generate_key()
    save_key(new_key, args.key)
    _i("Key rotated. NOTE: old .enc files need old key to decrypt. Keep backups safe.")

def encrypt_file(inp: str, out: Optional[str], key_path: str, force: bool):
    key = ensure_key_exists(key_path)
    f = Fernet(key)
    if not os.path.isfile(inp):
        _e(f"Input file '{inp}' not found.")
    if out is None:
        out = inp + ".enc"
    if os.path.exists(out) and not force:
        _e(f"Output '{out}' exists. Use --force to overwrite.")
    try:
        with open(inp, "rb") as fh:
            data = fh.read()
        token = f.encrypt(data)
        with open(out, "wb") as oh:
            oh.write(token)
        _i(f"Encrypted '{inp}' -> '{out}'")
    except Exception as ex:
        _e(f"Encryption failed: {ex}")

def decrypt_file(inp: str, out: Optional[str], key_path: str, force: bool):
    key = ensure_key_exists(key_path)
    f = Fernet(key)
    if not os.path.isfile(inp):
        _e(f"Input file '{inp}' not found.")
    if out is None:
        out = inp.replace(".enc", "") if inp.endswith(".enc") else inp + ".dec"
    if os.path.exists(out) and not force:
        _e(f"Output '{out}' exists. Use --force to overwrite.")
    try:
        with open(inp, "rb") as fh:
            token = fh.read()
        data = f.decrypt(token)
        with open(out, "wb") as oh:
            oh.write(data)
        _i(f"Decrypted '{inp}' -> '{out}'")
    except InvalidToken:
        _e("Decryption failed: invalid key or corrupted input.")
    except Exception as ex:
        _e(f"Decryption failed: {ex}")

def cmd_encrypt(args):
    encrypt_file(args.input, args.output, args.key, args.force)

def cmd_decrypt(args):
    decrypt_file(args.input, args.output, args.key, args.force)

def cmd_verify(args):
    # Try decrypting in-memory only to verify the token & key
    key = ensure_key_exists(args.key)
    f = Fernet(key)
    try:
        with open(args.input, "rb") as fh:
            token = fh.read()
        f.decrypt(token)
        _i("Token verified: decryption possible with provided key.")
    except InvalidToken:
        _e("Verification failed: invalid key or corrupted token.")
    except Exception as ex:
        _e(f"Verification error: {ex}")

def build_parser():
    p = argparse.ArgumentParser(prog="secure-encryptor", description="Secure File Encryption Tool (Python CLI)")
    p.add_argument("--key", default=DEFAULT_KEY_PATH, help="Path to key file (default: env KEY_PATH or ./key.key)")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("keygen", help="Generate a new symmetric key")
    sp.set_defaults(func=cmd_keygen)

    sp = sub.add_parser("rotate", help="Rotate (replace) the key (back up the old one!)")
    sp.set_defaults(func=cmd_rotate)

    sp = sub.add_parser("encrypt", help="Encrypt a file")
    sp.add_argument("input", help="Path to input file")
    sp.add_argument("-o", "--output", help="Output .enc file path")
    sp.add_argument("-f", "--force", action="store_true", help="Overwrite outputs if they exist")
    sp.set_defaults(func=cmd_encrypt)

    sp = sub.add_parser("decrypt", help="Decrypt a .enc file")
    sp.add_argument("input", help="Path to encrypted file")
    sp.add_argument("-o", "--output", help="Output file path for decrypted content")
    sp.add_argument("-f", "--force", action="store_true", help="Overwrite outputs if they exist")
    sp.set_defaults(func=cmd_decrypt)

    sp = sub.add_parser("verify", help="Check if an encrypted file can be decrypted with the key")
    sp.add_argument("input", help="Path to encrypted file")
    sp.set_defaults(func=cmd_verify)

    return p

def main(argv=None):
    argv = argv or sys.argv[1:]
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)

if __name__ == "__main__":
    main()
