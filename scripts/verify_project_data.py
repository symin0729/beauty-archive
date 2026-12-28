import sqlite3

def run_checks():
    conn = sqlite3.connect('beauty_archive.db')
    cursor = conn.cursor()

    queries = [
        ("total_products", "SELECT count(*) FROM product;"),
        ("total_ingredients", "SELECT count(*) FROM ingredient;"),
        ("total_product_ingredients", "SELECT count(*) FROM product_ingredient;"),
        ("functional_cosmetics_claims", "SELECT count(*) FROM functional_cosmetics_claim;"),
        ("functional_ingredients", "SELECT count(*) FROM ingredient_function;"),
        ("functions", "SELECT count(*) FROM function;"),
        ("allergens", "SELECT count(*) FROM allergen;"),
        ("product_allergens", "SELECT count(*) FROM product_allergen;"),
        ("ingredient_oil_types", "SELECT count(*) FROM ingredient_oil_type;"),
        ("product_oil_ingredients", "SELECT count(*) FROM product_oil_ingredient;"),
        ("product_general_tags", "SELECT count(*) FROM product_general_tag;"),
        ("evidence_sources", "SELECT count(*) FROM evidence_source;"),
        ("profile_options", "SELECT count(*) FROM profile_option;")
    ]

    print("=== TABLE RECORD COUNTS ===")
    for label, sql in queries:
        cursor.execute(sql)
        print(f"{label}: {cursor.fetchone()[0]}")

    print("\n=== INTEGRITY & MISSING DATA CHECKS ===")
    # Missing ingredients in products
    cursor.execute("SELECT count(*) FROM product WHERE product_id NOT IN (SELECT DISTINCT product_id FROM product_ingredient);")
    print(f"products_without_ingredients: {cursor.fetchone()[0]}")

    # NULL ingredient_id in product_ingredient
    cursor.execute("SELECT count(*) FROM product_ingredient WHERE ingredient_id IS NULL;")
    print(f"product_ingredients_null_ingredient_id: {cursor.fetchone()[0]}")

    # Mapping status distribution in product_ingredient
    cursor.execute("SELECT mapping_status, count(*) FROM product_ingredient GROUP BY mapping_status;")
    for row in cursor.fetchall():
        print(f"product_ingredient_status_{row[0]}: {row[1]}")

    # Unused ingredients
    cursor.execute("SELECT count(*) FROM ingredient WHERE ingredient_id NOT IN (SELECT DISTINCT ingredient_id FROM product_ingredient WHERE ingredient_id IS NOT NULL);")
    print(f"ingredients_unused_in_products: {cursor.fetchone()[0]}")

    # Functional claims status distribution
    cursor.execute("SELECT registration_status, count(*) FROM functional_cosmetics_claim GROUP BY registration_status;")
    for row in cursor.fetchall():
        print(f"functional_claims_status_{row[0]}: {row[1]}")

    # Distinct products with functional claims
    cursor.execute("SELECT count(DISTINCT product_id) FROM functional_cosmetics_claim;")
    print(f"distinct_products_with_functional_claims: {cursor.fetchone()[0]}")

    # Distinct products with allergen
    cursor.execute("SELECT count(DISTINCT product_id) FROM product_allergen;")
    print(f"distinct_products_with_allergen: {cursor.fetchone()[0]}")

    # Distinct products with oil
    cursor.execute("SELECT count(DISTINCT product_id) FROM product_oil_ingredient;")
    print(f"distinct_products_with_oil: {cursor.fetchone()[0]}")

    # Clean name
    cursor.execute("SELECT count(*) FROM product WHERE clean_name IS NOT NULL AND clean_name != '';")
    print(f"products_with_clean_name: {cursor.fetchone()[0]}")

    # Categories
    cursor.execute("SELECT category, count(*) FROM product GROUP BY category;")
    print("\n=== PRODUCT CATEGORIES ===")
    for row in cursor.fetchall():
        print(f"category_{row[0]}: {row[1]}")

    conn.close()

if __name__ == '__main__':
    run_checks()
