-- Beauty Archive DB 표 정의
-- 기준: 공통규칙 부록 B(필드 이름), 1.5(코드값), 데이터 약속 3장(seed CSV 열), API 명세서 1-1·4-22
-- 관리: M. 표나 열을 바꾸면 팀에 알리고, 모두 build_db.py를 다시 실행합니다.
--
-- 지금은 개발용 SQLite 기준입니다. 배포(Cloud SQL, PostgreSQL) 때 바꿀 곳에는 [PG] 표시를 했습니다.
-- 날짜·시각은 ISO 8601 문자로 저장합니다 (예: 2026-12-10, 2026-12-10T14:30:00+09:00).
-- 목록 값(피부 고민, 제품 번호 목록, 분석 결과)은 JSON 문자로 저장합니다.
-- ❓ 표시는 데이터 담당(J) 답에 따라 바뀔 수 있는 곳입니다 (데이터 약속 6장).

-- =====================================================================
-- 1. 기초 데이터 (data/seed/*.csv → build_db.py가 넣음)
-- =====================================================================

-- 출처 (sources.csv, 데이터 약속 3-5). 다른 표가 가리키므로 먼저 만듭니다.
CREATE TABLE evidence_source (
    source_id         INTEGER PRIMARY KEY,
    source_name       TEXT NOT NULL,
    source_url        TEXT,
    source_type       TEXT NOT NULL CHECK (source_type IN
                        ('mfds_api', 'mfds_notice', 'retailer_page', 'brand_page', 'literature', 'manual')),
    publication_date  TEXT,
    accessed_at       TEXT,
    notes             TEXT
);

-- 제품 (products.csv, 데이터 약속 3-1)
-- product_id는 기준 데이터 번호 그대로 (다시 매기지 않음). ❓ 제품을 늘릴 때 번호 유지 여부 (6장 #1-1)
-- category는 원본 값 그대로라 값 제한을 두지 않습니다. ❓ 5종 외 카테고리 (6장 #7)
CREATE TABLE product (
    product_id               INTEGER PRIMARY KEY,
    goods_no                 TEXT NOT NULL UNIQUE,
    product_name             TEXT NOT NULL,
    clean_name               TEXT,  -- 데이터 약속 v0.13: 판촉 문구를 뺀 순수 상품명
    brand                    TEXT NOT NULL,
    category                 TEXT NOT NULL,
    volume                   TEXT,
    price                    INTEGER,
    image_url                TEXT,
    ingredients_raw          TEXT,
    functional_check_status  TEXT NOT NULL CHECK (functional_check_status IN
                               ('registered', 'not_registered', 'unconfirmed')),
    functional_checked_at    TEXT,
    -- ❓ 어느 열로 정할지 미정 (6장 #3). 정해질 때까지 빈칸을 허용합니다.
    verification_status      TEXT CHECK (verification_status IN
                               ('verified', 'partially_verified', 'unverifiable', 'manual_review')),
    source_id                INTEGER REFERENCES evidence_source(source_id),
    product_version          TEXT
);
CREATE INDEX idx_product_category ON product(category);
CREATE INDEX idx_product_name ON product(product_name);
CREATE INDEX IF NOT EXISTS idx_product_clean_name ON product(clean_name);
CREATE INDEX idx_product_brand ON product(brand);

-- 성분 사전 (ingredients.csv, 데이터 약속 3-2)
CREATE TABLE ingredient (
    ingredient_id  INTEGER PRIMARY KEY,
    standard_name  TEXT NOT NULL,
    english_name   TEXT,
    aliases        TEXT,  -- 다른 표기, '|'로 구분
    cas_no         TEXT
);
CREATE INDEX IF NOT EXISTS idx_ingredient_standard_name ON ingredient(standard_name);

-- 제품-성분 연결 (product_ingredients.csv, 데이터 약속 3-3)
-- 원문 이름(raw_ingredient_name)과 표준 성분(ingredient_id)을 따로 보존합니다.
-- goods_no는 CSV 대조용 열이라 DB에는 넣지 않습니다 (product_id로 연결).
CREATE TABLE product_ingredient (
    product_id           INTEGER NOT NULL REFERENCES product(product_id),
    ingredient_order     INTEGER NOT NULL CHECK (ingredient_order >= 1),
    raw_ingredient_name  TEXT NOT NULL,
    ingredient_id        INTEGER REFERENCES ingredient(ingredient_id),
    mapping_status       TEXT NOT NULL CHECK (mapping_status IN ('mapped', 'unconfirmed')),
    PRIMARY KEY (product_id, ingredient_order),
    -- 번호가 빈칸이면 반드시 unconfirmed
    CHECK (ingredient_id IS NOT NULL OR mapping_status = 'unconfirmed')
);
CREATE INDEX idx_product_ingredient_ingredient ON product_ingredient(ingredient_id);
CREATE INDEX IF NOT EXISTS idx_product_ingredient_raw_name ON product_ingredient(raw_ingredient_name);

-- 트랙 A 태그 사전 (functions.csv, M이 만듦, 데이터 약속 3-8). FT01~FT05
-- [PG] function은 PostgreSQL에서도 쓸 수 있는 이름입니다.
CREATE TABLE function (
    function_id       TEXT PRIMARY KEY,
    function_name     TEXT NOT NULL,
    definition        TEXT,
    taxonomy_version  TEXT NOT NULL
);

-- 트랙 A 기능성 (functional_claims.csv, 데이터 약속 3-4). 기능 하나에 한 줄
CREATE TABLE functional_cosmetics_claim (
    product_id              INTEGER NOT NULL REFERENCES product(product_id),
    functional_category_id  TEXT NOT NULL REFERENCES function(function_id),
    api_efficacy_text       TEXT NOT NULL,
    spf                     TEXT,                 -- 자외선 차단(FT03) 줄만, 예 50+ (데이터 약속 v0.9 3-4)
    pa                      TEXT,                 -- 자외선 차단(FT03) 줄만, 예 ++++
    -- 보고·심사 구분을 확인하지 못한 제품(원본 '심사/보고(판매처확인)')은 빈칸 (데이터 약속 v0.6 3-4)
    registration_status     TEXT CHECK (registration_status IN
                              ('reported', 'reviewed', 'reported_and_reviewed')),
    mfds_report_no          TEXT,                 -- 식약처 보고번호·심사 품목번호, 여러 개면 | (데이터 약속 v0.9 3-4)
    active_ingredient       TEXT,
    is_estimated            BOOLEAN NOT NULL,
    source_id               INTEGER REFERENCES evidence_source(source_id),
    mapping_status          TEXT NOT NULL CHECK (mapping_status IN ('mapped', 'unconfirmed')),
    verification_status     TEXT NOT NULL CHECK (verification_status IN
                              ('not_reviewed', 'in_review', 'verified', 'rejected')),
    reviewed_at             TEXT,
    taxonomy_version        TEXT NOT NULL,
    PRIMARY KEY (product_id, functional_category_id)
);
CREATE INDEX IF NOT EXISTS idx_functional_claim_category ON functional_cosmetics_claim(functional_category_id, verification_status);

-- 태그 B: 성분 하나와 태그(GT01~GT05) 하나의 관계, 문헌 근거 (데이터 약속 v0.9 3-9, J-2)
-- 화면에 어떻게 보일지(검토 상태별)는 아직 정하지 않음 (공통규칙 7장 "트랙 B 새 방식")
CREATE TABLE ingredient_function (
    ingredient_id        INTEGER NOT NULL REFERENCES ingredient(ingredient_id),
    function_id          TEXT NOT NULL REFERENCES function(function_id),
    evidence_summary     TEXT NOT NULL,            -- 논문 요약과 PMID. 근거가 약하면 앞에 [근거 약함]
    source_id            INTEGER NOT NULL REFERENCES evidence_source(source_id),
    verification_status  TEXT NOT NULL CHECK (verification_status IN
                           ('not_reviewed', 'in_review', 'verified', 'rejected')),
    reviewed_at          TEXT,
    PRIMARY KEY (ingredient_id, function_id)
);

-- 태그 B: 제품 전성분에 위 성분이 있으면 한 줄 (데이터 약속 v0.9 3-10, J가 만들어 넣음)
CREATE TABLE product_general_tag (
    product_id           INTEGER NOT NULL REFERENCES product(product_id),
    function_id          TEXT NOT NULL REFERENCES function(function_id),
    ingredient_id        INTEGER NOT NULL REFERENCES ingredient(ingredient_id),
    raw_ingredient_name  TEXT NOT NULL,            -- 전성분 원문 이름
    PRIMARY KEY (product_id, function_id, ingredient_id),
    FOREIGN KEY (ingredient_id, function_id) REFERENCES ingredient_function(ingredient_id, function_id)
);

-- 알레르기 유발 성분 25개 (allergens.csv, 데이터 약속 3-6). ingredient와 연결하지 않음
CREATE TABLE allergen (
    allergen_id    INTEGER PRIMARY KEY,
    allergen_name  TEXT NOT NULL UNIQUE,
    -- 전성분과 대조할 이름들, | 로 구분 (예: 시트로넬롤|시트로넬올). 고시 이름과 전성분 표기가 달라서 (데이터 약속 v0.6 3-6)
    match_names    TEXT NOT NULL,
    source_id      INTEGER NOT NULL REFERENCES evidence_source(source_id)
);

-- 제품별 알레르기 유발 성분 (M의 스크립트가 만듦, 데이터 약속 3-7)
-- 줄이 없다는 것은 "찾지 못함"이지 "들어 있지 않음"이 아닙니다.
CREATE TABLE product_allergen (
    product_id           INTEGER NOT NULL REFERENCES product(product_id),
    allergen_id          INTEGER NOT NULL REFERENCES allergen(allergen_id),
    raw_ingredient_name  TEXT NOT NULL,
    PRIMARY KEY (product_id, allergen_id)
);

-- 오일류 성분 사전: 성분 하나에 종류 하나 (데이터 약속 v0.10 3-11, J-6). 좋다·나쁘다 판정 없음 (공통규칙 1.4)
CREATE TABLE ingredient_oil_type (
    ingredient_id    INTEGER PRIMARY KEY REFERENCES ingredient(ingredient_id),
    oil_type         TEXT NOT NULL CHECK (oil_type IN ('oil', 'essential_oil', 'silicone', 'solubilizer')),
    kcia_definition  TEXT,                     -- KCIA 성분사전 "기원 및 정의" 원문 (없으면 빈칸)
    source_id        INTEGER NOT NULL REFERENCES evidence_source(source_id)
);

-- 제품별 오일류 성분: 위 성분이 제품 전성분에 있으면 한 줄 (데이터 약속 v0.10 3-12, J가 만들어 넣음)
CREATE TABLE product_oil_ingredient (
    product_id           INTEGER NOT NULL REFERENCES product(product_id),
    oil_type             TEXT NOT NULL CHECK (oil_type IN ('oil', 'essential_oil', 'silicone', 'solubilizer')),
    ingredient_id        INTEGER NOT NULL REFERENCES ingredient_oil_type(ingredient_id),
    raw_ingredient_name  TEXT NOT NULL,        -- 전성분 원문 이름
    PRIMARY KEY (product_id, ingredient_id)
);

-- 프로필 선택지와 한글 라벨 (profile_options.csv, M이 만듦, 데이터 약속 3-8)
CREATE TABLE profile_option (
    field  TEXT NOT NULL CHECK (field IN ('skin_type', 'sensitivity', 'skin_concerns')),
    code   TEXT NOT NULL,
    label  TEXT NOT NULL,
    "order" INTEGER NOT NULL,
    PRIMARY KEY (field, code)
);

-- ⏸ 트랙 B(Ingredient_Function)는 새 방식이 정해질 때까지 만들지 않습니다 (공통규칙 7장).

-- =====================================================================
-- 2. 사용자 데이터 (서비스를 쓰면서 쌓임. seed에 넣지 않음)
-- 사용자를 지우면(DELETE /api/me, API 명세서 4-22) 아래 표의 그 사람 데이터가 함께 지워집니다
-- (ON DELETE CASCADE). SQLite는 연결할 때 PRAGMA foreign_keys = ON 이 필요합니다 (db.py).
-- =====================================================================

-- 사용자 (공통규칙 부록 B User, API 명세서 1-1)
-- 이름·이메일·전화번호는 저장하지 않습니다. 만 14세 확인은 동의 기록에 포함 (따로 저장 안 함).
-- [PG] user는 PostgreSQL 예약어라 표 이름을 app_user로 씁니다.
-- [PG] INTEGER PRIMARY KEY 자동 번호는 SQLite 방식입니다. PostgreSQL에서는 GENERATED ... AS IDENTITY로 바꿉니다.
CREATE TABLE app_user (
    user_id                   INTEGER PRIMARY KEY,
    user_type                 TEXT NOT NULL CHECK (user_type IN ('guest', 'member')),
    guest_token               TEXT UNIQUE,                 -- 쿠키 값을 SHA-256으로 바꾼 값 (쿠키 값 그대로 저장 안 함, auth.py)
    social_provider           TEXT,
    social_user_id            TEXT,
    terms_version             TEXT NOT NULL,
    terms_agreed_at           TEXT NOT NULL,
    skin_condition_agreed     INTEGER NOT NULL DEFAULT 0,  -- 피부 상태 정보 수집·이용 동의 (선택, 0/1)
    skin_condition_agreed_at  TEXT,                        -- 피부 상태 정보 수집·이용 동의 시각
    created_at                TEXT NOT NULL,
    UNIQUE (social_provider, social_user_id),
    CHECK (user_type <> 'guest' OR guest_token IS NOT NULL)
);

-- 선택형 프로필 (한 사람에 한 줄). 피부 고민은 따로 동의한 경우에만 저장
CREATE TABLE user_profile (
    user_id                  INTEGER PRIMARY KEY REFERENCES app_user(user_id) ON DELETE CASCADE,
    nickname                 TEXT,
    skin_type                TEXT NOT NULL CHECK (skin_type IN ('dry', 'oily', 'combination', 'normal')),
    sensitivity              TEXT NOT NULL CHECK (sensitivity IN ('sensitive', 'normal', 'unknown')),
    skin_concerns_agreed_at  TEXT,
    skin_concerns            TEXT NOT NULL DEFAULT '[]',  -- JSON 배열, 예: ["acne","other"]
    skin_concerns_other      TEXT,                        -- other를 고른 경우만
    updated_at               TEXT NOT NULL,
    -- 동의하지 않았으면 피부 고민을 저장하지 않음
    CHECK (skin_concerns_agreed_at IS NOT NULL OR (skin_concerns = '[]' AND skin_concerns_other IS NULL))
);

-- 내 화장대 (보유 제품 전체)
CREATE TABLE user_vanity_product (
    user_id          INTEGER NOT NULL REFERENCES app_user(user_id) ON DELETE CASCADE,
    product_id       INTEGER NOT NULL REFERENCES product(product_id),
    added_at         TEXT NOT NULL,
    opened_at        TEXT,
    expiration_date  TEXT,
    rating           INTEGER,
    user_notes       TEXT,
    season           TEXT,
    is_stored        INTEGER DEFAULT 0,
    is_finished      INTEGER DEFAULT 0,
    finished_at      TEXT,
    PRIMARY KEY (user_id, product_id)  -- 같은 제품 두 번 추가 불가 (ALREADY_IN_VANITY)
);

-- 내 루틴: (사용자, 루틴, 단계)마다 제품 1개
-- 화장대에 있는 제품만 넣을 수 있고, 화장대에서 지우면 모든 루틴에서도 빠집니다.
CREATE TABLE user_routine_item (
    user_id       INTEGER NOT NULL,
    routine_type  TEXT NOT NULL CHECK (routine_type IN ('day', 'night', 'sub1', 'sub2', 'main')),
    category      TEXT NOT NULL CHECK (category IN ('cleanser', 'toner', 'ampoule', 'lotion/cream', 'suncare')),
    product_id    INTEGER NOT NULL,
    added_at      TEXT NOT NULL,
    PRIMARY KEY (user_id, routine_type, category, product_id),
    FOREIGN KEY (user_id, product_id)
        REFERENCES user_vanity_product(user_id, product_id) ON DELETE CASCADE
);

-- 루틴 분석 기록 (재현용). 결과 전체를 result_json에 그대로 저장
-- 제품 번호는 기록으로만 남기고 product 표와 연결하지 않습니다 (DB를 다시 만들어도 기록이 남도록).
CREATE TABLE analysis_run (
    analysis_id          INTEGER PRIMARY KEY,
    user_id              INTEGER NOT NULL REFERENCES app_user(user_id) ON DELETE CASCADE,
    analysis_type        TEXT NOT NULL CHECK (analysis_type IN ('routine', 'replace')),
    routine_type         TEXT CHECK (routine_type IN ('day', 'night', 'sub1', 'sub2', 'main')),
    replaced_product_id  INTEGER,  -- replace일 때만
    new_product_id       INTEGER,  -- replace일 때만
    product_ids          TEXT NOT NULL,  -- JSON 배열
    result_status        TEXT NOT NULL CHECK (result_status IN ('overlap_found', 'no_overlap', 'partial', 'pending')),
    result_json          TEXT NOT NULL,
    data_version         TEXT NOT NULL,
    rule_version         TEXT NOT NULL,
    created_at           TEXT NOT NULL,
    CHECK (analysis_type = 'replace' OR (replaced_product_id IS NULL AND new_product_id IS NULL))
);
CREATE INDEX idx_analysis_run_user ON analysis_run(user_id, created_at);

-- 제품 간 비교 기록
CREATE TABLE comparison_run (
    comparison_id    INTEGER PRIMARY KEY,
    user_id          INTEGER NOT NULL REFERENCES app_user(user_id) ON DELETE CASCADE,
    base_product_id  INTEGER,
    product_ids      TEXT NOT NULL,  -- JSON 배열
    result_json      TEXT NOT NULL,
    data_version     TEXT NOT NULL,
    rule_version     TEXT NOT NULL,
    created_at       TEXT NOT NULL
);
CREATE INDEX idx_comparison_run_user ON comparison_run(user_id, created_at);

-- 이브 챗봇 답변 검사기(output_guard) 위반 기록 (planning/11 §8.4 v1.9, M). 사용자 번호·질문 원문은 넣지 않아요.
CREATE TABLE chat_guard_log (
    log_id         INTEGER PRIMARY KEY,
    created_at     TEXT NOT NULL,
    intent         TEXT,
    answer_class   TEXT NOT NULL,
    model          TEXT,
    variant        TEXT,
    violations     TEXT NOT NULL,  -- JSON 배열 (예: ["banned:안전", "unknown_number:5"])
    data_version   TEXT NOT NULL,
    rule_version   TEXT NOT NULL
);
CREATE INDEX idx_chat_guard_log_created ON chat_guard_log(created_at);

-- 이브 질문 처리 단계 기록 (planning/11 v2.6, M). 규칙·라우터 중 어디서 처리했는지 보고 도구·규칙을 정해요.
-- 사용자 번호·질문 원문은 넣지 않아요 (2026-12-21 결정).
CREATE TABLE chat_route_log (
    log_id         INTEGER PRIMARY KEY,
    created_at     TEXT NOT NULL,
    stage          TEXT NOT NULL,  -- keyword | router | router_failed | fallback | mock
    tool           TEXT,           -- 라우터가 고른 도구 (router일 때만)
    intent         TEXT,
    answer_class   TEXT NOT NULL,
    mode           TEXT NOT NULL,  -- template | live | mock
    page           TEXT,
    resumed        INTEGER NOT NULL DEFAULT 0,  -- "담았어"로 이전 질문을 다시 실행했는지
    latency_ms     INTEGER NOT NULL
);
CREATE INDEX idx_chat_route_log_created ON chat_route_log(created_at);

-- 이브 Gemini 사용량 세기 (planning/11 §5.4 v2.0, M). 사용자 칸은 되돌릴 수 없는 해시, 오래된 줄은 자동 삭제.
CREATE TABLE chat_usage_counter (
    bucket      TEXT PRIMARY KEY,  -- 하루 전체는 d 뒤에 날짜, 1인 1분은 u 뒤에 해시와 분 (형식은 llm/usage.py)
    calls       INTEGER NOT NULL,
    expires_at  TEXT NOT NULL
);
CREATE INDEX idx_chat_usage_counter_expires ON chat_usage_counter(expires_at);

-- 제품 등록 요청 (사용자가 카탈로그에 없는 제품 등록을 요청한 내역)
CREATE TABLE product_registration_request (
    request_id    INTEGER PRIMARY KEY,
    user_id       INTEGER NOT NULL REFERENCES app_user(user_id) ON DELETE CASCADE,
    brand         TEXT NOT NULL,
    product_name  TEXT NOT NULL,
    category      TEXT NOT NULL CHECK (category IN ('cleanser', 'toner', 'ampoule', 'lotion/cream', 'suncare')),
    product_url   TEXT,
    comment       TEXT,
    status        TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'reviewed', 'registered', 'rejected')),
    created_at    TEXT NOT NULL
);
CREATE INDEX idx_product_registration_request_user ON product_registration_request(user_id, created_at);

-- 뷰티 다이어리 (아카이브 화면)
CREATE TABLE daily_skin_notes (
    id                          INTEGER PRIMARY KEY,
    user_id                     INTEGER NOT NULL REFERENCES app_user(user_id) ON DELETE CASCADE,
    record_date                 TEXT NOT NULL,
    skin_conditions             TEXT NOT NULL DEFAULT '[]',
    morning_routine_completed   BOOLEAN NOT NULL DEFAULT FALSE,
    evening_routine_completed   BOOLEAN NOT NULL DEFAULT FALSE,
    selected_product_ids        TEXT NOT NULL DEFAULT '[]',
    memo                        TEXT NOT NULL DEFAULT '',
    created_at                  TEXT NOT NULL,
    updated_at                  TEXT NOT NULL,
    CONSTRAINT uq_daily_skin_notes_user_date UNIQUE (user_id, record_date)
);
CREATE INDEX idx_daily_skin_notes_user_date ON daily_skin_notes(user_id, record_date DESC);

-- 제품별 사용 기록 (v2: 내 사용 기록 쌓기)
CREATE TABLE product_usage_log (
    log_id            INTEGER PRIMARY KEY,
    user_id           INTEGER NOT NULL REFERENCES app_user(user_id) ON DELETE CASCADE,
    product_id        INTEGER NOT NULL REFERENCES product(product_id),
    rating            INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
    repurchase_intent TEXT NOT NULL CHECK(repurchase_intent IN ('yes', 'maybe', 'no')),
    feel_tags         TEXT NOT NULL DEFAULT '[]',
    recorded_date     TEXT NOT NULL,
    season            TEXT NOT NULL CHECK(season IN ('spring', 'summer', 'fall', 'autumn', 'winter')),
    memo              TEXT NOT NULL DEFAULT '',
    created_at        TEXT NOT NULL,
    updated_at        TEXT NOT NULL
);
CREATE INDEX idx_product_usage_log_user_product ON product_usage_log(user_id, product_id, recorded_date DESC);
CREATE INDEX idx_product_usage_log_user_date ON product_usage_log(user_id, recorded_date DESC);


