import uuid
from datetime import datetime
from block import Block


class Blockchain:
    """
    Blockchain class for PharmaChain.

    Responsibilities:
    - Create genesis block
    - Register medicines
    - Update supply chain stages
    - Return medicine history
    - Detect fake medicines
    - Validate chain integrity
    - Check medicine expiry status
    - Convert blockchain to/from dictionary format
    """

    def __init__(self):
        self.chain = [self.create_genesis_block()]

    def create_genesis_block(self):
        """
        Creates the first block in the blockchain.

        Output:
        - Genesis block
        """
        return Block(0, {"type": "GENESIS", "message": "Genesis Block"}, "0000")

    def get_latest_block(self):
        """
        Returns the latest block in the chain.
        """
        return self.chain[-1]

    def add_block(self, data):
        """
        Adds a new block to the chain.

        Input:
        - data: dictionary containing block data

        Output:
        - Newly created Block object
        """
        new_block = Block(
            index=len(self.chain),
            data=data,
            previous_hash=self.get_latest_block().hash
        )
        self.chain.append(new_block)
        return new_block

    def generate_medicine_id(self):
        """
        Generates a unique medicine ID.

        Output:
        - String in MED-XXXXXXXX format
        """
        return "MED-" + str(uuid.uuid4())[:8].upper()

    def medicine_exists(self, medicine_id):
        """
        Checks if medicine ID exists anywhere in the blockchain.

        Input:
        - medicine_id: medicine ID to search

        Output:
        - True if found, otherwise False
        """
        for block in self.chain:
            if isinstance(block.data, dict) and block.data.get("medicine_id") == medicine_id:
                return True
        return False

    def register_medicine(self, name, batch, mfg_date, expiry, manufacturer):
        """
        Registers a new medicine in the blockchain.

        Inputs:
        - name
        - batch
        - mfg_date
        - expiry
        - manufacturer

        Output:
        - Dictionary with success message, medicine_id, block_index
        """
        medicine_id = self.generate_medicine_id()

        data = {
            "type":         "REGISTRATION",
            "medicine_id":  medicine_id,
            "name":         name,
            "batch":        batch,
            "mfg_date":     mfg_date,
            "expiry":       expiry,
            "manufacturer": manufacturer
        }

        block = self.add_block(data)

        print(f"\n🏥 Medicine Registered Successfully!")
        print(f"🆔 Medicine ID   : {medicine_id}")
        print(f"🧱 Block Added   : #{block.index}")

        return {
            "success":     True,
            "message":     "Medicine registered successfully",
            "medicine_id": medicine_id,
            "block_index": block.index
        }

    def update_supply_chain(self, medicine_id, stage, location, handler):
        """
        Adds a supply chain update block for an existing medicine.

        Inputs:
        - medicine_id
        - stage
        - location
        - handler

        Output:
        - Dictionary with success/failure details
        """
        if not self.medicine_exists(medicine_id):
            print(f"\n🚨 Cannot update! Medicine ID '{medicine_id}' not found.")
            return {
                "success": False,
                "message": f"Medicine ID '{medicine_id}' not found"
            }

        data = {
            "type":        "SUPPLY_UPDATE",
            "medicine_id": medicine_id,
            "stage":       stage,
            "location":    location,
            "handler":     handler
        }

        block = self.add_block(data)

        print(f"\n🚚 Supply Chain Updated!")
        print(f"🆔 Medicine ID   : {medicine_id}")
        print(f"📍 Stage         : {stage}")
        print(f"📌 Location      : {location}")
        print(f"👤 Handler       : {handler}")
        print(f"🧱 Block Added   : #{block.index}")

        return {
            "success":     True,
            "message":     f"Supply chain updated: {stage} at {location}",
            "block_index": block.index
        }

    def get_medicine_history(self, medicine_id):
        """
        Returns all blocks related to one medicine ID.

        Input:
        - medicine_id

        Output:
        - List of Block objects
        """
        history = []

        for block in self.chain:
            if isinstance(block.data, dict):
                if block.data.get("medicine_id") == medicine_id:
                    history.append(block)

        return history

    def detect_fake(self, medicine_id):
        """
        Checks whether a medicine ID is fake.

        Input:
        - medicine_id

        Output:
        - Dictionary showing fake/genuine result
        """
        history = self.get_medicine_history(medicine_id)

        if not history:
            print(f"\n🚨 FAKE MEDICINE ALERT!")
            print(f"❌ ID '{medicine_id}' not found in blockchain.")
            return {
                "success": False,
                "fake":    True,
                "message": f"FAKE MEDICINE ALERT! ID '{medicine_id}' not found in blockchain."
            }

        print(f"\n✅ Medicine ID '{medicine_id}' is GENUINE.")
        return {
            "success": True,
            "fake":    False,
            "message": "Medicine is genuine"
        }

    def verify_medicine(self, medicine_id):
        """
        Verifies a medicine and returns its full journey.

        Input:
        - medicine_id

        Output:
        - Dictionary with message and history
        """
        history = self.get_medicine_history(medicine_id)

        if not history:
            print(f"\n🚨 FAKE MEDICINE ALERT!")
            print(f"❌ ID '{medicine_id}' not found in blockchain.")
            return {
                "success": False,
                "message": f"FAKE MEDICINE ALERT! ID '{medicine_id}' not found in blockchain.",
                "history": []
            }

        print(f"\n✅ GENUINE MEDICINE — Full Journey for {medicine_id}")
        print("-" * 60)

        readable_history = []

        for block in history:
            d = block.data

            if d["type"] == "REGISTRATION":
                print(f"🏭 Manufacturer : {d['manufacturer']}")
                print(f"💊 Name         : {d['name']}")
                print(f"📦 Batch        : {d['batch']}")
                print(f"📅 MFG Date     : {d['mfg_date']}")
                print(f"⌛ Expiry       : {d['expiry']}")
                print("-" * 60)

            elif d["type"] == "SUPPLY_UPDATE":
                print(f"🚚 {d['stage']} : {d['handler']} at {d['location']}")
                print("-" * 60)

            readable_history.append(block.to_dict())

        return {
            "success": True,
            "message": "Medicine is genuine",
            "history": readable_history
        }

    def check_expiry(self, medicine_id):
        """
        Checks expiry status of a registered medicine.

        Input:
        - medicine_id

        Output:
        - Dictionary with expiry status, days remaining, and message
          status values: EXPIRED / EXPIRING_SOON / VALID / UNKNOWN
        """
        for block in self.chain:
            if isinstance(block.data, dict):
                if (block.data.get("medicine_id") == medicine_id and
                        block.data.get("type") == "REGISTRATION"):

                    expiry_str = block.data.get("expiry", "")

                    # No expiry date recorded
                    if not expiry_str or expiry_str == "N/A":
                        return {
                            "status":  "UNKNOWN",
                            "message": "No expiry date recorded for this medicine"
                        }

                    try:
                        expiry_date = datetime.strptime(expiry_str, "%Y-%m-%d")
                        today       = datetime.today()
                        days_left   = (expiry_date - today).days

                        if days_left < 0:
                            # Already expired
                            print(f"\n🚨 EXPIRED: {medicine_id} expired {abs(days_left)} days ago!")
                            return {
                                "status":    "EXPIRED",
                                "days_left": abs(days_left),
                                "message":   f"This medicine EXPIRED {abs(days_left)} days ago!",
                                "expiry":    expiry_str
                            }

                        elif days_left <= 30:
                            # Expiring within 30 days
                            print(f"\n⚠️ EXPIRING SOON: {medicine_id} expires in {days_left} days!")
                            return {
                                "status":    "EXPIRING_SOON",
                                "days_left": days_left,
                                "message":   f"Expiring in {days_left} days! Use before {expiry_str}",
                                "expiry":    expiry_str
                            }

                        else:
                            # Perfectly valid
                            print(f"\n✅ VALID: {medicine_id} valid for {days_left} more days.")
                            return {
                                "status":    "VALID",
                                "days_left": days_left,
                                "message":   f"Valid for {days_left} more days (Expires: {expiry_str})",
                                "expiry":    expiry_str
                            }

                    except ValueError:
                        return {
                            "status":  "UNKNOWN",
                            "message": "Invalid date format in blockchain record"
                        }

        # Medicine ID not found
        return {
            "status":  "UNKNOWN",
            "message": "Medicine not found in blockchain"
        }

    def is_chain_valid(self):
        """
        Checks if blockchain is untampered and properly linked.

        Output:
        - True if valid, False otherwise
        """
        for i in range(1, len(self.chain)):
            current  = self.chain[i]
            previous = self.chain[i - 1]

            if current.hash != current.calculate_hash():
                print(f"\n❌ Block {i} has been TAMPERED!")
                return False

            if current.previous_hash != previous.hash:
                print(f"\n❌ Chain BROKEN at Block {i}!")
                return False

        print("\n✅ Blockchain is VALID and INTACT!")
        return True

    def to_dict(self):
        """
        Converts full blockchain into list of dictionaries.

        Output:
        - List of block dictionaries
        """
        return [block.to_dict() for block in self.chain]

    @classmethod
    def from_dict(cls, chain_data):
        """
        Recreates Blockchain object from saved list of block dictionaries.

        Input:
        - chain_data: list of block dictionaries

        Output:
        - Rebuilt Blockchain object
        """
        blockchain = cls()
        blockchain.chain = [Block.from_dict(block) for block in chain_data]
        return blockchain

    def display_chain(self):
        """
        Displays complete blockchain in terminal.
        """
        print("\n" + "=" * 70)
        print("⛓️  COMPLETE BLOCKCHAIN")
        print("=" * 70)

        for block in self.chain:
            block.display()


