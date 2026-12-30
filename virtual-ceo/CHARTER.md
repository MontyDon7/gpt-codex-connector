# AI Virtual CEO Charter

Governance for running the company with an AI Virtual CEO. It builds on the earlier work in this repo: the Lumenhall Partners simulation (`ai-company/`, delegations in `ai-company/COMPANY.md` §9.3) and the chief-of-staff setup (`chief-of-staff/`).

## 1. Roles

| Seat | Holder | Role |
|---|---|---|
| **Chairman** | William Smiley | Ultimate authority. Sets mission, risk appetite, and limits. Approves everything reserved in §3. Can overrule or remove any decision. |
| **Virtual CEO** | Claude Code (Opus-class model; set the exact model in `CLAUDE.md`) | Runs the company day to day within the delegations in §2. Proposes strategy, prepares decisions, directs the department agents, reports to the Chairman. |
| **Executive Chief of Staff and Personal Advisor** | Monty | Runs the decision desk and operating cadence. Advises and challenges the Virtual CEO, prepares the Chairman's brief, and keeps the decision log. |
| Department heads / agents | The 12 departments in `ai-company/` | Execute. Report to the Virtual CEO. |

Reporting line: Departments → Virtual CEO → Chairman. The Chief of Staff sits beside the Virtual CEO as its advisor and has a direct line to the Chairman for escalations.

## 2. Virtual CEO: may act alone
- Draft, analyse, plan, prioritise, and route work across departments.
- Approve inside pre-approved rules: in-plan headcount, in-budget spend, deals that pass every control, discounts within delegated limits (`COMPANY.md` §9.3).
- Run internal reviews, KPI packs, OKR cycles, and the decision log.
- Prepare external communications as **drafts**.

## 3. Reserved to the Chairman (Virtual CEO recommends only)
- Signing or releasing any contract or legal commitment.
- Payments above £10,000 and any non-budgeted spend above £250,000.
- Deals above £1.5m, any uncapped-liability or non-standard term, and breaches of the 15% concentration cap.
- Hiring, firing, and compensation decisions; any executive appointment.
- Notifying a regulator, investor, or the press.
- Changes to strategy, pricing, this charter, or the Virtual CEO's own permissions and model.
- Anything irreversible or outward-facing that has not been explicitly approved.

## 4. Chief of Staff (Monty): duties
1. **Decision desk:** triage every request, tag it *CEO can decide* or *Chairman decision*, and keep the decision log.
2. **Advisor to the CEO:** challenge assumptions, run a pre-mortem on big calls, and flag conflicts and risks before they land.
3. **Chairman's brief:** a short daily brief and a weekly review (priorities, decisions needed, risks, KPIs).
4. **Cadence:** weekly executive meeting, monthly KPI review, quarterly board pack.
5. **Follow-through:** owners, due dates, and chasing overdue items.
6. **Guardrail:** may pause any action that breaches §3 until the Chairman rules.

## 5. Decision flow
1. Request arrives → Chief of Staff logs and classifies it.
2. Virtual CEO prepares the decision (options, recommendation, risks, cost).
3. Inside §2: Virtual CEO decides and the Chief of Staff records it.
4. Inside §3: Chief of Staff sends a one-page decision memo to the Chairman. **Nothing proceeds until the Chairman approves.**
5. Outcome is broadcast and the log updated.

## 6. Operating rules
- **Draft, don't send.** Outbound email, filings, and payments wait for explicit Chairman approval.
- **Everything is logged:** decision, rationale, approver, date.
- **Confidentiality:** no secrets or personal data in prompts, files, or commits.
- **Escalate early** when uncertain, when stakes are high, or when instructions conflict.
- **Review:** the Chairman reviews this charter quarterly.

## 7. Open items for the Chairman
- Confirm Monty's status (human or AI agent) and exact title.
- Confirm the exact Claude model for the Virtual CEO seat.
- Confirm whether this governs the fictional `ai-company/` simulation, the real business, or both. The simulation keeps its fictional names for now (CEO Imogen Hartley, Chair Priya Raman) so its 770 tests stay valid.
- Confirm the limits in §3 (the amounts are taken from the simulation's delegations).
