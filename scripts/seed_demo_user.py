import os
import sys
sys.path.insert(0, os.path.abspath("."))
import hashlib
from sqlalchemy import text
from backend.common.db import get_db
from backend.features.analysis import service as analysis_svc

def seed_demo_user():
    db = next(get_db())
    u = db.execute(text("SELECT user_id FROM app_user WHERE user_id = 1")).first()
    if not u:
        token_hash = hashlib.sha256("demo_guest_token".encode("utf-8")).hexdigest()
        db.execute(text("""
            INSERT INTO app_user (user_id, user_type, guest_token, social_provider, social_user_id, terms_version, terms_agreed_at, created_at)
            VALUES (1, 'member', :token_hash, 'kakao', 'kakao_demo_1', '2026-12-10', '2026-12-21T09:00:00', '2026-12-21T09:00:00')
        """), {"token_hash": token_hash})
        
        db.execute(text("""
            INSERT INTO user_profile (user_id, nickname, skin_type, sensitivity, skin_concerns_agreed_at, skin_concerns, skin_concerns_other, updated_at)
            VALUES (1, '민지', 'combination', 'sensitive', '2026-12-21T09:00:00', '["dryness","pore"]', NULL, '2026-12-21T09:00:00')
        """))
    else:
        # ensure nickname is 민지
        prof = db.execute(text("SELECT user_id FROM user_profile WHERE user_id = 1")).first()
        if not prof:
            db.execute(text("""
                INSERT INTO user_profile (user_id, nickname, skin_type, sensitivity, skin_concerns_agreed_at, skin_concerns, skin_concerns_other, updated_at)
                VALUES (1, '민지', 'combination', 'sensitive', '2026-12-21T09:00:00', '["dryness","pore"]', NULL, '2026-12-21T09:00:00')
            """))

    products = [
        (161, 'cleanser'),
        (3, 'toner'),
        (49, 'ampoule'),
        (98, 'lotion/cream'),
        (548, 'suncare')
    ]
    for pid, cat in products:
        db.execute(text("""
            INSERT OR IGNORE INTO user_vanity_product (user_id, product_id, added_at, opened_at, expiration_date, rating, user_notes, season, is_stored)
            VALUES (1, :pid, '2026-12-21T09:00:00', '2026-12-01', '2027-12-01', 5, '데일리 추천템', 'all', 0)
        """), {"pid": pid})
        
        db.execute(text("""
            INSERT OR IGNORE INTO user_routine_item (user_id, routine_type, category, product_id, added_at)
            VALUES (1, 'day', :cat, :pid, '2026-12-21T09:00:00')
        """), {"cat": cat, "pid": pid})
        
        if cat != 'suncare':
            db.execute(text("""
                INSERT OR IGNORE INTO user_routine_item (user_id, routine_type, category, product_id, added_at)
                VALUES (1, 'night', :cat, :pid, '2026-12-21T09:00:00')
            """), {"cat": cat, "pid": pid})
            
    db.commit()

    # Generate routine analysis
    try:
        res = analysis_svc.analyze_routine(db, 1, 'day')
        print("Generated analysis_id:", res.get("analysis_id"))
    except Exception as e:
        print("Analysis error:", e)

    # Generate comparison
    try:
        comp = analysis_svc.compare(db, 1, 3, [5, 49])
        print("Generated comparison_id:", comp.get("comparison_id"))
    except Exception as e:
        print("Compare error:", e)

    print("Demo user 1 seeded successfully!")

if __name__ == "__main__":
    seed_demo_user()
