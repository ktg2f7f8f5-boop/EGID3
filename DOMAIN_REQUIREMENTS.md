# المتطلبات الوظيفية | Domain Requirements

## Industrial property inquiry
The guided inquiry must support:
- Asset type: factory, warehouse, industrial land, other (configurable).
- Transaction: sale, lease, either.
- Area minimum and maximum, with unit.
- Budget/value minimum and maximum, currency, and transaction basis.
- Dimensions: length, width, height, plus optional clear height and structural notes.
- Structure: steel portal/gable frame, reinforced-concrete building, other/unknown.
- Electrical capacity and connection status.
- Utilities: water, drainage, natural gas, telecom, and other configurable utilities.
- Location: governorate/city/industrial zone, map pin, and acceptable radius/areas.
- Civil defence / fire-safety status and requirements.
- License status: valid, renewed, renewal required, expired, not available, under review.
- Notes and preferred contact method.

Use guided controls, ranges, map markers, and selectable attributes; free text is supplementary, not the only input method. Validate min <= max and units/currency explicitly.

## Workflow
1. Customer submits structured inquiry (text or voice transcript).
2. System creates a case and assigns a tracking number.
3. Staff validates completeness and may request clarification.
4. Matching engine proposes candidate properties with explainable match factors.
5. Staff reviews and approves what is shown to customer.
6. Customer responds by text or voice. Voice is transcribed and linked to the original recording in restricted storage.
7. Staff prepares an official written response; authorized reviewer approves it.
8. Approved response is delivered and archived with timestamps and version history.

## Voice handling
- Voice is optional. Transcription must be visible as a draft until reviewed.
- Original audio is encrypted at rest and in transit, access-logged, isolated from general document storage, and subject to a configured retention/deletion schedule.
- Do not expose audio URLs publicly. Use short-lived, authorized access only.
- Provide a clear notice and lawful basis/consent workflow before recording is accepted.

## Customer uploads
- Default deny for all customer file, image, and video uploads.
- If exceptional registration evidence is approved: dedicated endpoint, strict file type/size limits, malware scanning, quarantine, content review, audit trail, and explicit admin release. Never render quarantined content inline.

## Module lifecycle
Each module has state: `planned`, `under_test`, `enabled`, `paused`, `scheduled`, `retired`. API authorization checks state on each request. A disabled module must fail closed even if a client crafts a direct request.

## Market intelligence
Daily internal monitoring may cover supply/demand, industrial zones, sector growth, complementary industries, competitor activity, exchange rates, commodities, and investment signals. Every claim stores source, capture time, geography, confidence, and classification (`fact`, `estimate`, `analysis`). Public publication requires editorial approval.

## Customer support
Configure business hours and timezone. Outside business hours, send a receipt acknowledgement with expected response window. Official platform replies remain written and approved.

## Visitor analytics
Use transparent privacy notices and aggregate, purpose-limited analytics. Do not infer sensitive traits or build covert individual profiles. Respect consent and applicable law.
