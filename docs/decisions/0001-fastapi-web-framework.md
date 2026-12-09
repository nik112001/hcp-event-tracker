# 0001. FastAPI as the web framework

- **Status:** Accepted
- **Date:** 2026-12-08
- **Session:** 1

## Context

We need a Python backend that serves JSON to a future frontend and is easy to
demo. The data is relational and the main users are reviewers (compliance,
finance), so correctness of the data shapes matters more than raw speed.

## Options considered

1. **FastAPI** - type-hinted functions become validated JSON endpoints.
   - Pros: request/response validation via Pydantic; free interactive docs at `/docs`; modern, widely hired-for.
   - Cons: no built-in admin, auth or ORM; you assemble the pieces yourself.
2. **Flask** - minimal, mature micro-framework.
   - Pros: tiny, huge ecosystem, easy to learn.
   - Cons: validation and API docs need add-ons (marshmallow, flask-smorest); more glue code.
3. **Django (+ Django REST Framework)** - batteries-included.
   - Pros: ORM, migrations, auth and an admin UI out of the box.
   - Cons: heavy for a small API; its own ORM ties us to Django conventions; slower to explain end to end.

## Decision

Use FastAPI with SQLAlchemy (see 0003).

## Why

Validated, documented responses (`EventOut` in `main.py`) are exactly what a
compliance buyer wants to see: the API cannot silently return a malformed
amount. `/docs` makes the demo clickable without a frontend.

## Consequences / when we'd revisit

- We own auth, migrations (0010) and admin screens ourselves.
- Revisit if we need a back-office admin UI fast and would otherwise rebuild
  Django's admin by hand.
