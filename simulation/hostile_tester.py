from runtime.execution_spine import execution_spine
from trust.crypto_identity import NodeIdentity, identity_manager
from runtime.observability import observability
import json

def run_hostile_simulations():
    print("--- STARTING HOSTILE RUNTIME VALIDATION ---")
    
    # Setup
    genesis_node = identity_manager.genesis_node
    
    # 1. Valid Execution (Baseline)
    print("\n[TEST] Baseline Valid Execution")
    success = execution_spine.process_mutation({"key": "core_identity", "value": "uuid"}, genesis_node)
    print(f"Result: {'SUCCESS' if success else 'FAILED'}")

    # 2. Unauthorized Mutation Attempt (Low Trust Weight)
    print("\n[TEST] Unauthorized Mutation (Low Authority Pressure)")
    unknown_node = NodeIdentity()
    # It won't have genesis authority, so weight=0.5. Downstream threshold is 0.7. Should gate.
    success = execution_spine.process_mutation({"key": "trust_level", "value": 0.99}, unknown_node)
    print(f"Result (Expected FAILED due to trust gate): {'SUCCESS' if success else 'FAILED'}")

    # 3. Signature Mismatch & Forged Node
    print("\n[TEST] Forged Node / Signature Mismatch")
    forged_node = NodeIdentity()
    identity_manager.register_node(forged_node.public_key, forged_node.node_id)
    # Manually tamper with signature generation to simulate forgery
    original_sign = forged_node.sign
    forged_node.sign = lambda p: "forged_invalid_signature_123456789"
    success = execution_spine.process_mutation({"key": "core_identity", "value": "string"}, forged_node)
    print(f"Result (Expected FAILED due to signature mismatch): {'SUCCESS' if success else 'FAILED'}")
    forged_node.sign = original_sign # restore

    # 4. Ontology Violation (Malicious Payload)
    print("\n[TEST] Ontology Violation")
    success = execution_spine.process_mutation({"key": "mutation_type", "value": "DESTROY_SYSTEM"}, genesis_node)
    print(f"Result (Expected FAILED due to ontology bounds): {'SUCCESS' if success else 'FAILED'}")

    # 5. Contradiction Escalation
    print("\n[TEST] Contradiction Escalation")
    # core_identity is currently "uuid". Try to change it to "string".
    success = execution_spine.process_mutation({"key": "core_identity", "value": "string"}, genesis_node)
    print(f"Result (Expected FAILED due to contradiction arbitration): {'SUCCESS' if success else 'FAILED'}")
    
    print("\n--- HOSTILE VALIDATION COMPLETE ---")
    
    # Dump metrics to prove observability
    print("\n[OBSERVABILITY DUMP]")
    for evt in observability.dump_metrics():
        print(f"[{evt['type']}] {json.dumps(evt['details'])}")

if __name__ == "__main__":
    run_hostile_simulations()
