from typing import Dict, Any
from runtime.observability import observability
from governance.constitutional_memory import csm
from governance.semantic_governance import semantic_governance
from governance.ontology_discipline import ontology_discipline, contradiction_governance
from governance.lineage import lineage_tracker
from trust.crypto_identity import identity_manager, NodeIdentity
from trust.replay_integrity import replay_layer
import traceback

class ExecutionSpine:
    """
    Canonical Execution Spine.
    Expected canonical flow:
    Retrieval Truth
    -> Interpretation Boundary
    -> Constitutional Semantic Memory
    -> Semantic Authority Governance
    -> Ontology / Contradiction / Uncertainty Governance
    -> Replay Integrity Layer
    -> Distributed Replay Attestation
    -> Reconstruction / Rollback Authenticity
    -> Downstream Trust Propagation
    -> Observability Output
    """
    def __init__(self):
        self.state: Dict[str, Any] = {}
        
    def process_mutation(self, payload: Dict[str, Any], authority_node: NodeIdentity) -> bool:
        observability.log_event("SPINE_EXECUTION_STARTED", {"payload": payload})
        
        try:
            # 1. Retrieval Truth & Interpretation Boundary (CSM)
            axiom = csm.retrieve_truth("axiom_1")
            
            # 2. Ontology Legitimacy Boundaries
            if not ontology_discipline.check_legitimacy_boundaries(payload):
                observability.log_event("SPINE_ABORTED", {"reason": "Ontology Violation"})
                return False
                
            # 3. Contradiction Escalation Governance
            current_val = self.state.get(payload.get("key"))
            resolved, reason = contradiction_governance.detect_and_arbitrate(current_val, payload.get("value"))
            if not resolved:
                observability.log_event("SPINE_ABORTED", {"reason": "Contradiction Rejected"})
                return False
                
            # 4. Semantic Authority Governance (Trust-bound weighting)
            trust_weight = semantic_governance.calculate_trust_weight(payload, authority_node)
            
            # 5. Distributed Replay Attestation (DRA) & Replay Integrity Layer (RIL)
            attested_event = replay_layer.attest_mutation(payload, authority_node)
            
            if not replay_layer.commit_mutation(attested_event):
                observability.log_event("SPINE_ABORTED", {"reason": "Replay Integrity Commit Failed"})
                return False
                
            # 6. Uncertainty Lineage Tracking
            parents = [replay_layer.latest_hash] if replay_layer.current_sequence > 1 else ["GENESIS"]
            lineage_tracker.track_uncertainty(attested_event["event_hash"], parents, 1.0 - trust_weight)
            
            # 7. Downstream Trust Propagation
            if semantic_governance.evaluate_downstream_trust_gating(trust_weight):
                # Apply mutation to state
                self.state[payload["key"]] = payload["value"]
                csm.update_memory(payload["key"], payload["value"], trust_weight)
            else:
                observability.log_event("MUTATION_GATED", {"reason": "Insufficient Trust for Downstream"})
                return False
                
            observability.log_event("SPINE_EXECUTION_COMPLETED", {"final_hash": attested_event["event_hash"]})
            return True
            
        except Exception as e:
            observability.log_event("SPINE_EXECUTION_ERROR", {"error": str(e), "trace": traceback.format_exc()}, level=40)
            return False

execution_spine = ExecutionSpine()
