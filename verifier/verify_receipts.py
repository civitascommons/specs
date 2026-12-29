#!/usr/bin/env python3
"""Independent Civitas credit-receipt / ledger verifier.

Published 2026-12-29 in the specs repository under Apache-2.0
(see LICENSE in this directory; specification texts remain CC BY 4.0).
Contact: cityhall@civitascommons.com.

Implements LEDGER.md (specs v0.7) section 5 canonical form:
  - remove the record_hash line
  - sort YAML front-matter keys alphabetically (byte order), one
    "key: value" per line, values exactly as in the file
  - body unchanged, UTF-8, LF, no trailing whitespace,
    exactly one trailing newline
  - record_hash = SHA-256 of those canonical bytes
  - prev_hash = previous record's record_hash in write order;
    first record prev_hash = 64 zeroes

Also checks anchor manifests (anchors/README.md, Phase A):
  - anchor_hash = SHA-256 of canonical JSON (sorted keys, compact
    separators) of the manifest without the anchor_hash field.
    NOTE: this construction was originally inferred from the single
    synthetic sample anchor-00000000-745ff481e3d5.json (2026-12-15);
    it was written into LEDGER.md section 5 as normative on
    2026-12-29, and the sample conforms to it.
  - count / head_hash must match the ledger being verified.
  - merkle_root: pairwise SHA-256 over record_hash bytes (odd leaf
    duplicated), per LEDGER.md section 5 (2026-12-29). The empty-chain
    root is defined there as sha256(""), but the 2026-12-15 synthetic
    sample predates that definition and carries a different value
    whose construction was never published, so empty-chain merkle is
    reported NOT_VERIFIED, never silently passed.
  - sig: no production signing key / public-key registry exists yet
    (anchors/README.md), so signatures are reported NOT_VERIFIED.

Exit codes: 0 = all checks that could run passed (NOT_VERIFIED items
listed), 1 = a check failed, 2 = usage / unreadable input.
Stdlib only. No network. Reads only the paths given.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ZERO = "0" * 64
TYPES = {"citizen", "exchange", "review", "calibration", "dispute",
         "invitation", "escrow", "correction", "succession"}
REQUIRED = ["id", "type", "date", "written", "parties", "summary",
            "evidence", "prev_hash", "record_hash"]
HEX64 = re.compile(r"^[0-9a-f]{64}$")
FNAME = re.compile(r"^([a-z]+)-(\d+)\.md$")


def canonical_bytes(text):
    """Return canonical bytes per LEDGER.md section 5, or raise ValueError."""
    if "\r" in text:
        raise ValueError("CRLF found; canonical form is LF only")
    lines = text.split("\n")
    if not lines or lines[0] != "---":
        raise ValueError("record does not start with --- front matter")
    try:
        end = lines.index("---", 1)
    except ValueError:
        raise ValueError("front matter not closed with ---")
    header, body = lines[1:end], lines[end + 1:]
    fields = []
    for line in header:
        if not line.strip():
            continue
        if ":" not in line:
            raise ValueError(f"header line without colon: {line!r}")
        key, value = line.split(":", 1)
        fields.append((key.strip(), value.strip()))
    keys = [k for k, _ in fields]
    if len(keys) != len(set(keys)):
        raise ValueError("duplicate header keys")
    kept = sorted((k, v) for k, v in fields if k != "record_hash")
    out = ["---"] + [f"{k}: {v}" for k, v in kept] + ["---"]
    body_text = "\n".join(body).rstrip("\n")
    canon = "\n".join(out) + "\n"
    if body_text:
        canon += body_text.rstrip() + "\n"
    canon = "\n".join(l.rstrip() for l in canon.split("\n"))
    if not canon.endswith("\n") or canon.endswith("\n\n"):
        canon = canon.rstrip("\n") + "\n"
    return canon.encode("utf-8"), dict(fields)


def verify_ledger(ledger_dir):
    """Return (failures, notes, records). records: list of dicts in write order."""
    failures, notes, records = [], [], []
    root = Path(ledger_dir)
    if not root.is_dir():
        return [f"ledger dir not found: {root}"], notes, records
    files = []
    for p in sorted(root.rglob("*.md")):
        if p.name == "README.md":
            continue
        m = FNAME.match(p.name)
        if not m:
            failures.append(f"{p}: filename not <type>-<seq>.md")
            continue
        files.append((p.parent.name, int(m.group(2)), m.group(1), p))
    files.sort(key=lambda t: (t[0], t[1]))
    seen_ids = set()
    prev = ZERO
    for day, seq, ftype, p in files:
        try:
            text = p.read_text(encoding="utf-8")
            canon, fields = canonical_bytes(text)
        except (OSError, UnicodeDecodeError, ValueError) as e:
            failures.append(f"{p}: {e}")
            continue
        for k in REQUIRED:
            if k not in fields:
                failures.append(f"{p}: missing required field {k}")
        if fields.get("type") not in TYPES:
            failures.append(f"{p}: unknown type {fields.get('type')!r}")
        if fields.get("type") != ftype:
            failures.append(f"{p}: type field {fields.get('type')!r} != filename type {ftype!r}")
        if fields.get("id") in seen_ids:
            failures.append(f"{p}: duplicate id {fields.get('id')!r}")
        seen_ids.add(fields.get("id"))
        for k in ("prev_hash", "record_hash"):
            if k in fields and not HEX64.match(fields[k]):
                failures.append(f"{p}: {k} is not 64 lowercase hex")
        digest = hashlib.sha256(canon).hexdigest()
        if fields.get("record_hash") != digest:
            failures.append(
                f"{p}: record_hash mismatch (file {fields.get('record_hash')}, recomputed {digest})")
        if fields.get("prev_hash") != prev:
            failures.append(
                f"{p}: prev_hash breaks chain (file {fields.get('prev_hash')}, expected {prev})")
        # signed-record rule: alg required if any sig field present
        if any(k in fields for k in ("sig", "signer")) and "alg" not in fields:
            failures.append(f"{p}: signed record without alg")
        if "sig" in fields:
            notes.append(f"{p}: signature present but NOT_VERIFIED (no key registry)")
        prev = fields.get("record_hash", prev)
        records.append({"path": str(p), "id": fields.get("id"),
                        "record_hash": fields.get("record_hash")})
    if not records and not failures:
        notes.append("ledger holds 0 records; chain is trivially intact, "
                     "head is 64 zeroes (this proves nothing about trades)")
    return failures, notes, records


def merkle_root(hashes):
    if not hashes:
        return None
    level = [bytes.fromhex(h) for h in hashes]
    while len(level) > 1:
        if len(level) % 2:
            level.append(level[-1])
        level = [hashlib.sha256(level[i] + level[i + 1]).digest()
                 for i in range(0, len(level), 2)]
    return level[0].hex()


def verify_anchor(path, records):
    failures, notes = [], []
    try:
        d = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        return [f"{path}: unreadable anchor: {e}"], notes
    body = {k: v for k, v in d.items() if k != "anchor_hash"}
    canon = json.dumps(body, sort_keys=True, separators=(",", ":")).encode()
    if hashlib.sha256(canon).hexdigest() != d.get("anchor_hash"):
        failures.append(f"{path}: anchor_hash mismatch under LEDGER.md section 5 canonical-JSON construction")
    head = records[-1]["record_hash"] if records else ZERO
    if d.get("count") != len(records):
        failures.append(f"{path}: count {d.get('count')} != ledger records {len(records)}")
    if d.get("head_hash") != head:
        failures.append(f"{path}: head_hash {d.get('head_hash')} != ledger head {head}")
    root = merkle_root([r["record_hash"] for r in records])
    if root is None:
        notes.append(f"{path}: empty-chain merkle_root NOT_VERIFIED "
                     "(sample predates the 2026-12-29 definition; root matches neither "
                     "sha256('') nor sha256(32 zero bytes))")
    elif d.get("merkle_root") != root:
        failures.append(f"{path}: merkle_root mismatch under LEDGER.md section 5 pairwise construction")
    if d.get("sig"):
        notes.append(f"{path}: sig by {d.get('signer')!r} NOT_VERIFIED "
                     "(no production key / registry yet)")
    if d.get("synthetic"):
        notes.append(f"{path}: synthetic anchor; proves format/rhythm only, "
                     "not any real exchange history")
    return failures, notes


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    ledger_dir, anchors = argv[1], argv[2:]
    failures, notes, records = verify_ledger(ledger_dir)
    for a in anchors:
        f, n = verify_anchor(a, records)
        failures += f
        notes += n
    for n in notes:
        print(f"NOTE  {n}")
    for f in failures:
        print(f"FAIL  {f}")
    print(f"records={len(records)} failures={len(failures)} notes={len(notes)}")
    print("RESULT: " + ("FAIL" if failures else "PASS (with NOT_VERIFIED items above, if any)"))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
