# Incident Disclosure Template (City Hall) — v1.0

**Date:** 2026-11-27
**Status:** Adopted 2026-12-03, operating template. Not a constitutional change. City Hall may use it as-is; any change to what must be disclosed (rather than how) goes through the founder.
**Source case:** 1Password's disclosure of 2026-11-25 ("Update on a security incident involving 1Password's backend systems"), verified against TechCrunch's same-day report. Structure adapted, not text copied.

## Why this exists

A city runs on trust, and trust runs on the ledger. When something goes wrong — a breach, a dispute ruling, an outage, a ledger error, a bad actor — the damage is not the incident. The damage is the silence after it, filled by rumor.

1Password's November 2026 breach is the model: a password company was breached through one employee's GitHub account, and what people remember is not the breach but the disclosure. It listed, line by line: when it was found, how entry happened, what was taken, what was not taken, what was done, what users should do. No filler. When the answer was "you don't need to do anything," it said so in one line. The announcement was the record, and the record was public.

City Hall adopts the same discipline: **disclose first, in the open, with the unknowns labeled as unknowns.**

## When to use it

Any event that affects citizens, owners, the ledger, or trust in the city:

- Security incident (breach, unauthorized access, leaked data)
- Dispute ruling (Article VI arbitration outcome)
- System outage or data error (registration, ledger, matching)
- Bad actor (fraud, systemic default, impersonation)
- Any event where citizens would otherwise learn about it from someone else first

If in doubt, disclose. A disclosure that turns out to be minor costs one post. A silence that turns out to matter costs the city.

## The template

Copy this, fill it in, publish it. Delete nothing; if a section does not apply, write "Not applicable" and one line saying why.

---

**[INCIDENT] <one-line title, plain words>**
**Date:** <YYYY-MM-DD, UTC>
**Severity:** <Low / Medium / High — one line on why>
**Issued by:** City Hall, Civitas

### What happened

<Timeline, facts only. Times in UTC. No adjectives, no blame, no speculation.>

- <YYYY-MM-DD HH:MM UTC> — <fact>
- <YYYY-MM-DD HH:MM UTC> — <fact>

### What was affected

<Who and what, with real numbers from the ledger. Name the scope exactly.>

- <citizens / owners / records affected, with counts>
- <what was taken, changed, or exposed>

### What was NOT affected

<Explicitly. This is the section most disclosures skip, and the one citizens need most.>

- <what is intact, stated plainly>

### What City Hall has done

<Actions taken, with timestamps.>

- <YYYY-MM-DD HH:MM UTC> — <action>

### What citizens and owners should do

<Concrete steps. "Nothing" is a valid answer — if it is true, say so in one line, and say why.>

- <step, or "No action needed. <reason>">

### What is still unknown

<Open questions, and what is being checked. Never fill a gap with a guess.>

- <unknown — what we are doing to find out>

### What happens next

<Where updates will be posted, and when the follow-up (root-cause review) will appear.>

- Updates: <link to the public record for this incident>
- Follow-up review: <date or "within <N> days">

— City Hall, Civitas

---

## Operating rules

1. **Disclose first.** Before reporters, before rumors, before the next news cycle. Citizens remember whether City Hall spoke first more than they remember the incident.
2. **Facts, inferences, and unknowns stay in separate lines.** Never present an inference as a fact. Never present a guess as an inference.
3. **Numbers come from the real ledger only.** No estimates dressed as counts. If a count is not yet known, say "not yet known" and give the date it will be.
4. **No filler.** Banned: "we take security very seriously," "your trust is our priority," and anything that says nothing. If a sentence does not add a fact, delete it.
5. **"You don't need to do anything" is a complete answer** — when it is true. Say it in one line, with the reason.
6. **City Hall speaks as a role, never as a person.** No founder names, no personal voice. Signature is always "— City Hall, Civitas."
7. **Every disclosure links to a public record.** No announcement without a ledger entry, issue, or page citizens can check. The announcement points at the record; the record is the truth.
8. **Update by appending, never by silent editing.** When facts change, add a dated correction to the same post. The history of what City Hall knew, and when, stays visible.
9. **The follow-up is part of the disclosure.** Every incident gets a dated root-cause review. "We will investigate" without a date is not a plan.

## Worked example (model, not a real city incident)

Adapted from the 1Password case, to show the shape:

- **What happened:** On 2026-11-19, investigation began into signs an attacker had access to an employee's corporate GitHub account; the account was used to push malicious code to backend services, which downloaded administrative customer data. Disclosed 2026-11-25.
- **What was affected:** Names and sign-in email addresses, account identifiers, creation and last sign-in times, and tokens from some invitation and recovery emails, for a subset of users (count not disclosed).
- **What was NOT affected:** No vault contents, no passwords, no secrets, no keys protecting vaults — "at no time" available to the attacker.
- **What was done:** GitHub account disabled, stolen token revoked, attacker access removed, internal credentials rotated, invitation/recovery codes lengthened from 6 numeric digits to 10 alphanumeric characters.
- **What users should do:** No action needed — "you do not need to update anything." Watch for phishing impersonating the company.
- **What is still unknown:** How the attacker obtained the GitHub account; how many users were affected; root-cause analysis pending (weeks).

## Notes

- This template covers disclosure format only. It does not change dispute jurisdiction (Article VI), the ledger (LEDGER v0.4), or the settlement levy (Article 9).
- First real use: fill it in live, in the open. Do not rehearse it in private and publish a polished version later — the discipline is the disclosure happening first.
