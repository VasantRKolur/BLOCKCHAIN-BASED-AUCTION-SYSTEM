import hashlib
import json
import time


class Block:
    def __init__(self, index, timestamp, data, previous_hash, nonce=0):
        self.index = index
        self.timestamp = timestamp
        self.data = data
        self.previous_hash = previous_hash
        self.nonce = nonce
        self.hash = self.compute_hash()

    def compute_hash(self):
        block_string = json.dumps(
            {
                "index": self.index,
                "timestamp": self.timestamp,
                "data": self.data,
                "previous_hash": self.previous_hash,
                "nonce": self.nonce,
            },
            sort_keys=True,
        ).encode()
        return hashlib.sha256(block_string).hexdigest()


class Blockchain:
    def __init__(self, difficulty=2):
        self.chain = []
        self.difficulty = difficulty
        self.create_genesis_block()

    def create_genesis_block(self):
        genesis_block = Block(0, time.time(), {"message": "Genesis Block"}, "0")
        genesis_block.hash = self.proof_of_work(genesis_block)
        self.chain.append(genesis_block)

    def latest_block(self):
        return self.chain[-1]

    def add_block(self, data):
        previous_block = self.latest_block()
        new_block = Block(
            index=previous_block.index + 1,
            timestamp=time.time(),
            data=data,
            previous_hash=previous_block.hash,
        )
        new_block.hash = self.proof_of_work(new_block)
        self.chain.append(new_block)
        return new_block

    def proof_of_work(self, block):
        block.nonce = 0
        computed_hash = block.compute_hash()
        while not computed_hash.startswith("0" * self.difficulty):
            block.nonce += 1
            computed_hash = block.compute_hash()
        return computed_hash

    def is_valid_chain(self):
        for i in range(1, len(self.chain)):
            curr = self.chain[i]
            prev = self.chain[i - 1]

            if curr.hash != curr.compute_hash():
                print(f"Block {i} hash mismatch")
                return False
            if curr.previous_hash != prev.hash:
                print(f"Block {i} previous hash mismatch")
                return False
        return True


class AuctionSystem:
    def __init__(self):
        self.blockchain = Blockchain(
            difficulty=2
        )  # Increased difficulty for better security
        self.auctions = {}

    def create_auction(self, auction_id, item_name, creator):
        if auction_id in self.auctions:
            return False, f"Auction ID '{auction_id}' already exists."

        self.auctions[auction_id] = {
            "item": item_name,
            "creator": creator,
            "bids": [],
            "status": "open",
        }

        data = {
            "type": "create_auction",
            "auction_id": auction_id,
            "item": item_name,
            "creator": creator,
            "status": "open",
        }
        self.blockchain.add_block(data)
        return True, f"Auction '{auction_id}' for '{item_name}' created by {creator}."

    def place_bid(self, auction_id, bidder, amount):
        if auction_id not in self.auctions:
            return False, f"Auction ID '{auction_id}' not found."
        if self.auctions[auction_id]["status"] != "open":
            return False, f"Auction '{auction_id}' is closed."

        try:
            amount = float(amount)
            if amount <= 0:
                return False, "Bid amount must be positive."
        except ValueError:
            return False, "Invalid bid amount. Please enter a number."

        self.auctions[auction_id]["bids"].append(
            {"bidder": bidder, "amount": amount, "timestamp": time.time()}
        )

        data = {
            "type": "bid",
            "auction_id": auction_id,
            "bidder": bidder,
            "amount": amount,
            "timestamp": time.time(),
        }
        self.blockchain.add_block(data)
        return True, f"Bid of {amount} placed by {bidder} on auction '{auction_id}'."

    def get_highest_bid(self, auction_id):
        if auction_id not in self.auctions:
            return False, f"Auction ID '{auction_id}' not found."

        bids = self.auctions[auction_id]["bids"]
        if not bids:
            return False, f"No bids for auction '{auction_id}'."

        highest = max(bids, key=lambda b: b["amount"])
        return (
            True,
            f"Highest bid for '{auction_id}' is {highest['amount']} by {highest['bidder']}.",
        )

    def close_auction(self, auction_id):
        if auction_id not in self.auctions:
            return False, f"Auction ID '{auction_id}' not found."

        self.auctions[auction_id]["status"] = "closed"
        data = {"type": "close_auction", "auction_id": auction_id, "status": "closed"}
        self.blockchain.add_block(data)
        return True, f"Auction '{auction_id}' has been closed."

    def show_blockchain(self):
        for i, block in enumerate(self.blockchain.chain):
            print(f"\nBlock {i}:")
            print(f"Timestamp: {time.ctime(block.timestamp)}")
            print(f"Data: {json.dumps(block.data, indent=2)}")
            print(f"Hash: {block.hash}")
            print(f"Previous Hash: {block.previous_hash}")
            print(f"Nonce: {block.nonce}")
        print(f"\nBlockchain valid: {self.blockchain.is_valid_chain()}")

    def list_auctions(self):
        if not self.auctions:
            return False, "No auctions available."

        result = []
        for auction_id, details in self.auctions.items():
            status = details["status"]
            highest_bid = max(
                (bid["amount"] for bid in details["bids"]), default="No bids"
            )
            result.append(
                f"{auction_id}: {details['item']} (by {details['creator']}) - "
                f"Status: {status}, Highest bid: {highest_bid}"
            )
        return True, "\n".join(result)


def main():
    system = AuctionSystem()

    while True:
        print("\n===== Blockchain Auction System =====")
        print("1. Create new auction")
        print("2. Place a bid")
        print("3. Check highest bid")
        print("4. Close auction")
        print("5. List all auctions")
        print("6. View blockchain")
        print("7. Exit")

        choice = input("Enter choice (1-7): ").strip()

        if choice == "1":
            print("\n--- Create Auction ---")
            auction_id = input("Enter auction ID: ").strip()
            item_name = input("Enter item name: ").strip()
            creator = input("Enter creator name: ").strip()

            success, message = system.create_auction(auction_id, item_name, creator)
            print(message)

        elif choice == "2":
            print("\n--- Place Bid ---")
            auction_id = input("Enter auction ID: ").strip()
            bidder = input("Enter bidder name: ").strip()
            amount = input("Enter bid amount: ").strip()

            success, message = system.place_bid(auction_id, bidder, amount)
            print(message)

        elif choice == "3":
            print("\n--- Highest Bid ---")
            auction_id = input("Enter auction ID: ").strip()

            success, message = system.get_highest_bid(auction_id)
            print(message)

        elif choice == "4":
            print("\n--- Close Auction ---")
            auction_id = input("Enter auction ID: ").strip()

            success, message = system.close_auction(auction_id)
            print(message)

        elif choice == "5":
            print("\n--- All Auctions ---")
            success, message = system.list_auctions()
            print(message)

        elif choice == "6":
            print("\n--- Blockchain ---")
            system.show_blockchain()

        elif choice == "7":
            print("Exiting system...")
            break

        else:
            print("Invalid choice. Please try again.")

        input("\nPress Enter to continue...")


if __name__ == "__main__":
    main()
