"""문서 연결 지도 확인 (docs/00_팀작업방식.md 6장). 관리: M

PR에서 바뀐 파일을 보고, 6장 "문서 연결 지도" 표에서 그 파일이 **원본**인 줄을 찾아
"따라 바뀌는 곳(누가)"을 알려 준다. 새 문서를 만들었으면 목차·연결 지도에 새 줄을 넣었는지도 본다.

- 알려 주기만 한다. 검사를 실패시키지 않는다 (항상 종료 코드 0).
- 표 줄은 실행할 때마다 문서에서 읽는다. 표에 새 줄이 생기면 그대로 따라간다.
  다만 "원본" 칸의 문서 이름(예: 화면설계서)을 파일로 바꾸는 표는 아래 DOC_NAMES에 있다.
  새 원본 문서가 생기면 여기에 한 줄 추가한다. (칸에 `planning/06`처럼 경로를 적으면 표만으로도 찾는다.)

실행 (저장소 맨 위 폴더에서):
    python .github/scripts/check_doc_links.py                 # develop과 비교 (origin/develop...HEAD)
    python .github/scripts/check_doc_links.py --base main      # 다른 브랜치와 비교
    python .github/scripts/check_doc_links.py --files docs/02_api-spec.md   # 파일을 직접 지정
CI(.github/workflows/ci.yml)는 결과를 PR 댓글로 단다.
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MAP_DOC = "docs/00_팀작업방식.md"
INDEX_DOC = "docs/README.md"
MARKER = "<!-- doc-links-check -->"

# 표에 적힌 문서 이름 → 파일(또는 폴더, 끝이 /). 긴 이름을 먼저 찾는다.
DOC_NAMES: dict[str, str] = {
    "화면설계서": "docs/planning/02_screen-design.md",
    "API 명세서": "docs/02_api-spec.md",
    "API 명세": "docs/02_api-spec.md",
    "데이터 약속": "docs/03_data-contract.md",
    "MVP 범위": "docs/planning/01_mvp-scope.md",
    "결정표": "docs/planning/03_api-decisions.md",
    "개인정보·동의 정책": "docs/planning/04_privacy-policy.md",
    "정책 문서": "docs/planning/04_privacy-policy.md",
    "루틴 분석 중복 판정 기준": "docs/planning/05_analysis-rule-comparison.md",
    "태그 B 표시 결정": "docs/planning/06_tag-b-display.md",
    "공통규칙": "docs/01_공통규칙.md",
    "문서 목차": INDEX_DOC,
    "이 표": MAP_DOC,
    "schema.sql": "backend/common/schema.sql",
    "build_db.py": "data/scripts/build_db.py",
    "화면 템플릿": "frontend/",
    "백엔드 코드": "backend/",
}


def run_git(*args: str) -> str:
    # core.quotepath=false: 한글 파일 이름을 "\355..."로 바꾸지 않고 그대로 받는다 (GitHub 검사 컴퓨터는 기본값이 바꿈)
    out = subprocess.run(["git", "-c", "core.quotepath=false", *args], cwd=ROOT, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip() or f"git {' '.join(args)} 실패")
    return out.stdout


def changed_files(base: str) -> tuple[list[str], list[str]]:
    """(바뀐 파일 전부, 새로 생긴 파일)."""
    text = run_git("diff", "--name-status", "--no-renames", f"{base}...HEAD")
    changed, added = [], []
    for line in text.splitlines():
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        status, path = parts[0], parts[-1]
        changed.append(path)
        if status.startswith("A"):
            added.append(path)
    return changed, added


def read_map() -> list[tuple[str, str, str]]:
    """6장 표의 줄: (무엇이 바뀌나, 원본(누가), 따라 바뀌는 곳(누가))."""
    text = (ROOT / MAP_DOC).read_text(encoding="utf-8")
    m = re.search(r"^## 6\..*?(?=^## 7\.)", text, flags=re.S | re.M)
    if not m:
        return []
    rows = []
    for line in m.group(0).splitlines():
        if not line.startswith("|") or line.startswith("|---"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 3 or cells[0] == "무엇이 바뀌나":
            continue
        rows.append((cells[0], cells[1], cells[2]))
    return rows


def files_in_cell(cell: str) -> set[str]:
    """칸 글자에 나오는 문서 이름·경로를 파일로 바꾼다."""
    found: set[str] = set()
    rest = cell
    for name in sorted(DOC_NAMES, key=len, reverse=True):
        if name in rest:
            found.add(DOC_NAMES[name])
            rest = rest.replace(name, " ")
    for frag in re.findall(r"(?:docs/)?planning/\d\d", cell):
        frag = frag if frag.startswith("docs/") else "docs/" + frag
        found.update(str(p.relative_to(ROOT)) for p in ROOT.glob(frag + "*.md"))
    return found


def touches(target: str, changed: list[str]) -> bool:
    if target.endswith("/"):
        return any(p.startswith(target) for p in changed)
    return target in changed


def plain(cell: str) -> str:
    return re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", cell).replace("**", "")


def build_report(changed: list[str], added: list[str]) -> tuple[str, bool]:
    """(마크다운 글, 알릴 것이 있는지)."""
    rows = read_map()
    hits = []  # (무엇, 원본 칸, 따라가는 칸, 이 PR에서 바뀐 원본 파일들, 따라가는 파일 중 같이 바뀐 것, 안 바뀐 것)
    for what, origin, follow in rows:
        if what.replace("**", "") == "새 문서를 만듦":
            continue  # 아래에서 따로 본다
        # "원본 → 결정되면 결정표"처럼 화살표 뒤는 나중에 옮겨 갈 곳이라 원본으로 보지 않는다
        origin_files = files_in_cell(origin.split("→")[0])
        changed_origin = sorted(f for f in origin_files if touches(f, changed))
        if not changed_origin:
            continue
        follow_files = files_in_cell(follow) - origin_files
        done = sorted(f for f in follow_files if touches(f, changed))
        todo = sorted(f for f in follow_files if not touches(f, changed))
        hits.append((what, origin, follow, changed_origin, done, todo))

    new_docs = [p for p in added if p.startswith("docs/") and p.endswith(".md") and not p.startswith("docs/team/")]

    lines = [MARKER, "## 📎 문서 연결 지도 확인", ""]
    if not hits and not new_docs:
        lines.append("이 PR에는 문서 연결 지도(`docs/00_팀작업방식.md` 6장)의 원본 문서 변경이 없어요. 따로 맞출 문서는 없어요.")
        return "\n".join(lines) + "\n", False

    lines.append("이 PR에서 **원본 문서**가 바뀌었어요. 아래 \"따라 바뀌는 곳\"도 맞춰야 하는지 확인해 주세요.")
    lines.append("다른 사람 문서라면 직접 고치지 말고 **내 요청함**에 적어요 (6장 \"바뀔 때 순서\").")
    lines.append("")
    for what, origin, follow, changed_origin, done, todo in hits:
        lines.append(f"### {plain(what)}")
        lines.append(f"- 바뀐 원본: {', '.join(f'`{f}`' for f in changed_origin)} — {plain(origin)}")
        lines.append(f"- 따라 바뀌는 곳: {plain(follow)}")
        if done:
            lines.append(f"  - ✅ 이 PR에서 같이 바뀜: {', '.join(f'`{f}`' for f in done)}")
        if todo:
            lines.append(f"  - ⬜ 이 PR에서 안 바뀜: {', '.join(f'`{f}`' for f in todo)}")
        lines.append("")

    if new_docs:
        lines.append("### 새 문서를 만듦")
        lines.append(f"- 새 문서: {', '.join(f'`{f}`' for f in new_docs)}")
        for doc, label in ((INDEX_DOC, "문서 목차 `docs/README.md`"), (MAP_DOC, "문서 연결 지도 `docs/00_팀작업방식.md` 6장")):
            mark = "✅ 이 PR에서 바뀜" if doc in changed else "⬜ 이 PR에서 안 바뀜 — 새 줄 하나 추가"
            lines.append(f"  - {label}: {mark}")
        lines.append("- 맨 위에 담당(만든 사람)을 적고, 작업 기록에도 남겨요 (`docs/README.md` \"문서를 고치거나 추가할 때\").")
        lines.append("")

    lines.append("<sub>자동으로 단 댓글이에요 (`.github/scripts/check_doc_links.py`). 알려 주기만 하고 머지를 막지 않아요. "
                 "✅/⬜는 파일이 바뀌었는지만 봐요 — 내용이 맞는지는 사람이 확인해요.</sub>")
    return "\n".join(lines) + "\n", True


def main() -> int:
    parser = argparse.ArgumentParser(description="문서 연결 지도 확인")
    parser.add_argument("--base", default="origin/develop", help="비교할 브랜치 (기본 origin/develop)")
    parser.add_argument("--files", nargs="*", help="바뀐 파일을 직접 지정 (git 비교 대신)")
    parser.add_argument("--out", help="결과 마크다운을 이 파일에 저장")
    args = parser.parse_args()

    try:
        if args.files is not None:
            changed = list(args.files)
            added = [p for p in changed if not (ROOT / p).exists() or not run_git("ls-files", p).strip()]
        else:
            changed, added = changed_files(args.base)
        report, _ = build_report(changed, added)
    except Exception as e:  # 알려 주기만 하는 도구라 실패해도 검사를 막지 않는다
        report = f"{MARKER}\n## 📎 문서 연결 지도 확인\n\n확인하지 못했어요: {e}\n"

    if args.out:
        Path(args.out).write_text(report, encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
