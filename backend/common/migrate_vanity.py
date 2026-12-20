import sqlite3
from pathlib import Path

db_path = Path(__file__).resolve().parent.parent.parent / "beauty_archive.db"
if db_path.exists():
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    cur.execute("PRAGMA table_info(user_vanity_product)")
    cols = [r[1] for r in cur.fetchall()]
    print("Existing user_vanity_product columns:", cols)

    new_cols = [
        ("opened_at", "TEXT"),
        ("expiration_date", "TEXT"),
        ("rating", "INTEGER"),
        ("user_notes", "TEXT"),
        ("season", "TEXT"),
        ("is_stored", "INTEGER DEFAULT 0"),
    ]
    for col_name, col_type in new_cols:
        if col_name not in cols:
            print(f"Adding column {col_name} {col_type}...")
            cur.execute(f"ALTER TABLE user_vanity_product ADD COLUMN {col_name} {col_type}")
    
    conn.commit()
    conn.close()
    print("Database migration complete.")
else:
    print(f"DB not found at {db_path}")
