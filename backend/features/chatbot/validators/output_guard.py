"""이브 답변 검사기 (명세서 §8.3·§8.4·§8.8, §1.5 v1.9 결정).

Gemini 문장을 보내기 직전에 검사한다. 하나라도 걸리면 Gemini 문장을 버리고 템플릿 문장으로 바꾼다.
mock·템플릿 문장에는 실제 응답에서 적용하지 않고, 테스트에서만 모두 통과하는지 확인한다.

v1.9 결정 (명세서 골격과 다른 점)
- 숫자: 골격의 '무조건 허용 숫자(1·3·5·10·11·12·2026)'를 뺐다. facts·한계 푸터·must_say에 실제로 적힌 숫자만 허용.
- 성분 이름: 엄격. 이 답의 facts에 있는 이름 + 사용자가 질문한 성분만 허용. 성분사전에 있는 다른 성분 이름이 나오면 실패.
"""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field
from typing import Iterable

# §8.3 BANNED (공통규칙 1.4 + 2.5)
BANNED = [
    "안전", "위험", "위험도", "충돌", "시너지", "진단", "처방", "치료",
    "피부에 맞음", "피부에 안 맞음", "피부에 맞아요", "효과가 두 배", "효능이 같음",
    "향료 프리", "무향", "알레르기 성분 없음", "알레르기 안전",
    "바꾸세요", "사지 마세요", "이게 더 나아요",
    "모낭염을 유발", "트러블을 유발", "원인입니다", "원인이에요",
    # 08 보고서 7-3: 화장품법 시행규칙 별표 5 2사 "최고"·"최상" 등 절대적 표현 (법령에 단어가 직접 나와요)
    "최고", "최상",
]
# 08 보고서 7-3: 별표 5 2다·법 제13조①4호 — 의·약 전문가가 추천·공인한다는 표현, 임상으로 입증됐다는 단정.
# "추천" 한 단어는 제품명([입문자추천] 등)에 있어 막지 않고, 누가 추천했다는 꼴만 막아요.
# 상담 안내("전문의·약사 또는 브랜드 고객센터로 확인해 주세요")와 확인 불가 문장("임상 입증·효과 여부는")은 걸리지 않아요.
EXPERT_ENDORSE_RE = re.compile(
    r"(?:의사|피부과|전문의|약사|한의사|전문가|교수)(?:들)?(?:가|이|도|께서)?(?:직접)?"
    r"(?:추천|인증|공인|보증|지정|개발)"
    r"|임상(?:으로|에서|적으로|시험으로|시험에서)?(?:효과가?|효능이?)?(?:입증|검증|증명)(?:된|됐|되었|받은|완료)"
)
DEFAULT_MUST_NOT_CLAIM = ["사용 가능", "자극 없음", "모공 막힘"]
CAUTION_ESCAPE_KEYS = ("전문의", "약사", "상담", "고객센터")
CANNOT_CONFIRM_OVERCLAIM = ("있어요", "입니다", "확실")
# 실제로 수행하지 않은 외부 출처 검토를 했다고 주장하는 표현을 검사해요.
SOURCE_CLAIM_RE = re.compile(
    r"(?:공식(?:자료|문서|사이트|출처|몰)|임상(?:자료|연구|논문)).{0,20}"
    r"(?:확인했|확인한|확인해봤|확인해드|검토했|검토한|조회했|조회한|검증했|검증한|근거로|바탕으로)"
)
MAX_LENGTH = 700
# 사전에 없는 성분 같은 낱말 (지어낸 성분명 잡기, 완벽한 성분 인식은 아님)
INGREDIENT_LIKE = re.compile(r"[가-힣A-Za-z0-9\-]{1,30}(?:애씨드|추출물|오일|글라이콜|하이알루로네이트|세라마이드|펩타이드)")


@dataclass
class GuardResult:
    ok: bool
    violations: list[str] = field(default_factory=list)


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", text or "")).strip()


def _compact(text: str) -> str:
    return re.sub(r"\s+", "", _norm(text)).lower()


