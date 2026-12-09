import hashlib, os

def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def build_manifest(folder):
    out = {}
    for root, _, files in os.walk(folder):
        for n in files:
            p = os.path.join(root, n)
            out[os.path.relpath(p, folder)] = sha256_file(p)
    return out

def verify_manifest(folder, manifest):
    now = build_manifest(folder)
    return {"missing": sorted(set(manifest) - set(now)),
            "added": sorted(set(now) - set(manifest)),
            "modified": sorted(k for k in manifest if k in now and manifest[k] != now[k])}

def is_intact(result):
    return not any(result.values())
