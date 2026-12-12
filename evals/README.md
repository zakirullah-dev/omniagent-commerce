# evals/

Evaluation suites that check the agents' answers, not just the code: golden conversations, prompt-injection, concurrency, tenant isolation, state compression and multi-model suites.

Why here: AI output can drift when a prompt, model or policy changes. These suites run nightly and on every release candidate, and results are compared with the previous release (plan sec. 12.4 and 13). Golden suites are versioned datasets per tenant archetype (fashion, footwear, electronics, grocery) and per tenant.

Filled in: Phase 3 (injection and security suites) and Phase 4 (golden sets; for example routing accuracy of at least 0.95).
