"""Akis tabanli SHA-256."""
import hashlib
import os
CHUNK = 1 << 20
def sha256_file(path):
    d = hashlib.sha256()
    with open(path, "rb") as h:
        for b in iter(lambda: h.read(CHUNK), b""):
            d.update(b)
    return d.hexdigest()
def sha256_bytes(blob):
    return hashlib.sha256(blob).hexdigest()
def file_facts(path):
    return {"bytes": os.path.getsize(path), "sha256": sha256_file(path)}
