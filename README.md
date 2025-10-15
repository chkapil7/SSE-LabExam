# Secure File Encryption Tool (Python CLI)

A simple, robust CLI for encrypting and decrypting files using symmetric keys (Fernet).  
Covers the full Secure DevOps lab lifecycle: SRS → Agile → Design → Threat Model → Tests → Docker → K8s → Refactoring.

## Quick Start

```bash
python -m venv .venv && source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Generate a key
python app/secure_encryptor.py keygen --key key.key

# Encrypt / Decrypt
python app/secure_encryptor.py encrypt path/to/file
python app/secure_encryptor.py decrypt path/to/file.enc
```

### Docker

```bash
docker build -t secure-file-encryptor:latest .
docker run --rm -it -v $PWD:/data -w /data secure-file-encryptor:latest keygen --key key.key
docker run --rm -it -v $PWD:/data -w /data -e KEY_PATH=/data/key.key secure-file-encryptor:latest encrypt app/secure_encryptor.py -o code.enc
```

### Kubernetes

1. Generate a key locally, then store in a secret:
```bash
python app/secure_encryptor.py keygen --key key.key
kubectl create secret generic sfe-key --from-file=key.key=key.key
kubectl apply -f k8s/deployment.yaml
kubectl exec -it deploy/secure-encryptor -- /bin/sh
```

## Tests
```bash
pip install -r requirements.txt
pip install pytest
pytest
```
