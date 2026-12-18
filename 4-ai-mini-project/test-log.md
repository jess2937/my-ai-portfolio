# Test Log


---

## Improvement and Re-test (live Groq, 2026-12-18)

**Model:** llama-3.3-70b-versatile
**Method:** each version drafted one email per supplier (6 suppliers), 2 runs each, using the same sample data and a 7 day safety buffer.
**Prompt change under test:** improvement_v1.txt (baseline) compared with improvement_v2.txt (revised). [Add one line describing the wording you changed.]

| Prompt version | Emails drafted | AI output accepted | Numbers match pandas | Supplier isolation clean | Fallback used |
|---|---|---|---|---|---|
| improvement_v1.txt | 12 | 0 of 12 | 12 of 12 | 12 of 12 | 12 |
| improvement_v2.txt | 12 | 0 of 12 | 12 of 12 | 12 of 12 | 12 |

**Verdict:** The change made no difference: AI output was accepted 0 of 12 times for both versions.

Numbers in every final email match pandas by design, because Python inserts them and the code checks them. The measure that can change between prompts is how often the AI wording passes validation without the template fallback.

## Failure Observations
* improvement_v1.txt, run 1, Apex Electronics Pvt Ltd: Unable to reach Groq API due to a network/connection error.
* improvement_v1.txt, run 1, Bharat Office Supplies: Unable to reach Groq API due to a network/connection error.
* improvement_v1.txt, run 1, Deccan FMCG Distributors: Unable to reach Groq API due to a network/connection error.
* improvement_v1.txt, run 1, Kaveri Packaging Co: Unable to reach Groq API due to a network/connection error.
* improvement_v1.txt, run 1, Narmada Home Appliances: Unable to reach Groq API due to a network/connection error.
* improvement_v1.txt, run 1, Vindhya Hardware & Tools: Unable to reach Groq API due to a network/connection error.
* improvement_v1.txt, run 2, Apex Electronics Pvt Ltd: Unable to reach Groq API due to a network/connection error.
* improvement_v1.txt, run 2, Bharat Office Supplies: Unable to reach Groq API due to a network/connection error.
* improvement_v1.txt, run 2, Deccan FMCG Distributors: Unable to reach Groq API due to a network/connection error.
* improvement_v1.txt, run 2, Kaveri Packaging Co: Unable to reach Groq API due to a network/connection error.
* improvement_v1.txt, run 2, Narmada Home Appliances: Unable to reach Groq API due to a network/connection error.
* improvement_v1.txt, run 2, Vindhya Hardware & Tools: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 1, Apex Electronics Pvt Ltd: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 1, Bharat Office Supplies: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 1, Deccan FMCG Distributors: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 1, Kaveri Packaging Co: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 1, Narmada Home Appliances: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 1, Vindhya Hardware & Tools: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 2, Apex Electronics Pvt Ltd: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 2, Bharat Office Supplies: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 2, Deccan FMCG Distributors: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 2, Kaveri Packaging Co: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 2, Narmada Home Appliances: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 2, Vindhya Hardware & Tools: Groq API returned HTTP status 404. Check model availability or quota.

---

## Improvement and Re-test (live Groq, 2026-12-18)

**Model:** llama-3.3-70b-versatile
**Method:** each version drafted one email per supplier (6 suppliers), 2 runs each, using the same sample data and a 7 day safety buffer.
**Prompt change under test:** improvement_v1.txt (baseline) compared with improvement_v2.txt (revised). [Add one line describing the wording you changed.]

| Prompt version | Emails drafted | AI output accepted | Numbers match pandas | Supplier isolation clean | Fallback used |
|---|---|---|---|---|---|
| improvement_v1.txt | 12 | 0 of 12 | 12 of 12 | 12 of 12 | 12 |
| improvement_v2.txt | 12 | 0 of 12 | 12 of 12 | 12 of 12 | 12 |

**Verdict:** The change made no difference: AI output was accepted 0 of 12 times for both versions.

Numbers in every final email match pandas by design, because Python inserts them and the code checks them. The measure that can change between prompts is how often the AI wording passes validation without the template fallback.

## Failure Observations
* improvement_v1.txt, run 1, Apex Electronics Pvt Ltd: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v1.txt, run 1, Bharat Office Supplies: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v1.txt, run 1, Deccan FMCG Distributors: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v1.txt, run 1, Kaveri Packaging Co: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v1.txt, run 1, Narmada Home Appliances: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v1.txt, run 1, Vindhya Hardware & Tools: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v1.txt, run 2, Apex Electronics Pvt Ltd: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v1.txt, run 2, Bharat Office Supplies: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v1.txt, run 2, Deccan FMCG Distributors: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v1.txt, run 2, Kaveri Packaging Co: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v1.txt, run 2, Narmada Home Appliances: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v1.txt, run 2, Vindhya Hardware & Tools: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 1, Apex Electronics Pvt Ltd: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 1, Bharat Office Supplies: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 1, Deccan FMCG Distributors: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 1, Kaveri Packaging Co: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 1, Narmada Home Appliances: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 1, Vindhya Hardware & Tools: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 2, Apex Electronics Pvt Ltd: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 2, Bharat Office Supplies: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 2, Deccan FMCG Distributors: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 2, Kaveri Packaging Co: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 2, Narmada Home Appliances: Groq API returned HTTP status 404. Check model availability or quota.
* improvement_v2.txt, run 2, Vindhya Hardware & Tools: Groq API returned HTTP status 404. Check model availability or quota.

---

## Improvement and Re-test (live Groq, 2026-12-18)

**Model:** openai/gpt-oss-120b
**Method:** each version drafted one email per supplier (6 suppliers), 2 runs each, using the same sample data and a 7 day safety buffer.
**Prompt change under test:** improvement_v1.txt (baseline) compared with improvement_v2.txt (revised). [Add one line describing the wording you changed.]

| Prompt version | Emails drafted | AI output accepted | Numbers match pandas | Supplier isolation clean | Fallback used |
|---|---|---|---|---|---|
| improvement_v1.txt | 12 | 7 of 12 | 12 of 12 | 12 of 12 | 5 |
| improvement_v2.txt | 12 | 11 of 12 | 12 of 12 | 12 of 12 | 1 |

**Verdict:** The change helped: AI output was accepted 11 of 12 times with version 2, against 7 of 12 with version 1.

Numbers in every final email match pandas by design, because Python inserts them and the code checks them. The measure that can change between prompts is how often the AI wording passes validation without the template fallback.

## Failure Observations
* improvement_v1.txt, run 1, Kaveri Packaging Co: Groq API returned HTTP status 400. Check model availability or quota.
* improvement_v1.txt, run 1, Vindhya Hardware & Tools: Groq API returned HTTP status 400. Check model availability or quota.
* improvement_v1.txt, run 2, Deccan FMCG Distributors: Groq API returned HTTP status 400. Check model availability or quota.
* improvement_v1.txt, run 2, Kaveri Packaging Co: Groq API returned HTTP status 400. Check model availability or quota.
* improvement_v1.txt, run 2, Vindhya Hardware & Tools: Groq API returned HTTP status 400. Check model availability or quota.
* improvement_v2.txt, run 1, Deccan FMCG Distributors: Groq API returned HTTP status 400. Check model availability or quota.
