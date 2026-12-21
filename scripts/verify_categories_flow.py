"""카테고리 탐색 화면 및 모든 연결 링크 동작 검증 스크립트."""

import re
from urllib.parse import unquote
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

# 1. 게스트 인증 (약관 동의)
res = client.post("/start", data={"agree_terms": "on", "age_confirmed": "on"}, follow_redirects=False)
assert res.status_code == 303, f"Start failed: {res.status_code}"

print("=== 1. 홈 헤더 및 탐색 헤더 ≡ 메뉴 링크 검증 ===")
resp_home = client.get("/home")
assert resp_home.status_code == 200
assert 'href="/categories"' in resp_home.text
print("✓ /home -> /categories 연결 확인")

resp_explore = client.get("/explore")
assert resp_explore.status_code == 200
assert 'href="/categories"' in resp_explore.text
print("✓ /explore -> /categories 연결 확인")

print("\n=== 2. /categories 페이지 및 서브탭 4종 검증 ===")
for tab in ("category", "brand", "ingredient", "recent"):
    resp = client.get(f"/categories?tab={tab}")
    assert resp.status_code == 200, f"/categories?tab={tab} failed: {resp.status_code}"
    print(f"✓ /categories?tab={tab} 정상 로드 [200]")

print("\n=== 3. /categories 내 모든 하위 링크 200 OK 검증 ===")
resp_cat = client.get("/categories")
raw_links = set(re.findall(r'href="(/[^"#]*)"', resp_cat.text))
# JS 템플릿 리터럴 제외
raw_links = {link for link in raw_links if not link.startswith("/products/${")}
print(f"총 {len(raw_links)}개의 내부 링크 발견")

errors = []
for link in sorted(raw_links):
    # HTML 이스케이프 &amp; 복원
    clean_link = link.replace("&amp;", "&")
    resp = client.get(clean_link)
    if resp.status_code != 200:
        errors.append((clean_link, resp.status_code))
        print(f"  ✗ FAIL [{resp.status_code}]: {clean_link}")
    else:
        print(f"  ✓ OK [200]: {clean_link}")

if errors:
    print(f"\n[오류 발생] {len(errors)}개 링크 실패: {errors}")
else:
    print("\n✓ 모든 링크 검증 성공 (0건 오류)")
