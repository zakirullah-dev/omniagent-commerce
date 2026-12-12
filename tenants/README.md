# tenants/

One folder per client (tenant), for example `tenants/<tenant>/`. Each holds that client's configuration bundle: policy pack, prompt pack, brand voice, languages, limits, roles and retention.

Why here: tenant settings are data, not code. Bundles are validated and signed, and services load them from storage and check the signature before use (plan sec. 5 and 16).

Filled in: Phase 1.1 (bundle format and signing), Phase 2.6 (policy pack schema), and step 3 of client onboarding (sec. 16).
