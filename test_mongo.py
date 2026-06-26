from src.db.mongodb_client import mongo_client

# Check counts
print("=== Collection counts ===")
for col in ["reviews", "seller_profiles", "product_specs"]:
    count = mongo_client.get_collection(col).count_documents({})
    print(f"  {col}: {count}")

# Sample review
print()
print("=== Sample review ===")
review = mongo_client.get_collection("reviews").find_one({"product_id": "P001"})
print("  Product:", review["product_id"])
print("  User:", review["user_name"])
print("  Rating:", review["rating"])
print("  Comment:", review["comment"])

# Sample seller profile
print()
print("=== Sample seller profile ===")
profile = mongo_client.get_collection("seller_profiles").find_one({"seller_id": "S001"})
print("  Name:", profile["name"])
print("  Bio:", profile["bio"])
print("  Instagram:", profile["social"]["instagram"])