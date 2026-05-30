from typing import Dict, Any
from runtime.observability import observability
from trust.crypto_identity import NodeIdentity

class SemanticGovernance:
    def __init__(self):
        self.authority_pressure_threshold = 0.7
        
    def calculate_trust_weight(self, payload: Dict[str, Any], authority_node: NodeIdentity) -> float:
        """
        Trust-bound semantic weighting & Authority Pressure Governance.
        Calculates a trust weight based on authority pressure of the submitting node.
        """
        # Genesis nodes have absolute authority pressure
        if authority_node.is_genesis:
            weight = 1.0
        else:
            # Baseline trust weight for non-genesis nodes
            weight = 0.5
            
        observability.log_event("TRUST_WEIGHT_CALCULATED", {
            "node": authority_node.public_key,
            "weight": weight
        })
        return weight
        
    def evaluate_downstream_trust_gating(self, trust_weight: float) -> bool:
        """
        Downstream Trust Gating.
        Determines if the calculated trust weight meets the threshold for propagation.
        """
        if trust_weight >= self.authority_pressure_threshold:
            observability.log_event("DOWNSTREAM_TRUST_PROPAGATED", {"weight": trust_weight})
            return True
        else:
            observability.log_event("DOWNSTREAM_TRUST_GATED", {"weight": trust_weight}, level=30)
            return False

semantic_governance = SemanticGovernance()
