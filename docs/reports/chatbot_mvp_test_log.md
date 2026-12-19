## 금지어·JSON 검증 (J, 2026-12-19)

- 대상: `frontend/assets/data/eve_demo_mock_v1.json` (Q1~Q4 응답의 answer·states·limits·actions·must_say·facts)
- 도구: `scripts/verify_sample_banned_words.py` (명세서 §8.9 BANNED 27개)
- 결과:

    ```
    json_parse: OK items: 4 display_name: 이브
    checked_texts: 28 banned_terms: 27 hits: 0 EVE_in_response: 0
    ```

- 질문 원문(예: Q3 "…안전해?")은 사용자 입력이라 검사에서 뺐다(§8.9와 같은 기준).
- 데모 화장대는 명세서 §3.0의 토리든 5종이 아니라 배포 사이트 데모 계정 8개(391·780·1775·124·551·15·945·1095)다. Mock 숫자는 이 8개 기준으로 다시 계산했다.

## 응답 시간 기록 (22:00 Stop Line용, 저녁 QA 때 채움)

| 시각 | 질문 | mode | 응답 시간(초) | 성공 | 메모 |
|---|---|---|---|---|---|
|  | Q1 |  |  |  |  |
|  | Q2 |  |  |  |  |
|  | Q3 |  |  |  |  |
|  | Q4 |  |  |  |  |
