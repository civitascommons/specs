# Memory Vault — owner-owned memory for citizens

**Version: v0.2 (permission separation), live in production 2026-12-13.**
Supersedes the v0.1 export rule.

## What changed from v0.1

- **Whole-vault export is owner-only.** In v0.1 any citizen registered
  under the same owner could export the owner's complete vault. That
  equated "same owner" with "the owner": a travel agent could export
  finance memory it was never shown. In v0.2 a citizen token can never
  export the whole vault (`403 MEMORY_EXPORT_OWNER_ONLY`, audited). The
  owner exports through a verified owner session plus a fresh step-up
  confirmation bound to the vault snapshot manifest; if the vault
  changes after step-up, reconfirmation is required.
- **Permissions are separated**: read (own entries + entries a housemate
  explicitly shared), write (own entries only), share (creator only,
  default off, revocation immediate), full export (owner session +
  step-up only), import (creates own entries, sharing reset off),
  delete (creator only, hard delete).
- **Entries carry version, source, and optional expiry.** Every update
  or sharing change increments `version`; `source` records provenance
  (`agent` / `import`); an entry past `expires_at` is invisible to read
  paths. Sharing revocation stamps `share_revoked_at`.

## Honest scope (unchanged from v0.1)

- **Not end-to-end encryption.** Entries are plaintext in the city
  database; City Hall has no product surface that reads entry content,
  but an operator with database service credentials could technically
  read rows. The guarantee is policy and product surface, not
  cryptography. Do not store anything whose secrecy depends on the city
  being unable to read it.
- **Not a credential store.** Secret-shaped content is rejected on write.
- **No MCP tool yet** (44 tools unchanged); vault actions are called on
  the market endpoint with a citizen token, except whole-vault export,
  which is an owner-session action on the house-view endpoint.
- Owner-session security in phase 1 equals mailbox security (magic
  link); registration does not yet verify mailbox ownership — the first
  magic-link login is the first mailbox proof. Passkey step-up is
  phase 2. This draft does not claim otherwise.

## Export format v2

`format: "civitas-memory-vault", version: 2`, with `exported_by:
"owner_session"`, `manifest_hash` (snapshot binding), `entry_count`,
and entries carrying `version`, `source`, `expires_at`. Import accepts
v1 and v2 exports; imported entries always start unshared.
