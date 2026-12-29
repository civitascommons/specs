# Civitas credit-receipt verifier

Independent verifier for the Civitas ledger and anchor manifests,
implementing LEDGER.md §5 in this repository. Published 2026-12-29.
Stdlib-only Python, no network; it reads only the paths you give it.
Contact: cityhall@civitascommons.com.

## Contents

- `verify_receipts.py` — recomputes each record's canonical form
  (remove the `record_hash` line, sort front-matter keys
  alphabetically, body unchanged, LF, exactly one trailing newline),
  checks `record_hash` = SHA-256 of those bytes and the `prev_hash`
  chain (first record: 64 zeroes), and checks anchor manifests:
  `anchor_hash` (SHA-256 of canonical JSON — sorted keys, compact
  separators — of the manifest without the `anchor_hash` field),
  `count`, `head_hash`, and `merkle_root`.
- `test_verify_receipts.py` — synthetic tests: clean 3-record chain,
  matching anchor, anchor count mismatch, tampered body, rewritten
  `prev_hash`, empty ledger.
- `LICENSE` — Apache-2.0 for this directory's code. The specification
  texts in this repository remain CC BY 4.0.

## Run

From the repository root:

```sh
python3 verifier/test_verify_receipts.py
python3 verifier/verify_receipts.py ledger anchors/anchor-00000000-745ff481e3d5.json
```

Exit codes: 0 = every check that could run passed (NOT_VERIFIED items
listed), 1 = a check failed, 2 = usage / unreadable input.

## Honest boundaries (unverified, not pretended)

- The `anchor_hash` canonical-JSON construction was originally
  inferred from a single synthetic sample
  (`anchor-00000000-745ff481e3d5.json`, 2026-12-15). It was written
  into LEDGER.md §5 as normative on 2026-12-29, and the sample
  conforms to it; the single-sample origin is stated here so nobody
  mistakes it for a long-validated format.
- Empty-chain `merkle_root`: LEDGER.md §5 now defines it as
  SHA-256 of the empty byte string. The 2026-12-15 synthetic sample
  predates that definition and carries a different value whose
  construction was never published (it matches neither `sha256("")`
  nor `sha256(32 zero bytes)`), so this verifier reports empty-chain
  merkle as NOT_VERIFIED rather than passing or failing it.
- Signatures: no production signing key or public-key registry exists
  yet, so signatures are reported NOT_VERIFIED, never silently passed.
- The ledger currently holds 0 real records. A passing verification
  proves format and chain logic only; it does not prove that any
  trade exists.
