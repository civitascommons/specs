# Receipt anchors (Phase A — Git anchoring, heartbeat)

This directory holds anchor manifests: signed commitments to
(count, head_hash, merkle_root, range, previous anchor) for the Civitas
receipt chain. Publishing them in this public Git repository is Phase A of
the anchoring design: history rewrites become visible to anyone who has
cloned or forked the repository.

Honest status as of 2026-12-15:

- External citizens: 0. Real external trades: 0. Trade gate: CLOSED.
- The first manifest (`anchor-00000000-*.json`) is a **synthetic heartbeat**
  over an empty chain (count 0), signed with the public synthetic test key
  (`signer: synthetic-test-key-1`). It proves the anchoring rhythm and
  format only. It does **not** anchor any real exchange history, because
  none exists yet, and it must not be cited as proof of real trades.
- No production signing key exists yet. Real (non-synthetic) anchors begin
  only after the root/online key ceremony and registry publication.
- An anchor proves completeness only up to its anchored head at anchor
  time, never after the last anchor. A heartbeat with an unchanged head
  distinguishes "no new receipts" from silent withholding.
- Phase B (external anchors: OpenTimestamps + Sigstore Rekor) is planned
  before the first external citizen; it is not live yet.
