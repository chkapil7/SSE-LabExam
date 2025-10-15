import os, subprocess, sys
from pathlib import Path

PY = sys.executable
CLI = str(Path(__file__).resolve().parents[1] / "app" / "secure_encryptor.py")

def run(args, env=None, expect=0):
    """Helper to run the CLI and assert exit code."""
    env = env or os.environ.copy()
    p = subprocess.run([PY, CLI] + args, env=env, capture_output=True, text=True)
    assert p.returncode == expect, f"Expected {expect}, got {p.returncode}\nSTDERR={p.stderr}\nSTDOUT={p.stdout}"
    return p

def test_full_flow(tmp_path):
    """Full keygen → encrypt → verify → decrypt flow"""
    os.chdir(tmp_path)
    # keygen
    run(["--key", "t.key", "keygen"])
    assert Path("t.key").exists()
    # sample file
    Path("plain.txt").write_text("hello world")
    # encrypt
    run(["--key", "t.key", "encrypt", "plain.txt", "-o", "plain.bin"])
    assert Path("plain.bin").exists()
    # verify
    run(["--key", "t.key", "verify", "plain.bin"])
    # decrypt
    run(["--key", "t.key", "decrypt", "plain.bin", "-o", "out.txt"])
    assert Path("out.txt").read_text() == "hello world"

def test_security_wrong_key(tmp_path):
    """Encryption with one key; verification must fail with another key"""
    os.chdir(tmp_path)
    # generate two keys
    run(["--key", "right.key", "keygen"])
    run(["--key", "wrong.key", "keygen"])
    # create and encrypt
    Path("data.txt").write_text("secret")
    run(["--key", "right.key", "encrypt", "data.txt", "-o", "data.bin"])
    # verify with wrong key should fail
    p = subprocess.run([PY, CLI, "--key", "wrong.key", "verify", "data.bin"], capture_output=True)
    assert p.returncode != 0, "Expected verify to fail with wrong key"

def test_negative_missing_file(tmp_path):
    """Encrypt non-existent file should fail"""
    os.chdir(tmp_path)
    run(["--key", "k.key", "keygen"])
    p = subprocess.run([PY, CLI, "--key", "k.key", "encrypt", "missing.txt"], capture_output=True)
    assert p.returncode != 0, "Expected non-zero exit for missing file"
