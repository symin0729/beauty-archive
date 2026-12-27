# Comprehensive Technical Analysis: Team Roles, Contributions, and Collaboration

**Project:** Beauty Archive (뷰티 아카이브)  
**Team:** ROUTINERS (루티너스)  
**Authors/Auditors:** Senior Technical Project Manager & Software Engineering Analysis  
**Repository State:** `symin0729/beauty-archive` (Branch: `develop` / `main`, PR #159 Merged)  
**Audit Timestamp:** 2026-12-21 22:48:28 (KST)  
**Core Technologies:** Python 3.12 (FastAPI), Jinja2 Server-Rendered Templates, HTML5/CSS3 (Vanilla JS, Pretendard, Android M3 Mobile-First Design System), PostgreSQL 17 (Supabase Free, Seoul Region `ap-northeast-2`), SQLite 3 (Local Dev/CI), Vercel Serverless Functions (Seoul `icn1`), Google Tag Manager (`GTM-M5SW8RBF`) & GA4, Google Gemini 3.5 Flash-Lite (EVE Chatbot Hybrid Engine)  

---

## A. Executive Summary

**Beauty Archive** (developed by Team **ROUTINERS**) is an evidence-based personal beauty archive platform engineered to resolve cosmetic consumer confusion stemming from ingredient redundancy, functional overdose (e.g., combining high-concentration retinol and vitamin C), and ambiguous marketing jargon ("oil-free", "fragrance-free", "hypoallergenic").

As of **December 21, 2026, 22:48 KST** (Code Freeze & Defense-Ready State), the three-person engineering team has delivered an end-to-end production service encompassing **5 core mobile-first tabs** (`/home`, `/explore`, `/vanity`, `/analysis`, `/me`), backed by a deterministic rule engine, an automated regression test suite of **557 tests (556 passed, 1 skipped, 0 failed)**, and an intelligent, safety-guarded AI assistant (**EVE**):

1. **Evidence-Based Engineering & Data Rigor**: Standardized a verified catalog of **1,600 skincare products**, **2,751 chemical entities**, and **59,598 relational mappings** (100% complete, 0 unlinked). Cross-validated **1,423 functional claims** directly against Ministry of Food and Drug Safety (MFDS/식약처) notification and review records, categorized 25 statutory allergens, and established a 4-tier classification for 382 oil-related compounds.
2. **Deterministic Architecture with Zero Hallucination**: Core routine overlap calculations, substitution diffs, and multi-product comparisons run exclusively on deterministic Python Set Algebra algorithms. All runtime LLM involvement is isolated to the EVE conversational assistant, bound by an in-line validator (`output_guard`), database usage rate-limiters (`chat_usage_counter`), and strict redirect white-listing.
3. **Cloud Performance Engineering**: Resolved a cross-continental serverless latency bottleneck, slashing onboarding-to-dashboard load times by **~90% (from ~15s to ~1.5s)** via query batching (`get_product_facts_many`), single-flight in-memory reference caching (`ingredient_marks`), and Vercel-to-Supabase regional co-location in Seoul (`ap-northeast-2`).
4. **Agentic AI Workflow & Disciplined Collaboration**: Leveraged Google Gemini for statutory regulatory research and Antigravity IDE for agentic scaffolding and refactoring. Strict document ownership boundaries ([00_팀작업방식.md](file:///c:/Users/user/Desktop/beauty-archive/docs/00_팀작업방식.md)) and asynchronous mailbox tables (H-1~H-11, J-1~J-14, M-1~M-31) ensured zero PR conflicts across 159 merged pull requests.

---

## B. Individual Contribution Matrix (Updated as of 22:48 KST)

| Team Member | Primary Role | Actual Contributions | Technical Deliverables | Evidence & Traceability |
|---|---|---|---|---|
| **Lee Jun-hyung<br>(이준형 / H)** | **Product Planning (PM) & Frontend Development** | • Defined overall product direction, Must/Should specifications, and user personas.<br>• Authored and evolved UI/UX specifications (v1.0 $\rightarrow$ v5.5) and Android M3 design tokens.<br>• Built mobile-first responsive templates (HTML5/CSS3/Vanilla JS) with 48px touch targets and safe-area wrappers.<br>• Implemented dynamic routine extension (`day`/`night` $\rightarrow$ `sub1`/`sub2`), multi-product registration per category, and vanity detail management (opening date, expiration, rating, memo).<br>• Designed unregistered product search empty states and 3-step registration request flow.<br>• Built Edge-to-Edge category exploration layout with live `localStorage` recently viewed sync.<br>• Optimized EVE 3D character asset, floating crossfade loop motion, and conversational UI lifecycle. | • **Planning Artifacts**: [02_screen-design.md](file:///c:/Users/user/Desktop/beauty-archive/docs/planning/02_screen-design.md) (v1.0 $\rightarrow$ v5.5), [09_final-sprint-and-presentation-plan.md](file:///c:/Users/user/Desktop/beauty-archive/docs/planning/09_final-sprint-and-presentation-plan.md), [10_ui-ux-feedback-and-restructure-proposal.md](file:///c:/Users/user/Desktop/beauty-archive/docs/planning/10_ui-ux-feedback-and-restructure-proposal.md)<br>• **Frontend Core**: Base shell ([base.html](file:///c:/Users/user/Desktop/beauty-archive/frontend/base.html)), Start/Onboarding ([start.html](file:///c:/Users/user/Desktop/beauty-archive/frontend/features/profile/start.html)), Vanity/Routine ([vanity.html](file:///c:/Users/user/Desktop/beauty-archive/frontend/features/vanity/vanity.html)), Routine Matrix (`routine_matrix.html`), Search/Explore ([search.html](file:///c:/Users/user/Desktop/beauty-archive/frontend/features/products/search.html)), Routine Analysis & Comparison ([result.html](file:///c:/Users/user/Desktop/beauty-archive/frontend/features/analysis/result.html), [compare.html](file:///c:/Users/user/Desktop/beauty-archive/frontend/features/analysis/compare.html), `comparison_table.html`)<br>• **Design System & Widget**: Design tokens (`app.css`, `responsive.css`), EVE floating widget (`eve_widget.html`, `eve_motion_preview.html`), Sprint Dashboard ([sprint-dashboard.html](file:///c:/Users/user/Desktop/beauty-archive/frontend/sprint-dashboard.html))<br>• **Technical Reports**: `검색UX_공백정규화및이브위젯고도화_v1.0.md`, `화장대상세관리_미등록제품등록요청_v1.0.md`, `UI간격_단일고정토큰통일및디자인시스템규칙반영_v1.0.md` | • Commits on `feature/work_H` (PR #72, #74, #75, #101, #103, #106, #107, #138, #141, #144, #145)<br>• Team log: [H_프론트엔드.md](file:///c:/Users/user/Desktop/beauty-archive/docs/team/H_프론트엔드.md) (Requests H-1 ~ H-11 완료)<br>• Verified passing 556 tests, 1 skipped |
| **Lee Ji-hyun<br>(이지현 / J)** | **Data Engineering & Product Planning** | • Sourced, cleansed, and normalized catalog of 1,600 skincare items and 2,751 chemical profiles.<br>• Cross-referenced chemical nomenclature against KCIA cosmetics dictionary and MFDS Notice No. 2026-56.<br>• Harmonized 40 historical ingredient synonyms (J-14 / M-31) against KCIA historical records (retained 38 legitimate aliases, pruned 2 over-broad names).<br>• Structured datasets for 25 statutory allergens, 4 functional oil tiers (382 ingredients), and clean product titles (`clean_name`).<br>• Formulated 40-item Golden Set QA (`golden_set_qa.csv`, `golden_v1.json`) evaluating intent routing, safety, and fact retrieval.<br>• Authored the official 2m 30s presentation demo script; executed secondary frontend UI refinement (vanity batch cards, tray cleanup, 4-point spacing scale). | • **Data Contracts & Datasets**: [03_data-contract.md](file:///c:/Users/user/Desktop/beauty-archive/docs/03_data-contract.md) (v0.6 $\rightarrow$ v0.13), `products.csv` (1,600 items with price and `clean_name`), `ingredients.csv` (2,751 items), `product_ingredients.csv` (59,598 mappings), `ingredient_oil_types.csv` (382 items), `functional_claims.csv` (1,423 validated)<br>• **EVE Evaluation Assets**: `golden_set_qa.csv` (40 evaluation scenarios), `05_eve-forbidden-word-json-test-log.md`, `08_eve-final-answer-scorecard.xlsx`<br>• **Presentation & UI Deliverables**: [12_presentation-demo-scenarios.md](file:///c:/Users/user/Desktop/beauty-archive/docs/reports/12_presentation-demo-scenarios.md) (§2 표준 시나리오), 4-point spacing tokens (`4·8·12·16·24·32px`), vanity batch edit card styles<br>• **Cloud Infrastructure**: Supabase PostgreSQL Free Tier instance setup (Seoul region `ap-northeast-2`) and pooler URI management | • Commits on `feature/work_J` (PR #18, #21, #32, #92, #107, #155, #158)<br>• Team log: [J_데이터.md](file:///c:/Users/user/Desktop/beauty-archive/docs/team/J_데이터.md) (Requests J-1 ~ J-14 완료)<br>• Master Evidence: `2026-12-14_track_b_evidence_full.xlsx`, `Beauty_Archive_Presentation_Evidence_Audit.md` |
| **Min Seo-young<br>(민서영 / M)** | **Backend Development & Systems Architecture** | • Architected modular FastAPI backend across `/features/` and dual-dialect persistence (SQLite/PostgreSQL).<br>• Engineered deterministic Set Algebra analysis engines (Routine Overlap, Substitution Diff, Multi-product Comparison).<br>• Engineered EVE Chatbot hybrid backend: intent routing, multi-turn follow-up ingredient inheritance, tool dispatching (`get_product_ingredients`, `compare_products`, `navigate_to`), and safety guardrails (`output_guard`, `chat_guard_log`, `chat_usage_counter`).<br>• Built presentation demo harness (`/?intro=1` for non-destructive session walkthrough) and synchronized product counter (1,600 verified items).<br>• Orchestrated Vercel serverless deployment, connection pooling, Seoul region co-location, and CI/CD test stabilization.<br>• Served as repository trunk manager, handling PR integrations and report governance (14 reports across 8 themes). | • **Backend Core**: `main.py`, [schema.sql](file:///c:/Users/user/Desktop/beauty-archive/backend/common/schema.sql), `schema_postgres.sql`, `db_settings.py`, session and auth middleware ([auth.py](file:///c:/Users/user/Desktop/beauty-archive/backend/common/auth.py)), `migrate_vanity.py`<br>• **Domain & Analysis Engines**: `backend/features/analysis/service.py`, `functional.py`, `products/service.py`, `ingredients/service.py`, `vanity/service.py`<br>• **EVE Chatbot System**: `backend/features/chatbot/` (`routes.py`, `service.py`, `tools.py`, `guard.py`, `eval.py`, `golden_v1.json`), `chat_guard_log`, `chat_usage_counter`<br>• **Migration & Tooling**: `data/scripts/check_seed.py`, `build_db.py`, `postgres_db.py`, `tools/eve_eval/run_eval.py`<br>• **Governance Specs**: [01_공통규칙.md](file:///c:/Users/user/Desktop/beauty-archive/docs/01_공통규칙.md), [02_api-spec.md](file:///c:/Users/user/Desktop/beauty-archive/docs/02_api-spec.md) (v1.0 $\rightarrow$ v4.4), [03_api-decisions.md](file:///c:/Users/user/Desktop/beauty-archive/docs/planning/03_api-decisions.md), [11_eve-chatbot-spec.md](file:///c:/Users/user/Desktop/beauty-archive/docs/planning/11_eve-chatbot-spec.md), Reports `06_eve-step1-decisions.md`, `13_eve-presentation-brief.md`, `14_eve-chatbot-demo-scenarios.md` | • Commits on `feature/work_M` (PR #14, #91, #93, #95, #97, #99, #113, #140, #142, #146, #148, #149, #151, #153, #156, #159)<br>• Team log: [M_백엔드.md](file:///c:/Users/user/Desktop/beauty-archive/docs/team/M_백엔드.md) (Requests M-1 ~ M-31 완료)<br>• Production deployments: Releases #139, #143, #147, #159<br>• Automated test suite: 557 collected, 556 passed, 1 skipped |

---

## C. Architecture and Role-Based Development Breakdown

```mermaid
flowchart TD
    subgraph Planning ["1. Product Planning (PM: Lee Jun-hyung / Team)"]
        P1["User Needs & PRD v5.8"] --> P2["Screen Design Specification v5.5"]
        P2 --> P3["Writing Style Policy (해요체 & Objective Facts)"]
    end

    subgraph DataEng ["2. Data Engineering (Data: Lee Ji-hyun)"]
        D1["Cleansing 1,600 Cosmetics & clean_name"] --> D2["KCIA & MFDS Standardization (2,751 Ingredients)"]
        D2 --> D3["25 Allergens & 4-Tier Oil Compounds (382 Items)"]
        D3 --> D4["EVE 40-Item Golden Set & KCIA Alias Review"]
    end

    subgraph BackendDev ["3. Backend & Systems Architecture (Backend: Min Seo-young)"]
        B1["FastAPI Modular Routing & PostgreSQL Pooler"] --> B2["Deterministic Analysis Engine (Set Algebra)"]
        B2 --> B3["EVE Hybrid Assistant Engine (Tools, Routing, Output Guard)"]
        B3 --> B4["Data Contract Verifiers (check_seed.py, build_db.py)"]
    end

    subgraph FrontendDev ["4. Frontend Implementation (Frontend: Lee Jun-hyung)"]
        F1["Responsive App Shell & Android M3 Standards"] --> F2["5-Tab Navigation (Home/Explore/Vanity/Analysis/Me)"]
        F2 --> F3["Dynamic Routine Expansion & Vanity Detail Cards"]
        F3 --> F4["EVE 3D Floating Widget & Motion Preview"]
    end

    subgraph InfraPerf ["5. Cloud Deployment & Optimization (M & J)"]
        I1["Supabase PostgreSQL (Seoul ap-northeast-2)"] --> I2["Vercel Serverless (Seoul icn1)"]
        I2 --> I3["Batch Querying & In-Memory Dictionary Caching (1.5s)"]
    end

    subgraph Defense ["6. Quality Assurance & Defense Readiness (Team ROUTINERS)"]
        Q1["557 Automated Pytests (556 Passed, 1 Skipped)"] --> Q2["2m 30s Standard Presentation Script"]
        Q2 --> Q3["/?intro=1 Non-Destructive Demo Mode"]
    end

    Planning --> FrontendDev
    Planning --> BackendDev
    DataEng --> BackendDev
    BackendDev --> InfraPerf
    FrontendDev --> InfraPerf
    InfraPerf --> Defense
```

### 1. Product Planning & Specification
- **Contributors**: Lee Jun-hyung (Lead), Min Seo-young, Lee Ji-hyun.
- **Core Achievements**:
  - Authored Screen Design Specification ([02_screen-design.md](file:///c:/Users/user/Desktop/beauty-archive/docs/planning/02_screen-design.md)) across 15 revisions (v1.0 $\rightarrow$ v5.5), anchoring mobile layouts at 360px~390px viewports.
  - Enforced objective, non-stigmatizing writing guidelines ([01_공통규칙.md](file:///c:/Users/user/Desktop/beauty-archive/docs/01_공통규칙.md) §1.4 & §1.8): banned marketing scare tactics ("toxic ingredients", "danger chemicals") in favor of factual statutory indicators ("contains designated allergen", "oil type: silicone").

### 2. Frontend Development & Design System
- **Contributors**: Lee Jun-hyung (Lead), Lee Ji-hyun (Vanity edit UI & 4-point spacing alignment).
- **Core Achievements**:
  - Implemented 12 production Jinja2 templates adhering to Android M3 touch standards ($\ge 48\text{px}$ touch targets, sticky bottom action bars, safe-area insets).
  - Scaled routine management from static slots to dynamic `day`/`night` baseline plus user-created `sub1`/`sub2` custom routines with multi-product registration (`replace=False`).
  - Implemented vanity product detail management (opening date, expiration, rating, memo) and unregistered product registration flow.
  - Engineered sticky 1-line category and filter chips (`backdrop-filter: blur(12px)`) with space-normalized instant search.
  - Rendered the interactive EVE 3D character widget with infinite floating crossfade motion and auto-exit behavior at bottom scroll thresholds (`is-near-bottom`).

### 3. Backend Development & Domain Engines
- **Contributors**: Min Seo-young (Lead).
- **Core Achievements**:
  - Implemented modular domain services across `/backend/features/` (`auth`, `profile`, `products`, `vanity`, `analysis`, `ingredients`, `chatbot`).
  - Engineered pure Python Set Algebra algorithms in `backend/features/analysis/` for 3 core analytical modes:
    - **Routine Overlap (#1)**: Identifies redundant statutory functional actives (whitening, wrinkle, UV) and common base compounds across 2~5 products.
    - **Product Replacement Diff (#2 & #3)**: Calculates delta in functional overlap and allergen exposure when substituting one routine item.
    - **Multi-product Direct Comparison**: Generates 4-tier oil classification tables, shared ingredient matrices, and 3-line executive summaries.
  - Built EVE Chatbot hybrid backend with intent classification, multi-turn follow-up context inheritance, tool execution, and in-line validation against `chat_guard_log`.

### 4. Data Collection, Engineering, and Governance
- **Contributors**: Lee Ji-hyun (Lead), Lee Jun-hyung (`clean_name` integration), Min Seo-young (Verification tooling).
- **Core Achievements**:
  - Cleansed 1,600 skincare items across 5 core skincare tiers; stripped promotional clutter (`[1+1 기획]`, `(증정)`) to establish pure `clean_name` search attributes.
  - Sourced and normalized 2,751 chemical ingredients, standardizing synonyms and resolving KCIA historical discrepancies across 40 contested compounds (J-14 / M-31).
  - Validated 1,423 cosmetic functional claims directly against open government APIs and MFDS notification notices.
  - Established rigorous seed-check scripts (`data/scripts/check_seed.py`) executing relational integrity checks prior to database generation.

### 5. Deployment, Infrastructure, and Latency Optimization
- **Contributors**: Min Seo-young (Backend/Vercel Lead), Lee Ji-hyun (Supabase DB Lead), Lee Jun-hyung (Payload Optimization).
- **Core Achievements**:
  - Migrated local SQLite schemas to Supabase PostgreSQL in the Seoul region (`ap-northeast-2`).
  - Overcame cross-continental serverless network latency, achieving an observed **1.5s load time (down from ~15s)** through query batching and regional alignment (`icn1` serverless functions).
  - Deployed non-destructive presentation mode (`/?intro=1`) allowing seamless onboarding restarts during live jury demonstrations without erasing pre-loaded vanity items.

---

## D. End-to-End Development Lifecycle

```
[Stage 1: PRD & Contracts] ──> [Stage 2: Data Engineering] ──> [Stage 3: Core MVP (SQLite)]
                                                                           │
[Stage 6: Golden Set & UI Polish] <── [Stage 5: Optimization] <── [Stage 4: Cloud Migration]
         │
         └──> [Stage 7: EVE Assistant, Final Freeze & Defense Setup (Dec 21, 22:48)]
```

1. **Stage 1: Requirements & Interface Contracts (Completed)**
   - *Milestone*: PRD v1.0 $\rightarrow$ v5.8, Screen Design v1.0, API Envelope v1.0.
   - *Collaboration*: PM (H) mapped user journeys; Backend (M) drafted API routes; Data (J) established dataset schemas ([03_data-contract.md](file:///c:/Users/user/Desktop/beauty-archive/docs/03_data-contract.md)).
2. **Stage 2: Sourcing, Cleansing & Statutory Verification (Completed)**
   - *Milestone*: Master seed CSVs (1,600 products, 2,751 ingredients, 59,598 linkages).
   - *Collaboration*: Data (J) normalized KCIA entities; Backend (M) wrote automated validation gates (`check_seed.py`); PM (H) approved product display taxonomy.
3. **Stage 3: Core Engine & Deterministic Analysis MVP (Completed)**
   - *Milestone*: Functional local MVP on SQLite with 164+ automated tests.
   - *Collaboration*: Frontend (H) constructed UI components (`_macros.html`, `base.html`); Backend (M) completed Set Algebra analysis routines and session management.
4. **Stage 4: Cloud Migration & Regional Setup (Completed)**
   - *Milestone*: Vercel serverless deployment backed by Supabase PostgreSQL (Seoul).
   - *Collaboration*: Data (J) provisioned Supabase instance; Backend (M) authored `postgres_db.py` migration script and configured pooler URIs.
5. **Stage 5: Performance Optimization Sprint (Completed)**
   - *Milestone*: Critical onboarding-to-home latency reduced from ~15s to ~1.5s.
   - *Collaboration*: Backend (M) eliminated N+1 query fan-out via `get_product_facts_many` and single-flight `ingredient_marks` caching; Data (J) configured pooler thresholds.
6. **Stage 6: Usability Audit & Data Enrichment (Completed)**
   - *Milestone*: UI/UX Audit Phase 1, `clean_name` deployment, and 4-tier oil classification.
   - *Collaboration*: Data (J) provided 382 classified oil ingredients and purified 1,600 product titles; Backend (M) synchronized API contracts (v3.5); Frontend (H) implemented sticky filter chip bars and mobile shopping grids.
7. **Stage 7: Hybrid AI Integration, Regression Pass & Code Freeze (Dec 21, 22:48)**
   - *Milestone*: EVE hybrid conversational engine deployed; 40-item Golden Set evaluated; Android M3 accessibility pass completed; presentation demo script finalized; **557 automated pytests passing (556 passed, 1 skipped)**.
   - *Collaboration*: All three team members conducted comprehensive verification and locked the trunk (`develop` merged into `main`).

---

## E. Major Technical Challenges and Solutions

### Case 1: Post-Migration Onboarding-to-Home Latency Optimization (15s $\rightarrow$ 5s $\rightarrow$ 1.5s)

```mermaid
flowchart LR
    A["Initial Deployment<br>Vercel (US) + Supabase (KR)<br>~15s Latency"] --> B["1st Optimization<br>Query Batching & Caching<br>~5s Latency"]
    B --> C["2nd Optimization<br>Regional Alignment (icn1)<br>~1.5s Latency"]
```

#### 1. Problem
Upon migrating from local SQLite to cloud-hosted Supabase PostgreSQL, navigating from onboarding completion (`POST /start`) to the dashboard (`GET /home`) suffered an intolerable latency of **~15 seconds**.

#### 2. Root Cause
- **N+1 Query Fan-out**: Rendering `/home` initiated dozens of sequential database queries to populate summary facts, even when the user's vanity was empty.
- **Redundant Full-Table Dictionary Scans**: Ingredient allergen and functional markers repeatedly executed `SELECT standard_name, aliases FROM ingredient` on every sub-element loop iteration.
- **Cross-Continental RTT**: The Supabase database was in Seoul (`ap-northeast-2`), while Vercel serverless functions initially executed in North America. 15~25 sequential round-trips across the Pacific added 150~200ms per query in transit alone ($20 \times 180\text{ms} \approx 3,600\text{ms} - 5,000\text{ms}$ plus SSL/handshake overhead).

#### 3. Engineering Solution
- **Application Layer (Commit `464ef99`)**:
  - Implemented `products.get_product_facts_many`, consolidating $N$ individual catalog lookups into a single vectorized query.
  - Implemented single-flight reference caching in `backend/features/ingredients/service.py` via `ingredient_marks(db)`, ensuring standard dictionaries load **exactly once per request lifecycle**.
  - Added query count assertions (`test_home_performance.py`, `test_performance.py`) guaranteeing $\le 1$ dictionary fetch per request.
- **Infrastructure Layer**:
  - Configured Vercel function deployment regions to Seoul (`icn1`), placing compute directly adjacent to Supabase (`ap-northeast-2`).
  - Switched to Supabase Transaction Pooler (port 6543) with optimized connection parameters (`prepare_threshold=None`, explicit SSL).

#### 4. Observed Results
- **Query Batching Phase**: Load time dropped from **~15s to ~5s** (66% reduction).
- **Regional Alignment Phase**: Load time dropped from **~5s to ~1.5s** (total ~90% reduction).
*(Measured on real mobile devices over commercial 4G/Wi-Fi networks).*

---

### Case 2: Zero-Data-Loss In-Place Upgrade Architecture

```mermaid
sequenceDiagram
    autonumber
    actor User as Anonymous Guest
    participant Browser as Client Browser
    participant Auth as Auth Middleware
    participant DB as Supabase PostgreSQL

    User->>Browser: Completes Onboarding (/start)
    Browser->>Auth: POST /start (Consent checked)
    Auth->>DB: INSERT INTO app_user (is_registered=FALSE)
    DB-->>Auth: Generated user_id (e.g., 42)
    Auth-->>Browser: Set-Cookie: ba_guest (SHA-256 token)
    User->>Browser: Adds 8 Products & Analyzes Routine
    Browser->>DB: Writes to vanity & analysis_history (user_id=42)
    Note over User,DB: User chooses to link Kakao account later
    User->>Browser: Click Social Login (Kakao)
    Browser->>Auth: GET /auth/kakao/callback
    Auth->>DB: UPDATE app_user SET is_registered=TRUE, email='...' WHERE id=42
    DB-->>Auth: Updated successfully
    Auth-->>Browser: Session upgraded in-place (Data preserved 100%)
```

- **Problem**: Skincare consumers exhibit steep drop-off ($>70\%$) when forced to authenticate before viewing product utility. Conversely, allowing anonymous sessions typically risks data orphaning when users subsequently register.
- **Solution**: Engineered an **In-place Upgrade** pattern:
  1. Unauthenticated users receive an anonymous `user_id` stored as a SHA-256 hash in a secure HTTP-only cookie (`ba_guest`).
  2. When the user later authorizes social login, the existing `app_user` row is updated in place (`is_registered = TRUE`, email/OAuth provider linked) without creating a new record.
  3. All vanity items, custom routines, and historical analysis snapshots remain linked to the original `user_id`.
- **Outcome**: Verified across unit and integration tests; flawless guest-to-member conversion with zero data orphaning.

---

### Case 3: Deterministic Rule Engine vs. Safety-Guarded EVE Chatbot

```mermaid
flowchart TD
    UserQuery["User Input (UI / EVE Widget)"] --> IntentRouter{"Intent Classifier<br>(Keyword & Lightweight LLM)"}

    subgraph DeterministicCore ["Deterministic Core Engine (100% Python)"]
        D1["Routine Overlap Engine (functional.py)"]
        D2["Direct Product Compare Engine (service.py)"]
        D3["Ingredient Registry (2,751 Standard Entities)"]
    end

    subgraph EVEChatbot ["EVE Conversational Engine (Gemini 3.5 Flash-Lite)"]
        E1["Tool Dispatcher (get_product_ingredients / compare_products)"]
        E2["Multi-turn Context Memory (Follow-up Ingredient Tracking)"]
        E3["Output Guard (output_guard: Statutory & Safety Validator)"]
    end

    IntentRouter -->|"Core Analysis & Comparison"| DeterministicCore
    IntentRouter -->|"Conversational Natural Query"| EVEChatbot

    EVEChatbot -->|"Fetch Verified Database Facts"| DeterministicCore
    E3 -->|"Fail Validation"| Fallback["Template Safety Fallback"]
    E3 -->|"Pass Validation"| UserResponse["Factual Response + Deep Link Action Button"]
    DeterministicCore --> UserResponse
```

- **Problem**: Large Language Models are prone to hallucinating cosmetic formulation safety, fabricating ingredient percentages, or providing unauthorized medical diagnoses (violating Medical and Cosmetic Acts).
- **Solution**: Designed a hybrid architecture:
  1. **Deterministic Core Engine**: All routine overlap detections, substitution matrices, and ingredient comparisons run on pure Python Set Algebra. Zero LLM inference is used for analytical outputs.
  2. **EVE Assistant Guardrails**:
     - **Intent Classification**: Natural queries route either to deterministic tool execution (`get_product_ingredients`, `compare_products`, `navigate_to`) or factual explanation templates.
     - **Multi-turn Context Memory**: Tracks active product and ingredient focus across follow-up queries without re-prompting.
     - **In-line Output Validator (`output_guard`)**: Validates generated text against statutory terminology, stripping medical claims or ungrounded assertions and logging violations in `chat_guard_log`.
     - **Token Throttling**: Enforces database-backed rate-limiting (`chat_usage_counter`: 10 requests/minute, 2,000 requests/day).
- **Outcome**: 100% deterministic safety for analytical routines combined with natural conversational navigation.

---

## F. AI Utilization Analysis

```mermaid
flowchart TD
    subgraph Gemini ["Google Gemini (Enterprise / Flash / Pro)"]
        G1["Statutory Regulatory Research (MFDS Acts, Notice 2026-56)"]
        G2["Clinical Evidence Summarization (PubMed Literature)"]
        G3["Regex Pattern Formulation for Unstructured INCI Text"]
    end

    subgraph Antigravity ["Antigravity IDE (Agentic Engine)"]
        A1["Multi-file Scaffolding & Safe Refactoring"]
        A2["Automated Pytest Generation (557 Unit/Regression Tests)"]
        A3["Cross-functional Boundary Enforcement"]
    end

    subgraph Human ["Human Verification & Delivery (Team ROUTINERS)"]
        H1["Statutory Cross-Validation (MFDS & KCIA Dictionaries)"]
        H2["Mobile Touch & Viewport Accessibility Audits"]
        H3["Regional Serverless Cloud Deployment & Pooler Alignment"]
    end

    Gemini --> Human
    Antigravity --> Human
```

| Area | Google Gemini Utilization | Antigravity IDE Utilization | Human Implementation & Verification |
|---|---|---|---|
| **Product Planning & PRD** | • Researched statutory cosmetic labeling laws and ingredient safety notices.<br>• Formulated edge-case matrices and user journey flows. | • Scaffolding PRD templates and tracking screen design revision diffs. | **Lee Jun-hyung**: Verified UX viability, enforced polite Korean style guide (*Haeyoche*), and finalized Must/Should scope. |
| **Data Engineering** | • Drafted regex patterns for extracting raw Korean ingredient strings.<br>• Synthesized clinical evidence summaries for Track B ingredient tags. | • Automated relational schema verification (`check_seed.py`) and database build scripting (`build_db.py`). | **Lee Ji-hyun**: Cross-verified 1,423 functional claims against MFDS API; reconciled 40 historical ingredient synonyms against KCIA records (J-14 / M-31); classified 382 oil compounds. |
| **Backend & Architecture** | • Formulated set-algebra intersection logic for multi-product routine overlaps.<br>• Translated SQLite schema definitions to PostgreSQL DDL with strict constraint mappings. | • Refactored N+1 database queries into batch lookups (`get_product_facts_many`).<br>• Generated automated test suites across domain modules (**557 pytests**). | **Min Seo-young**: Architected FastAPI modular design, managed Supabase migration tooling, built EVE hybrid engine with safety guardrails, and executed latency optimizations. |
| **Frontend Implementation** | • Generated SVG layout concepts and accessible color contrast pairings. | • Built responsive Jinja2/HTML/CSS templates, safe-area mobile wrappers, and touch target guards. | **Lee Jun-hyung**: Executed 360px~390px viewport responsive testing, integrated GTM container, tuned EVE 3D floating animations, and standardized 6 fixed spacing tokens. |

---

## G. Teamwork and Collaboration Evidence

### 1. Document Ownership & Asynchronous Mailbox System
To eliminate merge conflicts across parallel feature branches, the team enforced strict file-level ownership boundaries ([00_팀작업방식.md](file:///c:/Users/user/Desktop/beauty-archive/docs/00_팀작업방식.md)):
- `docs/planning/02_screen-design.md` $\rightarrow$ Owned exclusively by **H (Lee Jun-hyung)**
- `docs/03_data-contract.md` $\rightarrow$ Owned exclusively by **J (Lee Ji-hyun)**
- `docs/01_공통규칙.md`, `02_api-spec.md`, `01_mvp-scope.md` $\rightarrow$ Owned exclusively by **M (Min Seo-young)**

Cross-domain dependencies were negotiated and tracked through markdown request tables:

```
[PM / Frontend (H)] ─── H-10 (clean_name) ───> [Data (J)] ─── J-9 (Seed update) ───> [Backend (M)]
        │                                                                                   │
        └──────────────────── H-11 (EVE UI OK) <── M-30 (Widget Check) ────────────────────┘
```

- **Request H-10 / J-9 / M-24 (Clean Product Names)**: H identified promotional noise (`[1+1 기획]`) cluttering search autocomplete $\rightarrow$ J cleansed promotional prefixes and suffixes across all 1,600 records in `products.csv` $\rightarrow$ M updated schemas, `check_seed.py`, `build_db.py`, and API endpoints $\rightarrow$ H rendered pure product titles in search autocomplete and mobile grids.
- **Request J-6 / M-15 / M-9 (4-Tier Oil Classification)**: J structured 382 oil ingredients into 4 tiers (`oil`, `essential_oil`, `silicone`, `solubilizer`) in `ingredient_oil_types.csv` $\rightarrow$ M updated data models and API serialization $\rightarrow$ H designed a 4-row objective comparison table replacing deceptive "oil-free" claims.
- **Request M-30 / H-11 (EVE UI Connection & Widget Audit)**: M completed the backend Gemini live integration and requested full mobile widget verification $\rightarrow$ H verified product detail context, comparison redirect chips, safety disclaimers, and bottom scroll auto-exit behavior, closing the loop with H-11.
- **Request M-31 / J-14 (KCIA Historical Synonym Reconciliation)**: M flagged 40 ambiguous ingredient aliases $\rightarrow$ J cross-checked each item against the official KCIA cosmetics dictionary, retaining 38 valid historical INCI designations and pruning 2 over-broad aliases $\rightarrow$ M refreshed the production Supabase PostgreSQL instance.

### 2. Git Branch Discipline & Safety Rules
- Isolated feature branches: `feature/work_H`, `feature/work_J`, `feature/work_M`.
- All code integrated into `develop` via Pull Requests reviewed and merged by Min Seo-young.
- Strict ban on destructive Git operations (`git push --force`, `git reset`, `git rebase`).
- Automated pre-push and post-merge hooks enforcing `check_seed.py` validation before any seed CSV modification could be pushed.

---

## H. Defense-Ready Summary (As of Dec 21, 22:48 KST)

### 1. Team Structure & Final Deliverables
- **Lee Jun-hyung (PM & Frontend Lead)**: Defined product vision and authored screen specifications (v1.0 $\rightarrow$ v5.5); engineered responsive mobile-first templates across 5 core tabs complying with Android M3 accessibility; implemented dynamic routine expansion (`day`/`night`/`sub1`/`sub2`), vanity product detail management, and the interactive EVE 3D floating widget.
- **Lee Ji-hyun (Data Engineering & Planning Lead)**: Sourced and standardized 1,600 cosmetics, 2,751 chemical entities, and 59,598 mappings; verified 1,423 functional claims against MFDS records; curated the 40-item EVE Golden Test Set; harmonized KCIA ingredient synonyms; authored the official 2m 30s presentation script.
- **Min Seo-young (Backend & Systems Architecture Lead)**: Architected modular FastAPI backend and deterministic Set Algebra routine analysis engines; built the EVE hybrid conversational assistant with safety guardrails; led cloud migration to Supabase PostgreSQL and executed the 10x latency optimization; managed trunk integrations and automated CI test suites.

### 2. Verified Technical Metrics (Audit Timestamp: 22:48 KST)
- **Verified Product Catalog**: 1,600 commercial skincare items with clean titles and pricing.
- **Standard Ingredient Dictionary**: 2,751 standardized chemical profiles (0 unlinked).
- **Relational Mappings**: 59,598 verified product-ingredient relational rows.
- **Statutory Claims Verified**: 1,423 functional cosmetic claims cross-checked against MFDS notifications.
- **Automated Test Suite**: **557 pytests collected (556 passed, 1 skipped, 0 failed)**.
- **Cloud Latency**: Onboarding-to-dashboard response time reduced from **~15s to ~1.5s** (~90% improvement).
- **Service Availability**: Production deployment live on Vercel (`ba-official.vercel.app`) backed by Supabase PostgreSQL (Seoul `ap-northeast-2`).
- **Live Presentation Readiness**: Standard 2-minute 30-second presentation scenario ready with non-destructive session mode (`/?intro=1`).
