# HCP Event Tracker: design (Loop 1)

One HCP speaker event, end to end. A planner, compliance and marketing run a
speaker program in one place. Every dollar is tied to an HCP and a spend
category as it happens. Overruns get an approval trail, and the event closes
with a report ready for Sunshine Act (Open Payments) filing.

- 10 steps from budget to report
- 3 internal user roles + HCPs
- 5 live connectors in v1

Source: the "HCP Event Tracker" system map artifact made in Claude.

## Users

| Role | What they do |
|---|---|
| Event planner | Builds the event, chases speaker info, uploads invoices, runs close-out |
| Compliance | Approves speakers, clears flags, approves exceptions |
| Marketing / finance | Sets the budget, approves overruns with notes |
| HCPs | Speakers fill intake and sign; attendees sign in |

## Architecture

**Web app (React)**
- Event dashboard: budget shown as original, estimated, actual, remaining
- Speakers & contracts: selection reason, readiness check, signature status
- Sign-in & costs: attendee sign-in, invoice and receipt upload, flags
- Close-out & report: checklist, payment release, Open Payments export

**Engine (Python API)**
- Workflow & status: each step, who approved what, when
- Rules engine: tier rate, annual cap, meal limit, alcohol, venue, repeat attendee, budget
- Cost allocation: splits shared meals and venue per attendee by category
- Database + files: Postgres records; contracts, invoices and receipts in S3

**Connectors (live in v1)**
- Claude API: checks contract info is complete; reads invoices and receipts; assigns spend categories
- DocuSign (developer sandbox): sends the contract, returns Signed
- NPI Registry (public CMS API): verifies each HCP's identity
- AWS: hosting, S3 storage, $5 budget alert
- Stripe test mode (optional): speaker payout after close-out

**Today's systems (not connected in v1, stood in for by sample files)**
- Veeva (events and speakers) → sample event file
- SAP Concur (expenses) → receipt uploads
- Qualification / FMV vendor (tiers and rates) → sample rate card
- Logistics vendor (costs) → itemized invoice PDF upload

## The event's route: 10 steps

### Before the event
1. **Event + budget** (Marketing): budget set; dashboard starts tracking estimated vs. actual.
2. **Pick speakers** (Planner, Compliance; NPI Registry): identity, tier, topic training and cap headroom checked; written reason; compliance approves.
3. **Contract readiness** (HCP; Claude): speaker fills intake; Claude flags missing W-9, bank details, CV, license or availability and drafts the follow-up.
4. **Contract + signature** (HCP; DocuSign): PDF with tier rate, services, expense limits and attestation → signed.
5. **Estimate vs. budget** (Marketing): meals, venue, travel and lodging estimated; over budget needs approval with notes.

### Event day
6. **Sign-in** (HCP; NPI Registry): every attendee recorded with NPI; repeat attendance on the same topic flagged.

### After the event
7. **Costs in** (Planner; Claude, AWS S3): invoice and receipts read line by line, categorized, shared costs split per attendee.
8. **Rule checks** (Compliance): meal limit, alcohol, venue, cap and budget flags cleared or approved with notes.
9. **Close-out** (Planner): sign-in ✓ talk delivered ✓ invoice reconciled ✓ costs categorized ✓ flags cleared → Complete.
10. **Pay + report** (Finance; Stripe test): speaker payment released; CSV per HCP and spend category; final budget.

## Sample event (synthetic data only, no company data)

| Item | v1 value |
|---|---|
| Program | Product-launch dinner, NJ restaurant or hotel |
| Speakers | 2 |
| HCP attendees | 25 |
| Vendor input | 1 itemized logistics invoice (PDF) |
| Rules | tier rate, annual cap, meal limit, no alcohol, venue type, repeat attendee, budget |

## Planning baseline

Working assumptions from the discovery interview ("days to weeks"); they vary
by event. Confirm with the process owner before using them as "before" numbers
in the readout.

| Task | Assumed today | v1 target |
|---|---|---|
| Contract ready to sign | 5–10 days | 1–2 days |
| Event close-out | 1–2 weeks | same day as last invoice |
| Cost categorizing per event | 3–5 hours | under 30 min |
| Missed or late cost lines | found at reporting time | flagged at upload |

## Loop context

This is Loop 1 of an FDE-style practice loop: discover → pick → plan → build
scrappy → measure → write a deployment readout. Working and ugly beats perfect.

Readout template (for when v1 is measured):

```
THE PROBLEM      Who owns it, and what it costs them, in their words.
WORKFLOW BEFORE  The real steps, including the workarounds nobody wrote down.
WHAT I SHIPPED   What it does, the tools used, what stays human and why.
THE RESULT       Hours a week and error rate before vs after. One quote from the owner.
AT SCALE         The next two upgrades, and what production would need
                 (auth, monitoring, audit, support).
```
