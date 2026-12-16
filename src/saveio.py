"""Read and write Clicker Heroes export text."""

from __future__ import annotations

import base64
import json
import zlib

# These prefixes tell the game which compression was used. They are not a checksum of the contents.
MARKERS = {
    "7e8bb5a89f2842ac4af01b3b7e228592": "deflate",
    "7a990d405d2c6fb93aa8fbb0ec1a3b23": "zlib",
}


class SaveError(Exception):
    pass


def _b64decode(payload: str) -> bytes:
    payload = "".join(payload.split())
    payload += "=" * ((4 - len(payload) % 4) % 4)
    try:
        return base64.b64decode(payload, validate=False)
    except Exception as exc:
        raise SaveError("not a Clicker Heroes save") from exc


def decode_save(text: str) -> tuple[dict, str]:
    raw_text = "".join(text.split())
    if len(raw_text) < 40:
        raise SaveError("file is too short")
    marker, payload = raw_text[:32], raw_text[32:]
    kind = MARKERS.get(marker)
    if kind is None:
        raise SaveError("unrecognized save header")
    compressed = _b64decode(payload)
    try:
        if kind == "deflate":
            plain = zlib.decompress(compressed, -15)
        else:
            plain = zlib.decompress(compressed)
    except zlib.error as exc:
        raise SaveError("could not decompress the save") from exc
    try:
        data = json.loads(plain.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise SaveError("save JSON is damaged") from exc
    if not isinstance(data, dict):
        raise SaveError("save JSON is damaged")
    return data, marker


def encode_save(data: dict, marker: str) -> str:
    kind = MARKERS.get(marker)
    if kind is None:
        raise SaveError("unrecognized save header")
    plain = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if kind == "deflate":
        compressed = zlib.compress(plain, level=9, wbits=-15)
    else:
        compressed = zlib.compress(plain, level=9)
    return marker + base64.b64encode(compressed).decode("ascii")