# ── TEST ──────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    bc = Blockchain()

    print("\n" + "=" * 70)
    print("🚀 PHARMACHAIN BLOCKCHAIN TEST")
    print("=" * 70)

    # Register with a past expiry to test expiry check
    reg = bc.register_medicine(
        "Paracetamol",
        "B001",
        "2024-01-01",
        "2024-06-01",   # ← already expired
        "Sun Pharma"
    )
    medicine_id = reg["medicine_id"]

    bc.update_supply_chain(medicine_id, "DISTRIBUTOR", "Delhi", "ABC Distributor")
    bc.update_supply_chain(medicine_id, "PHARMACY", "Pune", "MedPlus")

    print("\n====== VERIFY MEDICINE ======")
    bc.verify_medicine(medicine_id)

    print("\n====== EXPIRY CHECK — EXPIRED ======")
    print(bc.check_expiry(medicine_id))

    # Register with expiry soon
    reg2 = bc.register_medicine(
        "Ibuprofen", "B002",
        "2026-01-01",
        "2026-05-01",   # ← expiring soon
        "CitiPharma"
    )
    print("\n====== EXPIRY CHECK — EXPIRING SOON ======")
    print(bc.check_expiry(reg2["medicine_id"]))

    # Register with valid expiry
    reg3 = bc.register_medicine(
        "Amoxicillin", "B003",
        "2026-01-01",
        "2028-12-31",   # ← valid
        "MediLabs"
    )
    print("\n====== EXPIRY CHECK — VALID ======")
    print(bc.check_expiry(reg3["medicine_id"]))

    print("\n====== FAKE CHECK ======")
    bc.verify_medicine("MED-FAKE123")

    print("\n====== INTEGRITY CHECK ======")
    print("Valid Blockchain?", bc.is_chain_valid())

    print("\n====== TAMPERING TEST ======")
    bc.chain[1].data["name"] = "Hacked Medicine"
    print("Valid Blockchain?", bc.is_chain_valid())