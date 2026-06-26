"""Load document data into MongoDB."""

import random
from datetime import datetime, timedelta

import pandas as pd

from src.db.mongodb_client import mongo_client
from src.utils.data_parser import DataParser
from src.config import DATA_DIR


REVIEW_COMMENTS = [
    "Absolutely love this! Exceeded my expectations.",
    "Beautiful craftsmanship, will definitely buy again.",
    "Great quality for the price. Very happy with my purchase.",
    "Arrived quickly and exactly as described.",
    "Handmade quality really shows. Unique and special.",
    "Perfect gift. The recipient was thrilled.",
    "Solid construction and beautiful design.",
    "Good product but shipping took a while.",
    "Exactly what I was looking for. Highly recommend.",
    "Well made and looks even better in person.",
]

SPECS_TEMPLATES = {
    "wood": {"material": "Natural wood", "finish": "Food-safe oil", "care": "Hand wash only"},
    "ceramic": {"material": "Stoneware ceramic", "finish": "Lead-free glaze", "care": "Dishwasher safe"},
    "wool": {"material": "Merino wool", "finish": "Natural", "care": "Hand wash cold"},
    "leather": {"material": "Full-grain leather", "finish": "Beeswax conditioner", "care": "Wipe clean"},
    "silver": {"material": "Sterling silver 925", "finish": "Polished", "care": "Store in dry place"},
    "cotton": {"material": "100% cotton", "finish": "Natural dye", "care": "Machine wash cold"},
}


class DocumentLoader:
    def __init__(self):
        self.parser = DataParser()
        self.products = self.parser.parse_products()
        self.users = self.parser.parse_users()
        self.sellers = self.parser.parse_sellers()

    def load_reviews(self):
        """Generate and load product reviews into MongoDB."""
        collection = mongo_client.get_collection("reviews")
        collection.drop()

        reviews = []
        for _, product in self.products.iterrows():
            num_reviews = random.randint(2, 6)
            sampled_users = self.users.sample(num_reviews)

            for _, user in sampled_users.iterrows():
                rating = round(random.uniform(3.5, 5.0), 1)
                date = datetime.now() - timedelta(days=random.randint(1, 365))
                reviews.append({
                    "product_id": product["id"],
                    "user_id": user["id"],
                    "user_name": user["name"],
                    "rating": rating,
                    "comment": random.choice(REVIEW_COMMENTS),
                    "date": date,
                    "verified_purchase": random.choice([True, False]),
                })

        collection.insert_many(reviews)
        print(f"Loaded {len(reviews)} reviews")

    def load_seller_profiles(self):
        """Generate and load seller profiles into MongoDB."""
        collection = mongo_client.get_collection("seller_profiles")
        collection.drop()

        profiles = []
        for _, seller in self.sellers.iterrows():
            seller_products = self.products[self.products["seller_id"] == seller["id"]]
            profiles.append({
                "seller_id": seller["id"],
                "name": seller["name"],
                "specialty": seller["specialty"],
                "rating": seller["rating"],
                "joined": seller["joined"].isoformat(),
                "bio": f"Welcome to {seller['name']}! We specialize in {seller['specialty'].lower()}.",
                "total_products": len(seller_products),
                "social": {
                    "instagram": f"@{seller['name'].lower().replace(' ', '_')}",
                    "etsy": f"etsy.com/shop/{seller['name'].replace(' ', '')}",
                },
                "shipping": {
                    "processing_days": random.randint(1, 5),
                    "ships_from": "United States",
                    "international": random.choice([True, False]),
                },
            })

        collection.insert_many(profiles)
        print(f"Loaded {len(profiles)} seller profiles")

    def load_product_specs(self):
        """Generate and load product specs into MongoDB."""
        collection = mongo_client.get_collection("product_specs")
        collection.drop()

        specs = []
        for _, product in self.products.iterrows():
            tags = product["tags"]
            matched_spec = next(
                (SPECS_TEMPLATES[t] for t in tags if t in SPECS_TEMPLATES),
                {"material": "Mixed materials", "finish": "Natural", "care": "See description"}
            )
            specs.append({
                "product_id": product["id"],
                "name": product["name"],
                "dimensions": {
                    "width": round(random.uniform(5, 30), 1),
                    "height": round(random.uniform(5, 30), 1),
                    "depth": round(random.uniform(1, 15), 1),
                    "unit": "cm",
                },
                "weight": {"value": round(random.uniform(0.1, 2.5), 2), "unit": "kg"},
                **matched_spec,
                "tags": tags,
                "in_stock": product["stock"] > 0,
            })

        collection.insert_many(specs)
        print(f"Loaded {len(specs)} product specs")

    def load_all(self):
        """Load all document data into MongoDB."""
        print("Creating indexes...")
        mongo_client.create_indexes()

        print("Loading reviews...")
        self.load_reviews()

        print("Loading seller profiles...")
        self.load_seller_profiles()

        print("Loading product specs...")
        self.load_product_specs()

        print("MongoDB loading complete!")


if __name__ == "__main__":
    loader = DocumentLoader()
    loader.load_all()