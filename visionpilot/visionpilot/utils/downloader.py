"""Downloads model files once and reuses them afterwards."""
import os
import urllib.request


def ensure_file(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 10_000:
        return path
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    print(f"Downloading {os.path.basename(path)} (one-time)...")
    tmp = path + ".part"
    urllib.request.urlretrieve(url, tmp)
    os.replace(tmp, path)
    return path
