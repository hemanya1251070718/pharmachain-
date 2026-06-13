import hashlib
import json
from datetime import datetime


class Block:
    """
    Block class for PharmaChain blockchain.

    Inputs:
    - index: position of block in the chain
    - data: medicine/supply-chain data stored in this block
    - previous_hash: hash of the previous block

    Output:
    - Creates a block object with its own SHA-256 hash
    """

    def __init__(self, index, data, previous_hash, timestamp=None, hash_value=None):
        self.index = index
        self.timestamp = timestamp if timestamp else datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.data = data
        self.previous_hash = previous_hash
        self.hash = hash_value if hash_value else self.calculate_hash()

    def calculate_hash(self):
        """
        Calculates SHA-256 hash of the block contents.

        Output:
        - Returns unique hash string
        """
        block_string = json.dumps(
            {
                "index": self.index,
                "timestamp": self.timestamp,
                "data": self.data,
                "previous_hash": self.previous_hash,
            },
            sort_keys=True
        )
        return hashlib.sha256(block_string.encode()).hexdigest()

    def to_dict(self):
        """
        Converts block object to dictionary for JSON storage.

        Output:
        - Dictionary version of this block
        """
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "data": self.data,
            "previous_hash": self.previous_hash,
            "hash": self.hash
        }

    @classmethod
    def from_dict(cls, block_data):
        """
        Recreates a Block object from saved dictionary data.

        Input:
        - block_data: dictionary loaded from JSON file

        Output:
        - Returns Block object
        """
        return cls(
            index=block_data["index"],
            data=block_data["data"],
            previous_hash=block_data["previous_hash"],
            timestamp=block_data["timestamp"],
            hash_value=block_data["hash"]
        )

    def display(self):
        """
        Displays one block in a readable terminal format.
        """
        print("\n" + "=" * 60)
        print(f"🧱 BLOCK #{self.index}")
        print("=" * 60)
        print(f"🕒 Timestamp     : {self.timestamp}")
        print(f"📦 Data          : {self.data}")
        print(f"🔗 Previous Hash : {self.previous_hash}")
        print(f"🔐 Hash          : {self.hash}")