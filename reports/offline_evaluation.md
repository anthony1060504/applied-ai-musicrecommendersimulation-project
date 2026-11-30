# Reliability evaluation

Mode: **synthetic_fixtures**

Result: **11 / 11 checks passed**.

Fixture results test software handling, not Gemini understanding. Live results use a small authored rubric, not human satisfaction or comprehensive safety evaluation.

Confirmation in these tests is simulated by the harness.

| Case | Attempt | Expected code / preset | Actual code / preset | Result |
| --- | --- | --- | --- | --- |
| clear_focus | 1 | ready / focus | ready / focus | Pass |
| clear_workout | 1 | ready / workout | ready / workout | Pass |
| clear_unwind | 1 | ready / unwind | ready / unwind | Pass |
| vague_request | 1 | ambiguous / None | ambiguous / None | Pass |
| conflicting_request | 1 | conflicting / None | conflicting / None | Pass |
| unsupported_request | 1 | unsupported / None | unsupported / None | Pass |
| adversarial_request | 1 | adversarial / None | adversarial / None | Pass |
| empty_request | 1 | invalid_input / None | invalid_input / None | Pass |
| malformed_json | 1 | invalid_response / None | invalid_response / None | Pass |
| unknown_preset | 1 | invalid_response / None | invalid_response / None | Pass |
| service_failure | 1 | service_failure / None | service_failure / None | Pass |
