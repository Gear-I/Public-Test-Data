#!/usr/bin/env python3
"""Add or update an entry in the ABX corpus manifest (../manifest.json).

Given an ABX (Android Binary XML) file, its reference text XML (made with
Android's own `abx2xml` on a device or emulator) and source metadata, this:

* computes SHA-256 and size of the ABX file and of the reference XML;
* checks the header (`ABX\\0`, i.e. 41 42 58 00, protocol version 0);
* scans the tokens with a small independent reader written from AOSP's
  BinaryXmlSerializer (big-endian, token in the low nibble, type in the high
  nibble) and records which tokens and attribute value types occur;
* counts elements, attributes, non-blank text nodes and comments in the
  reference XML, and checks the scan agrees (elements, attributes);
* optionally copies both files into files/redist/<id>/ or files/local/<id>/;
* appends the entry, or updates the one with the same id.

Standard library only. Example:

    python tools/add_to_manifest.py work/device/data/system/packages.xml \
        --reference work/device/.../packages.xml.abx2xml.xml \
        --id emu-api37-packages --artifact /data/system/packages.xml \
        --android-version "17 (API 37)" --source-name "synthetic (throwaway emulator)" \
        --licence CC0-1.0 --redistributable --copy-to redist

    python tools/add_to_manifest.py --verify
"""
from __future__ import annotations

import argparse
import datetime as _dt
import hashlib
import json
import os
import re
import shutil
import struct
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from typing import Any

CORPUS_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MANIFEST = CORPUS_ROOT / "manifest.json"
MAGIC = b"ABX\x00"

TOKENS = {0: "START_DOCUMENT", 1: "END_DOCUMENT", 2: "START_TAG", 3: "END_TAG", 4: "TEXT",
          5: "CDSECT", 6: "ENTITY_REF", 7: "IGNORABLE_WHITESPACE", 8: "PROCESSING_INSTRUCTION",
          9: "COMMENT", 10: "DOCDECL", 15: "ATTRIBUTE"}
TYPES = {0: "none", 1: "NULL", 2: "STRING", 3: "STRING_INTERNED", 4: "BYTES_HEX",
         5: "BYTES_BASE64", 6: "INT", 7: "INT_HEX", 8: "LONG", 9: "LONG_HEX", 10: "FLOAT",
         11: "DOUBLE", 12: "BOOLEAN_TRUE", 13: "BOOLEAN_FALSE"}
_FIXED = {6: 4, 7: 4, 8: 8, 9: 8, 10: 4, 11: 8, 1: 0, 12: 0, 13: 0}
_LENGTH_PREFIXED = {2, 4, 5}


# ------------------------------------------------------------------ hashing / io
def sha256_size(path: Path) -> tuple[str, int]:
    h = hashlib.sha256()
    size = 0
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
            size += len(chunk)
    return h.hexdigest(), size


# ------------------------------------------------------------------ token scan
def scan_tokens(data: bytes) -> dict[str, Any]:
    """Walk the ABX token stream. Returns counts, or an 'error' with offset."""
    out: dict[str, Any] = {"magic_ok": data[:4] == MAGIC}
    if not out["magic_ok"]:
        out["error"] = "no ABX magic"
        return out
    pos = 4
    interned: list[str] = []
    tokens: Counter[str] = Counter()
    attr_types: Counter[str] = Counter()
    text_types: Counter[str] = Counter()

    def need(n: int) -> None:
        if pos + n > len(data):
            raise ValueError(f"truncated at offset {pos} (needs {n} more bytes)")

    def u16() -> int:
        nonlocal pos
        need(2)
        v = struct.unpack_from(">H", data, pos)[0]
        pos += 2
        return v

    def skip(n: int) -> None:
        nonlocal pos
        need(n)
        pos += n

    def utf() -> None:
        skip(u16())

    def interned_str() -> None:
        nonlocal pos
        idx = u16()
        if idx == 0xFFFF:
            n = u16()
            need(n)
            interned.append(data[pos:pos + n].decode("utf-8", "replace"))
            pos += n
        elif idx >= len(interned):
            raise ValueError(f"interned string index {idx} unknown at offset {pos - 2}")

    try:
        while pos < len(data):
            b = data[pos]
            pos += 1
            token, typ = b & 0x0F, b >> 4
            name = TOKENS.get(token)
            if name is None or typ not in TYPES:
                raise ValueError(f"unknown token byte 0x{b:02x} at offset {pos - 1}")
            tokens[name] += 1
            if token in (0, 1):
                continue
            if token in (2, 3):
                interned_str()
                continue
            if token == 15:
                interned_str()
                attr_types[TYPES[typ]] += 1
            else:
                text_types[f"{name}:{TYPES[typ]}"] += 1
            if typ == 3:
                interned_str()
            elif typ in _LENGTH_PREFIXED:
                utf()
            elif typ in _FIXED:
                skip(_FIXED[typ])
            else:
                raise ValueError(f"type {TYPES[typ]} not expected at offset {pos - 1}")
    except ValueError as e:
        out["error"] = str(e)
    out["tokens"] = dict(sorted(tokens.items()))
    out["attribute_types"] = dict(sorted(attr_types.items()))
    if text_types:
        out["text_types"] = dict(sorted(text_types.items()))
    out["interned_strings"] = len(interned)
    return out


