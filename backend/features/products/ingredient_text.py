"""전성분 원문 다루기 (데이터 약속 4-1, 4-4). DB를 쓰지 않는 순수한 글자 처리만 둔다.

알레르기 스크립트(`data/scripts/`)와 향료 판정, 분석이 같은 규칙을 쓰도록 한곳에 둔다.
"""

import re

_TRAILING_PAREN = re.compile(r"\s*[(\[][^()\[\]]*[)\]]\s*$")
_OPTION_LABEL = re.compile(r"^\s*\[[^\]]*\]\s*")


def first_option(raw: str) -> str:
    """옵션마다 전성분이 다른 상품(`[타입1] … || [타입2] …`)은 첫 옵션만, 라벨은 뗀다 (데이터 약속 4-1)."""
    if "||" not in raw:
        return raw
    return _OPTION_LABEL.sub("", raw.split("||", 1)[0], count=1)


def split_ingredients(raw: str | None) -> list[str]:
    """전성분 원문을 성분 하나씩 나눈다 (데이터 약속 4-1).

    - 쉼표로 나누되, 괄호 안의 쉼표(`5,000ppm`)와 숫자 사이의 쉼표(`1,2-헥산다이올`)는 나누지 않는다.
    - 원문 이름은 함량 표기까지 그대로 둔다 (예: `글라이콜릭애씨드(7%)`).
    - 옵션이 여러 개면 첫 옵션만 쓴다 (first_option).
    """
    if not raw:
        return []
    raw = first_option(raw)
    parts: list[str] = []
    buf = ""
    depth = 0
    for i, ch in enumerate(raw):
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(0, depth - 1)
        if ch == "," and depth == 0:
            prev_digit = buf[-1:].isdigit()
            next_digit = raw[i + 1 : i + 2].isdigit()
            if not (prev_digit and next_digit):
                if buf.strip():
                    parts.append(buf.strip())
                buf = ""
                continue
        buf += ch
    if buf.strip():
        parts.append(buf.strip())
    return parts


def strip_marks(name: str) -> str:
    """대조용 이름: 끝의 함량 괄호(`(0.01%)`)와 표시 기호(`*`, `+`)를 뗀다 (데이터 약속 4-2·4-4)."""
    name = name.strip()
    while True:
        new = _TRAILING_PAREN.sub("", name).rstrip("*+ ").strip()
        if new == name:
            return name
        name = new
