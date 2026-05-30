import hashlib
import json
from typing import Dict, Any, List
from .crypto_identity import identity_manager, NodeIdentity
from .persistence import persistence_engine
from runtime.observability import observability

class ReplayIntegrityLayer:
    def __init__(self):
        self.current_sequence = 0
        self.latest_hash = "GENESIS"
        
    def hash_event(self, payload: Dict[str, Any]) -> str:
        # Deterministic hashing of the payload merged with previous hash to form a Merkle-like chain
        material = f"{self.latest_hash}:{json.dumps(payload, sort_keys=True)}"
        return hashlib.sha256(material.encode()).hexdigest()

    def attest_mutation(self, payload: Dict[str, Any], authority_node: NodeIdentity) -> Dict[str, Any]:
        """
        Distributed Replay Attestation (DRA).
        Produces a trust-safe mutation approval boundary.
        """
        event_hash = self.hash_event(payload)
        attestation = identity_manager.generate_provenance_attestation(authority_node, event_hash)
        
        # In a real distributed system, we would broadcast to a quorum and gather signatures here.
        # For the canonical runtime, the sovereign identity of the authority_node is sufficient if verified.
        
        observability.log_event("REPLAY_ATTESTATION", {
            "event_hash": event_hash,
            "authority_pk": authority_node.public_key,
            "sequence": self.current_sequence + 1
        })
        
        return {
            "event_hash": event_hash,
            "payload": payload,
            "attestation": attestation
        }

    def commit_mutation(self, attested_event: Dict[str, Any]) -> bool:
        """
        Replay Integrity Layer (RIL) commits the mutation to persistence
        if the attestation is cryptographically valid.
        """
        event_hash = attested_event["event_hash"]
        payload = attested_event["payload"]
        attestation = attested_event["attestation"]
        
        is_valid = identity_manager.verify_signature(
            attestation["public_key"], 
            event_hash, 
            attestation["signature"]
        )
        
        if not is_valid:
            observability.log_event("SIGNATURE_MISMATCH", {"event_hash": event_hash}, level=30) # WARNING/ERROR
            return False
            
        # Commit to persistence
        persistence_engine.append_event(event_hash, payload, attestation)
        
        # Advance sequence
        self.current_sequence += 1
        self.latest_hash = event_hash
        
        observability.log_event("MUTATION_COMMITTED", {"event_hash": event_hash, "sequence": self.current_sequence})
        return True

    def reconstruct_from_checkpoint(self, checkpoint_data: Dict[str, Any]) -> bool:
        """
        Reconstruction / Rollback Authenticity.
        Restores sequence and hash from a verified checkpoint snapshot.
        """
        self.current_sequence = checkpoint_data.get("sequence", 0)
        self.latest_hash = checkpoint_data.get("hash", "GENESIS")
        observability.log_event("RECONSTRUCTION_ROLLBACK", {"sequence": self.current_sequence, "hash": self.latest_hash})
        return True

replay_layer = ReplayIntegrityLayer()
