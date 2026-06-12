import base64
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DEFAULT_KOS_IMAGE = "https://images.unsplash.com/photo-1522708323590-d24dbb6b0267?w=400&q=80"

_b64_cache: dict[str, str] = {}


def _file_b64(filename: str) -> str:
    if filename in _b64_cache:
        return _b64_cache[filename]
    path = os.path.join(ROOT, "assets", filename)
    if os.path.exists(path):
        with open(path, "rb") as f:
            data = base64.b64encode(f.read()).decode()
        if filename.endswith(".svg"):
            _b64_cache[filename] = f"data:image/svg+xml;base64,{data}"
        else:
            ext = "png" if filename.endswith(".png") else "jpeg"
            _b64_cache[filename] = f"data:image/{ext};base64,{data}"
        return _b64_cache[filename]
    return ""


def logo_src() -> str:
    return _file_b64("logo.png") or _file_b64("logo.svg")


def kos_notfound_src() -> str:
    return _file_b64("kos-notfound.svg")


def get_kos_image(kos: dict) -> str:
    url = kos.get("gambar_url", "") or DEFAULT_KOS_IMAGE
    fallback = kos_notfound_src()
    return url, fallback
