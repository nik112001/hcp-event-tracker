# 0007. EventAttendance join table for who attended what

- **Status:** Accepted
- **Date:** 2026-12-08
- **Session:** 1

## Context

The same HCP can attend many events. A key compliance rule is the repeat
attendee check: the same NPI attending the same topic more than once in 12
months suggests the meal is a perk, not education. We also need RSVP vs actual
sign-in.

## Options considered

1. **`Attendee` (one row per person, unique NPI) + `EventAttendance` join table.**
   - Pros: classic many-to-many; repeat-attendee rule is one query on (attendee_id, topic, date); per-visit data (`signed_in_at`, `topic`) has a home.
   - Cons: an extra table and join; two inserts per sign-in.
2. **Attendee list stored on `Event`** (JSON array or comma-separated NPIs).
   - Pros: simple to write; one row per event.
   - Cons: cross-event questions ("every event Dr X attended") need scanning every event; no FK integrity; nowhere to store sign-in time per person.
3. **`Attendee` rows owned by one event** (`event_id` on Attendee).
   - Pros: simple one-to-many.
   - Cons: the same doctor becomes a new row at every event, so repeat detection depends on matching names/NPIs across duplicates.

## Decision

Unique `Attendee` per NPI, linked to events through `EventAttendance`.

## Why

The repeat-attendee rule is something a pharma compliance team actually gets
audited on; the model should make it trivial and reliable. Copying `topic` onto
the attendance row freezes what was presented that night even if the event is
edited later.

## Consequences / when we'd revisit

- Missing today: a unique constraint on (event_id, attendee_id) to block double
  RSVPs. Add with the sign-in feature.
- Note the inconsistency: `Speaker` is still per-event (`event_id` on Speaker),
  i.e. option 3. Revisit when annual-cap checks need one speaker across events.
