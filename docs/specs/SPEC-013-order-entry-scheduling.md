# SPEC-013 · Doctor order entry and procedure scheduling

- **Status:** in progress
- **Milestone:** M6
- **Owner:** agent
- **Related decisions:** D-016, D-021, D-026

## Goal
The live demo shows the whole story, from the doctor's order to the booked procedure. Before this spec, a script made the orders, and the story ended at the payer approval.

## Scope
In: an order-entry page in a demo EHR, which writes a FHIR ServiceRequest to HAPI and lets intake pick it up; a seed mode with charts and no orders; a scheduling agent that books the procedure after an approval.
Out: a slot search in a real scheduling system, and patient messages.

## Behavior
- `seed_hapi --charts-only` seeds patients, insurance, conditions and notes with no orders. It sets open demo orders on HAPI to `revoked`, so a new import finds no old orders.
- `GET /api/ehr/patients` lists the demo patients with insurance, diagnosis and the suggested order.
- `POST /api/ehr/orders` `{mrn, cpt, reason}`: writes an active ServiceRequest for the patient (tagged demo data, new identifier each time), then runs intake on HAPI. It returns the order reference and the new case id.
- The web page **Order entry** (demo EHR): pick a patient, pick a procedure, write the reason, then **Sign order**. It links to the new case.
- A1 (on a request, a reply or an appeal) moves the case to the stage `schedule`. The scheduling agent then books the first weekday slot at 09:00, at least 3 days ahead:
  - For HAPI patients it writes a FHIR Appointment (status `booked`, based on the order, with the auth number in the comment).
  - The Epic sandbox is read-only, so for Epic patients it records the slot and tells staff to book it in Epic.
  - It saves `request.appointment`, closes the case as approved, and writes an `appointment.booked` audit event.

## Acceptance criteria
- [ ] Unit tests: slot rule, A1 goes to `schedule`, route sends `schedule` to the scheduling agent, appointment resource shape.
- [ ] Live: sign Maria's MRI order on the page, the case appears, run agents, add the outside note, approve, run: portal A1, then an Appointment on HAPI.
- [ ] Case page and thread show the booking.

## Verification
