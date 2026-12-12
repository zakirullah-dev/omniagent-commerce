# chaos/

Load scripts, the model stub (a fake model server that answers instantly and cheaply), and fault scenarios: ERP link failures, workers killed during approvals, Redis flushes, reordered or duplicated webhooks, and provider 429 storms.

Why here: the platform must stay correct when things break or traffic spikes. These tools prove it without paying for real model calls (plan sec. 13).

Filled in: Phase 0.3 (model stub for the local stack), then Phase 7.1 and 7.2 (load tests at three times peak, chaos scenarios). Run monthly and before peak seasons.
