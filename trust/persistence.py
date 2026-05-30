import json
import os
import hashlib
from typing import Dict, Any, List

class PersistenceEngine:
    def __init__(self, storage_dir: str = "./storage"):
        self.storage_dir = storage_dir
        if not os.path.exists(self.storage_dir):
            os.makedirs(self.storage_dir)
            
        self.append_log_path = os.path.join(self.storage_dir, "event_append.log")
        self.checkpoint_dir = os.path.join(self.storage_dir, "checkpoints")
        if not os.path.exists(self.checkpoint_dir):
            os.makedirs(self.checkpoint_dir)

    def append_event(self, event_hash: str, payload: Dict[str, Any], signature_attestation: Dict[str, Any]):
        """Persistent append strategy: append-only event log."""
        record = {
            "event_hash": event_hash,
            "payload": payload,
            "attestation": signature_attestation
        }
        with open(self.append_log_path, 'a') as f:
            f.write(json.dumps(record) + "\n")

    def create_checkpoint_snapshot(self, sequence_number: int, state_snapshot: Dict[str, Any]) -> str:
        """
        Creates a checkpoint snapshot to bound rollback recovery.
        GENESIS-only rollback is unsafe at scale because recalculating civilization-scale 
        event streams from zero is O(N) where N grows infinitely, leading to unacceptable 
        recovery latency and vulnerability to deep-history corruption vectors. Checkpoints 
        provide O(k) recovery where k is events since last checkpoint.
        """
        checkpoint_hash = hashlib.sha256(json.dumps(state_snapshot, sort_keys=True).encode()).hexdigest()
        checkpoint_file = os.path.join(self.checkpoint_dir, f"checkpoint_{sequence_number}_{checkpoint_hash}.json")
        
        checkpoint_data = {
            "sequence": sequence_number,
            "hash": checkpoint_hash,
            "state": state_snapshot
        }
        
        with open(checkpoint_file, 'w') as f:
            json.dump(checkpoint_data, f, indent=2)
            
        return checkpoint_hash

    def load_latest_checkpoint(self) -> Dict[str, Any]:
        """Bounded rollback recovery starts here."""
        checkpoints = os.listdir(self.checkpoint_dir)
        if not checkpoints:
            return {"sequence": 0, "state": {}}
            
        # Sort by sequence number (embedded in filename: checkpoint_{seq}_{hash}.json)
        def get_seq(filename):
            try:
                return int(filename.split('_')[1])
            except:
                return 0
                
        latest_file = sorted(checkpoints, key=get_seq)[-1]
        with open(os.path.join(self.checkpoint_dir, latest_file), 'r') as f:
            return json.load(f)

    def read_events_since(self, target_hash: str = None) -> List[Dict[str, Any]]:
        """Lineage continuity persistence retrieval."""
        if not os.path.exists(self.append_log_path):
            return []
            
        events = []
        found_target = target_hash is None
        
        with open(self.append_log_path, 'r') as f:
            for line in f:
                record = json.loads(line)
                if found_target:
                    events.append(record)
                elif record["event_hash"] == target_hash:
                    found_target = True
                    
        return events

persistence_engine = PersistenceEngine(storage_dir="c:/Users/Admin/Desktop/uniguru20/storage")