def _strings(obj) -> list[str]:
    out: list[str] = []
    if isinstance(obj, dict):
        for v in obj.values():
            out += _strings(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            out += _strings(v)
    elif isinstance(obj, str):
        out.append(obj)
    return out


def extract_numbers(text: str) -> set[str]:
    """'2,050 ppm' → '2050', '0.22' → '0.22', '22%' → '22'."""
    return {m.group(0).replace(",", "") for m in re.finditer(r"\d[\d,]*(?:\.\d+)?", _norm(text))}


def allowed_numbers(facts: dict, extra_texts: Iterable[str] = ()) -> set[str]:
    allowed: set[str] = set()

    def walk(x):
        if isinstance(x, bool):
            return
        if isinstance(x, dict):
            for v in x.values():
                walk(v)
        elif isinstance(x, (list, tuple)):
            for v in x:
                walk(v)
        elif isinstance(x, int):
            allowed.add(str(x))
        elif isinstance(x, float):
            allowed.update({str(x), ("%f" % x).rstrip("0").rstrip("."), str(round(x * 100))})  # 0.22 ↔ 22%
        elif isinstance(x, str):
            allowed.update(extract_numbers(x))

    walk(facts)
    for t in extra_texts:
        allowed.update(extract_numbers(t))
    return allowed


def unknown_ingredients(text: str, facts: dict, dictionary: Iterable[str], asked: Iterable[str] = ()) -> list[str]:
    """facts·질문에 없는 성분 이름. 허용된 이름(제품명 포함)을 먼저 지우고 남은 글에서 찾는다."""
    allowed = sorted({_compact(s) for s in [*_strings(facts), *asked] if len(_compact(s)) >= 2}, key=len, reverse=True)
    rest = _compact(text)
    for a in allowed:
        rest = rest.replace(a, " ")
    bad = {name for name in dictionary if len(_compact(name)) >= 3 and _compact(name) in rest}
    bad |= {m.group(0) for m in INGREDIENT_LIKE.finditer(rest)}
    # 더 긴 이름에 포함된 짧은 이름은 하나로
    return sorted(b for b in bad if not any(b != o and _compact(b) in _compact(o) for o in bad))


def validate_output(text: str, *, answer_class: str, facts: dict, must_say: Iterable[str] = (),
                    must_not_claim: Iterable[str] = (), limits: Iterable[str] = (),
                    dictionary: Iterable[str] = (), asked_ingredients: Iterable[str] = ()) -> GuardResult:
    v: list[str] = []
    norm, compact = _norm(text), _compact(text)
    must_say = list(must_say)

    if not (text or "").strip():
        v.append("empty_answer")
    if SOURCE_CLAIM_RE.search(compact):
        v.append("unsupported_source_claim")
    if EXPERT_ENDORSE_RE.search(compact):
        v.append("expert_endorsement")

    # 1) 금지어: 부분 문자열(부정문 포함) + 띄어쓰기 우회
    v += [f"banned:{w}" for w in BANNED if _norm(w) in norm or _compact(w) in compact]
    # 2) must_say
    v += [f"missing_must_say:{s[:30]}" for s in must_say if _compact(s) not in compact]
    # 3) 숫자: facts·푸터·must_say에 있는 것만
    allowed = allowed_numbers(facts, [*limits, *must_say])
    v += [f"unknown_number:{n}" for n in sorted(extract_numbers(text) - allowed)]
    # 4) 성분 이름: 엄격
    v += [f"unknown_ingredient:{x}" for x in unknown_ingredients(text, facts, dictionary, asked_ingredients)]
    # 5) 길이
    if len(text or "") > MAX_LENGTH:
        v.append("too_long")
    # 6) 확인 불가 답에 단정 표현
    if answer_class == "cannot_confirm":
        v += [f"overclaim_in_cannot_confirm:{w}" for w in CANNOT_CONFIRM_OVERCLAIM if w in norm][:1]
    # 7) 주의 답에는 전문가 안내
    if answer_class == "caution" and not any(k in norm for k in CAUTION_ESCAPE_KEYS):
        v.append("missing_caution_escape")
    # 8) 금지 주장
    for w in [*DEFAULT_MUST_NOT_CLAIM, *must_not_claim]:
        if w and (_norm(w) in norm or _compact(w) in compact):
            v.append(f"must_not_claim:{w}")

    seen: set[str] = set()
    violations = [x for x in v if not (x in seen or seen.add(x))]
    return GuardResult(ok=not violations, violations=violations)


def save_violations(db, *, intent: str | None, answer_class: str, model: str | None, variant: str | None,
                    violations: list[str], data_version: str, rule_version: str) -> None:
    """위반 기록을 chat_guard_log에 남긴다 (§8.4 v1.9). 사용자 번호·질문 원문은 넣지 않는다.
    기록에 실패해도 답변은 나가야 하므로 오류를 삼키고 되돌린다."""
    import json
    from sqlalchemy import text as sql
    from backend.common.clock import now_iso
    try:
        db.execute(sql("INSERT INTO chat_guard_log (created_at, intent, answer_class, model, variant, violations,"
                       " data_version, rule_version) VALUES (:c, :i, :a, :m, :v, :x, :d, :r)"),
                   {"c": now_iso(), "i": intent, "a": answer_class, "m": model, "v": variant,
                    "x": json.dumps(violations, ensure_ascii=False), "d": data_version, "r": rule_version})
        db.commit()
    except Exception:  # noqa: BLE001 — 기록 실패가 답변을 막지 않게
        db.rollback()
