"""ArtisanMarket - Live Demo Script"""

import time
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.rule import Rule
import os
import warnings
os.environ["TRANSFORMERS_VERBOSITY"] = "error"
warnings.filterwarnings("ignore")
console = Console()

def pause(seconds=1.5):
    time.sleep(seconds)

def section(title):
    console.print()
    console.print(Rule(f"[bold cyan]{title}[/bold cyan]"))
    console.print()
    pause()

# ─────────────────────────────────────────────
# 1. INTRO
# ─────────────────────────────────────────────
console.print(Panel.fit(
    "[bold green]ArtisanMarket[/bold green] — Polyglot Persistence Demo\n"
    "[dim]PostgreSQL · MongoDB · Redis · Neo4j · pgvector[/dim]",
    border_style="green"
))
pause(2)

# ─────────────────────────────────────────────
# 2. POSTGRESQL
# ─────────────────────────────────────────────
section("1 · PostgreSQL — Relational Data")

from src.db.postgres_client import db

with db.get_cursor() as cursor:
    cursor.execute("SELECT COUNT(*) AS total FROM products")
    total = cursor.fetchone()["total"]
    console.print(f"[green]✔[/green] Products in database: [bold]{total}[/bold]")

    cursor.execute("""
        SELECT p.id, p.name, p.price, s.name AS seller
        FROM products p
        JOIN sellers s ON p.seller_id = s.id
        WHERE p.category = 'Jewelry'
        LIMIT 5
    """)
    rows = cursor.fetchall()

table = Table(title="Jewelry Products (PostgreSQL)", border_style="blue")
table.add_column("ID", style="dim")
table.add_column("Name")
table.add_column("Price", justify="right", style="green")
table.add_column("Seller", style="cyan")
for row in rows:
    table.add_row(row["id"], row["name"], f"${row['price']}", row["seller"])
console.print(table)
pause(2)

# ─────────────────────────────────────────────
# 3. SEMANTIC SEARCH + REDIS CACHE
# ─────────────────────────────────────────────
section("2 · Semantic Search (pgvector) + Redis Cache")

from src.services.search_service import search_service

queries = ["cozy winter accessories", "natural beauty products"]
for query in queries:
    console.print(f"[bold yellow]Search:[/bold yellow] '{query}'")
    start = time.time()
    results = search_service.semantic_search(query, limit=3)
    elapsed = time.time() - start

    t = Table(border_style="yellow")
    t.add_column("ID", style="dim")
    t.add_column("Product")
    t.add_column("Similarity", justify="right")
    for r in results:
        t.add_row(r["id"], r["name"], f"{r['similarity']:.3f}")
    console.print(t)
    console.print(f"[dim]Time: {elapsed:.3f}s[/dim]")
    pause()

    console.print(f"[bold yellow]Same search again (cached):[/bold yellow]")
    start = time.time()
    search_service.semantic_search(query, limit=3)
    elapsed = time.time() - start
    console.print(f"[green]✔ Cache hit![/green] Time: [bold]{elapsed:.4f}s[/bold]")
    pause(1.5)

# ─────────────────────────────────────────────
# 4. MONGODB
# ─────────────────────────────────────────────
section("3 · MongoDB — Document Storage")

from src.db.mongodb_client import mongo_client

# Reviews
reviews = list(mongo_client.get_collection("reviews").find(
    {"product_id": "P001"}, {"_id": 0}
).limit(3))

t = Table(title="Reviews for P001 (MongoDB)", border_style="magenta")
t.add_column("User")
t.add_column("Rating", justify="center")
t.add_column("Comment")
t.add_column("Verified", justify="center")
for r in reviews:
    verified = "[green]✔[/green]" if r["verified_purchase"] else "[red]✘[/red]"
    t.add_row(r["user_name"], str(r["rating"]), r["comment"], verified)
console.print(t)
pause()

# Seller profile
profile = mongo_client.get_collection("seller_profiles").find_one(
    {"seller_id": "S001"}, {"_id": 0}
)
console.print(Panel(
    f"[bold]{profile['name']}[/bold]\n"
    f"{profile['bio']}\n"
    f"[dim]Instagram: {profile['social']['instagram']}[/dim]\n"
    f"[dim]Products: {profile['total_products']} · Rating: {profile['rating']}[/dim]",
    title="Seller Profile (MongoDB)",
    border_style="magenta"
))
pause(2)

# ─────────────────────────────────────────────
# 5. NEO4J RECOMMENDATIONS
# ─────────────────────────────────────────────
section("4 · Neo4j — Graph Recommendations")

from src.db.neo4j_client import neo4j_client

for user_id in ["U001", "U005"]:
    with db.get_cursor() as cursor:
        cursor.execute("SELECT name FROM users WHERE id = %s", (user_id,))
        user_name = cursor.fetchone()["name"]

    recs = search_service.recommend(user_id, limit=3)
    console.print(f"[bold cyan]Recommendations for {user_name}:[/bold cyan]")

    if recs:
        t = Table(border_style="cyan")
        t.add_column("ID", style="dim")
        t.add_column("Product")
        t.add_column("Price", justify="right", style="green")
        for r in recs:
            t.add_row(r["id"], r["name"], f"${r['price']}")
        console.print(t)
    else:
        console.print("[dim]No recommendations yet[/dim]")
    pause()

# ─────────────────────────────────────────────
# 6. REDIS CART
# ─────────────────────────────────────────────
section("5 · Redis — Shopping Cart")

from src.db.redis_client import redis_client

redis_client.clear_cart("U001")
console.print("[bold]Adding items to cart for U001...[/bold]")
redis_client.add_to_cart("U001", "P001", 2)
redis_client.add_to_cart("U001", "P004", 1)
redis_client.add_to_cart("U001", "P012", 3)

cart = redis_client.get_cart("U001")
t = Table(title="Shopping Cart — U001 (Redis)", border_style="red")
t.add_column("Product ID")
t.add_column("Quantity", justify="center")
for product_id, qty in cart.items():
    t.add_row(product_id, qty)
console.print(t)
pause()

console.print("[bold]Rate limit check (100 req/min):[/bold]")
for i in range(3):
    allowed = redis_client.rate_limit_check("U001", "search")
    status = "[green]Allowed[/green]" if allowed else "[red]Blocked[/red]"
    console.print(f"  Request {i+1}: {status}")
    pause(0.3)

# ─────────────────────────────────────────────
# 7. OUTRO
# ─────────────────────────────────────────────
console.print()
console.print(Panel.fit(
    "[bold green]Demo Complete![/bold green]\n\n"
    "[green]✔[/green] PostgreSQL  — Relational data (products, users, sellers)\n"
    "[green]✔[/green] pgvector    — Semantic search with embeddings\n"
    "[green]✔[/green] MongoDB     — Reviews & seller profiles\n"
    "[green]✔[/green] Redis       — Cart management & caching\n"
    "[green]✔[/green] Neo4j       — Graph-based recommendations",
    border_style="green"
))