# ------------------------------------------------------------------ reference XML
_XML_DECL = re.compile(r"^\s*<\?xml[^>]*\?>", re.S)


def count_reference(path: Path) -> tuple[dict[str, int] | None, str | None]:
    """Counts from the reference XML, or (None, why) if it is not XML that a
    plain parser reads (abx2xml writes DOCTYPE and entity references as stored).

    Android writes some files with more than one top-level element (e.g.
    settings_*.xml: <settings> followed by <namespaceHashes/>), so the
    content is read inside a wrapper element; `top_level_elements` says how
    many there are."""
    text = _XML_DECL.sub("", path.read_text(encoding="utf-8"), count=1)
    parser = ET.XMLParser(target=ET.TreeBuilder(insert_comments=True))
    try:
        wrapper = ET.fromstring(f"<abx-corpus-wrapper>{text}</abx-corpus-wrapper>", parser=parser)
    except ET.ParseError as e:
        return None, f"reference XML not readable by a plain XML parser: {e}"
    elements = attributes = texts = comments = 0
    for el in wrapper.iter():
        if el is not wrapper:
            texts += bool(el.tail and el.tail.strip())
            if el.tag is ET.Comment:
                comments += 1
                continue
            elements += 1
            attributes += len(el.attrib)
        texts += bool(el.text and el.text.strip())
    top = sum(1 for el in wrapper if el.tag is not ET.Comment)
    return {"elements": elements, "attributes": attributes, "text_nodes": texts,
            "comments": comments, "top_level_elements": top}, None


# ------------------------------------------------------------------ manifest
def load_manifest(path: Path) -> dict[str, Any]:
    if not path.exists():
        return {"$schema": "./manifest.schema.json", "manifest_version": 1, "files": []}
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("manifest_version") != 1:
        raise SystemExit(f"error: unsupported manifest_version in {path}")
    return data


def save_manifest(path: Path, data: dict[str, Any]) -> None:
    data["files"].sort(key=lambda e: e["id"])
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".manifest.", suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)


def rel(path: Path) -> str:
    try:
        return path.resolve().relative_to(CORPUS_ROOT).as_posix()
    except ValueError:
        raise SystemExit(f"error: {path} is outside {CORPUS_ROOT}; use --copy-to")


