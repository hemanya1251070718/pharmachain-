# storage.py
# Member 5 will USE this file
# Member 4 BUILDS this file
# Purpose: Save and load blockchain to/from JSON file

import json
import os
from blockchain import Blockchain

STORAGE_FILE = "blockchain.json"

def save_blockchain(bc):
    """
    Saves blockchain to blockchain.json file.

    Input:
    - bc: Blockchain object

    Output:
    - Saves file and prints confirmation
    """
    with open(STORAGE_FILE, "w") as f:
        json.dump(bc.to_dict(), f, indent=4)
    print(f"💾 Blockchain saved to {STORAGE_FILE}")

def load_blockchain():
    """
    Loads blockchain from blockchain.json file.
    If file doesn't exist, returns a fresh blockchain.

    Output:
    - Returns Blockchain object
    """
    if not os.path.exists(STORAGE_FILE):
        print("📂 No saved blockchain found. Starting fresh.")
        return Blockchain()

    with open(STORAGE_FILE, "r") as f:
        chain_data = json.load(f)

    bc = Blockchain.from_dict(chain_data)
    print(f"📂 Blockchain loaded! {len(bc.chain)} blocks found.")
    return bc


# TEST — simulates app restart

def get_blockchain_stats(bc):
    total = len(bc.chain) - 1  # exclude genesis
    registrations = sum(
        1 for b in bc.chain
        if isinstance(b.data, dict) and b.data.get("type") == "REGISTRATION"
    )
    updates = sum(
        1 for b in bc.chain
        if isinstance(b.data, dict) and b.data.get("type") == "SUPPLY_UPDATE"
    )
    return {
        "total_medicines": registrations,
        "total_updates": updates,
        "total_blocks": len(bc.chain)
    }
if __name__ == "__main__":

    print("\n🔵 STEP 1 — Register medicine and save")
    bc = Blockchain()
    result = bc.register_medicine(
        "Paracetamol", "B001",
        "2026-04-01", "2028-04-01",
        "Sun Pharma"
    )
    med_id = result["medicine_id"]
    bc.update_supply_chain(med_id, "DISTRIBUTOR", "Delhi", "ABC Dist")
    save_blockchain(bc)

    print("\n🔴 STEP 2 — Simulate app restart (load from file)")
    bc2 = load_blockchain()

    print("\n🟢 STEP 3 — Verify medicine still exists after reload")
    bc2.verify_medicine(med_id)

    print("\n🟢 STEP 4 — Integrity check after reload")
    bc2.is_chain_valid()