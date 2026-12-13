"""Fetch the pinned datasets into data/raw and verify every file."""

import hashlib
import json
import sys
import urllib.request

from ml.common import RAW, ROOT


def verify(path, source: dict) -> bool:
    if "sha256" in source:
        digest = hashlib.sha256()
        with path.open("rb") as handle:
            for chunk in iter(lambda: handle.read(1 << 20), b""):
                digest.update(chunk)
        return digest.hexdigest() == source["sha256"]
    content = path.read_bytes()
    blob = b"blob %d\0" % len(content) + content
    return hashlib.sha1(blob).hexdigest() == source["git_blob_sha1"]


def load_sources() -> list[dict]:
    return json.loads((ROOT / "config" / "sources.json").read_text(encoding="utf-8"))


def main() -> None:
    for source in load_sources():
        path = RAW / source["path"]
        if path.exists() and verify(path, source):
            print(f"ok (cached)  {source['path']}")
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        print(f"downloading  {source['path']} ({source['bytes'] / 1e6:.1f} MB, {source['licence']})")
        urllib.request.urlretrieve(source["url"], path)
        if not verify(path, source):
            path.unlink()
            sys.exit(f"hash mismatch for {source['path']}; file removed")
        print(f"verified     {source['path']}")


if __name__ == "__main__":
    main()