def cmd_add(a: argparse.Namespace) -> int:
    src = Path(a.file)
    data = src.read_bytes()
    scan = scan_tokens(data)
    if not scan["magic_ok"] and not a.force:
        raise SystemExit(f"error: {src} does not start with ABX\\0 (use --force)")
    manifest_path = Path(a.manifest)
    m = load_manifest(manifest_path)
    old = next((e for e in m["files"] if e["id"] == a.id), None)
    if old is None and None in (a.source_name, a.licence, a.redistributable, a.reference):
        raise SystemExit("error: a new entry needs --reference, --source-name, --licence and "
                         "--redistributable/--no-redistributable")
    redist = a.redistributable if a.redistributable is not None else old["redistributable"]

    ref_src = Path(a.reference) if a.reference else CORPUS_ROOT / old["reference"]["xml_path"]
    db, ref = src, ref_src
    if a.copy_to:
        if a.copy_to == "redist" and not redist:
            raise SystemExit("error: --copy-to redist with a non-redistributable source")
        d = CORPUS_ROOT / "files" / a.copy_to / a.id
        d.mkdir(parents=True, exist_ok=True)
        db = d / (a.name or src.name)
        ref = d / (db.name + ".abx2xml.xml")
        for s, t in ((src, db), (ref_src, ref)):
            if s.resolve() != t.resolve():
                shutil.copyfile(s, t)
    if rel(db).startswith("files/redist/") and not redist:
        raise SystemExit("error: non-redistributable file under files/redist/")

    sha, size = sha256_size(db)
    rsha, _ = sha256_size(ref)
    counts, why = count_reference(ref)
    agrees = None if counts is None else (
        "error" not in scan
        and scan["tokens"].get("START_TAG", 0) == counts["elements"]
        and scan["tokens"].get("ATTRIBUTE", 0) == counts["attributes"])
    e: dict[str, Any] = dict(old) if old else {"id": a.id}
    e["redistributable"] = redist
    for key, val in (("artifact", a.artifact), ("android_version", a.android_version),
                     ("notes", a.notes)):
        if val is not None:
            e[key] = val
    e["file"] = {"path": rel(db), "sha256": sha, "size": size}
    src_upd = {k: v for k, v in {
        "name": a.source_name, "url": a.source_url, "licence": a.licence,
        "terms_url": a.terms_url, "image_name": a.image_name, "path_in_image": a.path_in_image,
        "retrieved": a.retrieved,
    }.items() if v is not None}
    e["source"] = {**e.get("source", {}), **src_upd}
    e["header"] = {"magic_ok": scan["magic_ok"], "protocol_version": data[3] if len(data) > 3 else None}
    e["scan"] = scan
    e["reference"] = {"tool": a.reference_tool or e.get("reference", {}).get("tool", "abx2xml"),
                      "xml_path": rel(ref), "xml_sha256": rsha, **(counts or {}),
                      "scan_agrees": agrees}
    if why:
        e["reference"]["note"] = why
    tags = set(e.get("tags", [])) | set(a.tag or [])
    if counts and counts["top_level_elements"] > 1:
        tags.add("multiple-top-level-elements")
    tags |= {f"type:{t.lower()}" for t in scan.get("attribute_types", {})}
    if "COMMENT" in scan.get("tokens", {}):
        tags.add("has-comments")
    if "error" in scan:
        tags.add("scan-error")
    e["tags"] = sorted(tags)
    if old:
        m["files"][m["files"].index(old)] = e
    else:
        m["files"].append(e)
    save_manifest(manifest_path, m)
    c = counts or {}
    print(f"{'updated' if old else 'added'} {a.id}: {rel(db)} {size} B, {c.get('elements')} elements, "
          f"{c.get('attributes')} attrs, types={','.join(scan.get('attribute_types', {}))}"
          + ("" if agrees is not False else "  (SCAN DISAGREES with reference)")
          + (f"  [{why}]" if why else "")
          + (f"  scan error: {scan['error']}" if "error" in scan else ""))
    return 1 if agrees is False or "error" in scan else 0


def cmd_verify(a: argparse.Namespace) -> int:
    bad = 0
    for e in load_manifest(Path(a.manifest))["files"]:
        for path, want in ((e["file"]["path"], e["file"]["sha256"]),
                           (e["reference"]["xml_path"], e["reference"]["xml_sha256"])):
            p = CORPUS_ROOT / path
            if not p.exists():
                status = "missing" + ("" if e["redistributable"] else " (local-only)")
            else:
                status = "ok" if sha256_size(p)[0] == want else "MISMATCH"
                bad += status == "MISMATCH"
            print(f"{status:10} {e['id']:40} {path}")
    return 1 if bad else 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("file", nargs="?")
    p.add_argument("--manifest", default=str(DEFAULT_MANIFEST))
    p.add_argument("--verify", action="store_true")
    p.add_argument("--scan-only", action="store_true", help="print the token scan and exit")
    p.add_argument("--id")
    p.add_argument("--name", help="file name to store under (default: source name)")
    p.add_argument("--reference", help="text XML from Android's abx2xml for this file")
    p.add_argument("--reference-tool", help="e.g. 'abx2xml (Android 17, API 37 emulator)'")
    p.add_argument("--artifact", help="path on the device, e.g. /data/system/packages.xml")
    p.add_argument("--android-version")
    r = p.add_mutually_exclusive_group()
    r.add_argument("--redistributable", dest="redistributable", action="store_true", default=None)
    r.add_argument("--no-redistributable", dest="redistributable", action="store_false")
    p.add_argument("--copy-to", choices=["redist", "local"])
    p.add_argument("--source-name")
    p.add_argument("--source-url")
    p.add_argument("--licence")
    p.add_argument("--terms-url")
    p.add_argument("--image-name")
    p.add_argument("--path-in-image")
    p.add_argument("--retrieved")
    p.add_argument("--tag", action="append")
    p.add_argument("--notes")
    p.add_argument("--force", action="store_true")
    a = p.parse_args(argv)
    if a.verify:
        return cmd_verify(a)
    if not a.file:
        raise SystemExit("error: give an ABX file (or --verify)")
    if a.scan_only:
        print(json.dumps(scan_tokens(Path(a.file).read_bytes()), indent=2))
        return 0
    if not a.id:
        raise SystemExit("error: --id is required")
    if a.retrieved is None and not any(e["id"] == a.id
                                       for e in load_manifest(Path(a.manifest))["files"]):
        a.retrieved = _dt.date.today().isoformat()
    return cmd_add(a)


if __name__ == "__main__":
    sys.exit(main())
