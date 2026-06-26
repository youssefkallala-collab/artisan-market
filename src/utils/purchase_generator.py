"""Generate random purchase history."""

import random
from datetime import datetime, timedelta
import pandas as pd

from src.utils.data_parser import DataParser
from src.config import DATA_DIR


class PurchaseGenerator:
    def __init__(self):
        self.parser = DataParser()
        self.users = self.parser.parse_users()
        self.products = self.parser.parse_products()

    def _find_matching_products(self, interests: list) -> list:
        """Find products whose tags match user interests."""
        matched = []
        for _, product in self.products.iterrows():
            tags = [t.strip() for t in product["tags"]]
            if any(interest.strip() in tags for interest in interests):
                matched.append(product["id"])
        return matched if matched else list(self.products["id"])

    def _random_date_after(self, join_date: datetime) -> str:
        """Generate a random date between join_date and today."""
        today = datetime.now()
        delta = (today - join_date).days
        random_days = random.randint(1, max(delta, 1))
        return (join_date + timedelta(days=random_days)).strftime("%Y-%m-%d")

    def generate_purchases(self, num_purchases: int = 75) -> pd.DataFrame:
        """Generate random purchases based on user interests."""
        purchases = []

        for _ in range(num_purchases):
            user = self.users.sample(1).iloc[0]
            matching = self._find_matching_products(user["interests"])
            product_id = random.choice(matching)
            quantity = random.randint(1, 5)
            date = self._random_date_after(user["join_date"])

            purchases.append({
                "user_id": user["id"],
                "product_id": product_id,
                "quantity": quantity,
                "date": date,
            })

        return pd.DataFrame(purchases)

    def save_purchases(self, purchases: pd.DataFrame, filename: str = "purchases.csv"):
        """Save generated purchases to CSV."""
        path = DATA_DIR / filename
        purchases.to_csv(path, index=False)
        print(f"Saved {len(purchases)} purchases to {path}")


if __name__ == "__main__":
    generator = PurchaseGenerator()
    purchases = generator.generate_purchases()
    generator.save_purchases(purchases)
    print(f"Generated {len(purchases)} purchases")