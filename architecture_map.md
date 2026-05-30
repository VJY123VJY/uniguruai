# UniGuru Canonical Architecture Map

## Overview
The canonical architecture converges all prior UniGuru governance mechanisms into a single, deterministic execution spine. It eliminates parallel trust systems in favor of an explicitly ordered, cryptographically attested lineage of execution.

## The Execution Spine Flow
All runtime mutations must traverse this bounded path:

1. **Retrieval Truth & Interpretation Boundary** (`governance.constitutional_memory`)
   - Sources the deterministic axioms and foundational rules.
2. **Ontology Legitimacy Boundaries** (`governance.ontology_discipline`)
   - Enforces strict structural adherence. Payload mutations violating expected types are immediately bounded.
3. **Contradiction Escalation Governance** (`governance.ontology_discipline.ContradictionGovernance`)
   - Any state contradiction is halted and routed to distributed arbitration; nothing is silently overridden.
4. **Semantic Authority Governance** (`governance.semantic_governance`)
   - Computes trust-weighting based on authority pressure of the submitting node.
5. **Replay Integrity Layer (RIL) & Distributed Replay Attestation (DRA)** (`trust.replay_integrity`)
   - Hashes payload into a contiguous lineage. Requires an Ed25519 signature from the node.
6. **Uncertainty Lineage Tracking** (`governance.lineage`)
   - Propagates inverse trust weights as uncertainty down the lineage graph.
7. **Downstream Trust Propagation** (`governance.semantic_governance`)
   - Gates the final mutation applying to the state if it fails the trust threshold.
8. **Observability Output** (`runtime.observability`)
   - All deterministic failures, commits, and attestations are emitted to the runtime hook layer.

## Cryptographic Sovereign Trust Upgrade
- **Ed25519 Identities**: `trust.crypto_identity` models asymmetric node provenance. `SYSTEM_CORE` is now `GENESIS_NODE` with verifiable keys.
- **Bounded Rollback**: `trust.persistence` implements `O(k)` recovery where `k` is events since the last cryptographic checkpoint snapshot, retiring Genesis-only linear reads.
