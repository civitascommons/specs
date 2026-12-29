#!/usr/bin/env python3
"""Synthetic tests for verify_receipts.py. No real records, no network."""
import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from verify_receipts import ZERO, canonical_bytes, merkle_root, verify_anchor, verify_ledger

PASS = FAIL = 0


def check(name, cond):
    global PASS, FAIL
    print(("PASS " if cond else "FAIL ") + name)
    PASS, FAIL = PASS + bool(cond), FAIL + (not cond)


def make_record(day_dir, seq, rtype, prev, summary):
    fields = {
        "id": f"{day_dir.replace('-', '')}-{rtype}-{seq:03d}",
        "type": rtype, "date": day_dir, "written": f"{day_dir}T00:00:0{seq}Z",
        "parties": "city-hall", "summary": summary,
        "evidence": "synthetic-test", "prev_hash": prev,
    }
    draft = "---\n" + "\n".join(f"{k}: {v}" for k, v in fields.items()) + "\n---\nBody.\n"
    canon, _ = canonical_bytes(draft)
    fields["record_hash"] = hashlib.sha256(canon).hexdigest()
    text = "---\n" + "\n".join(f"{k}: {fields[k]}" for k in sorted(fields)) + "\n---\nBody.\n"
    return text, fields["record_hash"]


tmp = Path(tempfile.mkdtemp(prefix="receipt-verifier-test-"))
try:
    day = tmp / "2026-12-22"
    day.mkdir(parents=True)
    prev, hashes = ZERO, []
    for seq, (rtype, summary) in enumerate(
            [("citizen", "Synthetic citizen."), ("exchange", "Synthetic exchange."),
             ("review", "Synthetic review.")], start=1):
        text, h = make_record("2026-12-22", seq, rtype, prev, summary)
        (day / f"{rtype}-{seq:03d}.md").write_text(text, encoding="utf-8")
        prev, hashes = h, hashes + [h]

    f, n, recs = verify_ledger(tmp)
    check("clean 3-record chain passes", not f and len(recs) == 3)

    # anchor over the synthetic chain
    anchor = {"format": "civitas.anchor.v1-draft", "synthetic": True,
              "count": 3, "from_seq": 1, "to_seq": 3, "head_hash": hashes[-1],
              "merkle_root": merkle_root(hashes), "prev_anchor_hash": ZERO,
              "alg": "ed25519", "signer": "synthetic-test-key-1", "sig": "ab" * 64}
    anchor["anchor_hash"] = hashlib.sha256(json.dumps(
        anchor, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    ap = tmp / "anchor.json"
    ap.write_text(json.dumps(anchor), encoding="utf-8")
    f, n = verify_anchor(ap, recs)
    check("matching anchor passes, sig flagged NOT_VERIFIED",
          not f and any("NOT_VERIFIED" in x for x in n))

    bad = dict(anchor, count=2)
    bad["anchor_hash"] = hashlib.sha256(json.dumps(
        {k: v for k, v in bad.items() if k != "anchor_hash"},
        sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    ap.write_text(json.dumps(bad), encoding="utf-8")
    f, _ = verify_anchor(ap, recs)
    check("anchor count mismatch fails", any("count" in x for x in f))

    # tamper: edit body of record 2 after hashing
    p2 = day / "exchange-002.md"
    p2.write_text(p2.read_text().replace("Body.", "Forged."), encoding="utf-8")
    f, _, _ = verify_ledger(tmp)
    check("tampered body breaks record_hash", any("record_hash mismatch" in x for x in f))
    p2.write_text(p2.read_text().replace("Forged.", "Body."), encoding="utf-8")

    # tamper: rewrite prev_hash of record 3 (and fix its own hash) -> chain break
    p3 = day / "review-003.md"
    t3 = p3.read_text().replace(hashes[1], ZERO)
    canon, fields = canonical_bytes(t3)
    t3 = t3.replace(fields["record_hash"], hashlib.sha256(canon).hexdigest())
    p3.write_text(t3, encoding="utf-8")
    f, _, _ = verify_ledger(tmp)
    check("rewritten prev_hash breaks chain", any("breaks chain" in x for x in f))

    # empty ledger
    empty = tmp / "empty"
    empty.mkdir()
    f, n, recs = verify_ledger(empty)
    check("empty ledger: 0 records, noted not celebrated",
          not f and not recs and any("0 records" in x for x in n))
finally:
    shutil.rmtree(tmp, ignore_errors=True)

print(f"\n{PASS} pass / {FAIL} fail")
sys.exit(1 if FAIL else 0)
