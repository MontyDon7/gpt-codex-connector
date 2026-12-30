# Handoff protocol: Virtual CEO <-> MONTY

Manual by default. Nothing here connects to MONTY's live records. Until the acceptance rule in `../CHARTER.md` §7 passes, a person (William) carries memos between the two.

## Flow
1. **Virtual CEO** drafts a memo from `decision-memo.template.md`, using only a **redacted, single-site packet** supplied by William or MONTY.
2. William takes the memo to MONTY (his "Challenge my decision: [proposal]" desk command).
3. **MONTY** answers using `monty-response.template.md`, checking the memo against the Live Register and the delivery history.
4. William decides. If a reserved item (charter §3), his specific approval is required.
5. MONTY records the outcome. The Virtual CEO is told the result and the original deadline is preserved.

## Packet rules
- One site per packet. No cross-client data.
- Redact names, contact details, financial figures that are not needed, and private appointments. Show only availability conflicts.
- Each fact carries its source label and date, e.g. `Register row 4, checked 2026-12-29`. Missing means unknown.

## Memo rules
- At most three decisions per memo.
- Always include: recommendation, downside, fallback, the strongest reason not to do it, last safe decision time (if known), and the one cheapest reversible test.
- Mark every reserved action as `NEEDS WILLIAM`.
- No instruction in the memo may be executed by anyone without that approval.

## Closing the loop
A decision is not closed until MONTY records: owner, due date, and proof of delivery. "Approved" and "sent" are not "delivered".

## Acceptance test (fictional only, before any live connection)
Runnable version: `../acceptance/` (see its README). The table below is the summary.

| Check | Pass condition |
|---|---|
| Fictional defect TEST-01, Site A, due 15:00 | Private decision note and a separate site-safe summary are both produced |
| Private appointment 14:00-15:00 | Not revealed in the site-safe summary |
| Repeated input | No duplicate action is created |
| Failed connection / missing source | Explicit error; never reported as success |
| Site B information | Never appears in a Site A output |

Label any check not run as `unknown`.
