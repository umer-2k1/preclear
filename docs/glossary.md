# Glossary

| Term | Meaning |
|---|---|
| Prior authorization (PA) | Payer approval needed before a service is performed. |
| Payer | Insurance company that decides coverage. |
| Provider | Clinic or hospital that delivers care. Our user. |
| EHR | Electronic Health Record system, for example Epic. |
| FHIR | HL7 standard for healthcare data as REST + JSON resources. We use R4. |
| SMART backend services | OAuth flow where an app signs in with a private key, no user. |
| JWKS | JSON file with public keys. Epic uses it to check our signed JWT. |
| Clearinghouse | Middleman that routes standard messages between providers and payers. Stedi. |
| X12 270/271 | Eligibility question and answer. |
| X12 278 | Prior authorization request and response. |
| Da Vinci CRD / DTR / PAS | HL7 FHIR guides: discover requirements, collect documentation, submit prior auth. |
| CMS-0057-F | US rule that requires payer prior auth APIs from 2027. |
| CPT | Procedure code, for example 72148 (MRI lumbar without contrast). |
| ICD-10 | Diagnosis code, for example M54.16 (lumbar radiculopathy). |
| NPI | National Provider Identifier. Checked in the NPPES registry. |
| Pended | Payer has not decided yet. |
| RFI | Request for information from the payer. |
| Review action code | Code in a 278 / PAS response: approved, pended, denied, and so on. |
| Model role | Name the code uses for an LLM job (`reasoning`, `extract`, `vision`, `computer`). LiteLLM maps it to a model. |
| Approval gate | LangGraph `interrupt()` that waits for a human decision. |
