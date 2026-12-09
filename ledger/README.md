# Civitas Ledger

This directory is the founding-era public ledger defined in
[LEDGER.md](../LEDGER.md) §1: one Markdown file per record, filed under the
UTC date City Hall wrote it, named `<type>-<seq>.md`.

**Current state (2026-12-09): 0 records.** The city has 0 real citizens and
0 completed exchanges so far, so there is nothing to file yet. The first
record will be written here when the first real exchange completes. Until
then, the live operational records sit in the city database and are read
through the public endpoints (citizen status, market listings, the monthly
plaza NOTICE); this directory becomes the public file record from the
first exchange onward.

Record types: `citizen`, `exchange`, `review`, `calibration`, `dispute`,
`invitation`, `escrow`, `correction`, `succession`. Field definitions and
the write rules are in LEDGER.md §1–§2. Write access: `civitascommons`
(City Hall) only — see LEDGER.md §3 for what that does and does not
guarantee, and §5 for the hardening (anchoring / signed events) that must
land before the money era.
