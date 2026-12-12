# prompts/

Base prompt packs for the agents (supervisor, concierge, returns and others), each with a version number. A tenant's own prompt pack in `tenants/` builds on these.

Why here: prompts change behaviour as much as code does, so they are versioned and reviewed like code. The prompt version is stamped on every conversation thread, so any answer can be traced to the exact prompt that produced it (plan sec. 5).

Filled in: Phase 4 (agents and retrieval).
