"""[숫자 거르기 ②] 황재원 방향별 패스 비율 — 감독 교체 구간 비교 카드 1장 + 입력 검증.

왜 경기별(26칸)이 아니라 구간별(2칸)인가요?
  포털 이용 안내문이 '사전 허가 없는 복사·저장'을 금지합니다. 조회 횟수를 줄이고,
  공개하는 것은 원시 숫자가 아니라 비율(재가공)로 한정하기 위해 구간 비교로 설계했습니다.
숫자는 data/raw/daegu2026/player_pass_split_1019.csv (gitignore)에서 읽습니다.
입력이 어긋나면 그림을 만들지 않고 멈춥니다 (체크섬과 같은 발상).
실행: python card_pass_split.py   (결과: output/charts/card_pass_split_hwangjaewon.png)
"""
import csv
import sys
from pathlib import Path

import matplotlib.pyplot as plt

from src import card_style as cs

ROOT = Path(__file__).parent
CSV_PATH = ROOT / "data/raw/daegu2026/player_pass_split_1019.csv"
OUT = ROOT / "output/charts/card_pass_split_hwangjaewon.png"
PLAYER = "황재원"

# 포털 '패스' 탭은 같은 패스를 세 가지 방식으로 빠짐없이 나눕니다 (프로젝트 52번에서 확인).
# 그래서 각 묶음의 합은 항상 passes와 같아야 합니다.
GROUPS = {
    "방향(전진+횡+후방)": ["forward", "lateral", "backward"],
    "진영(공격+중앙+수비)": ["att_third", "mid_third", "def_third"],
    "거리(장+중+단)": ["long", "mid_range", "short"],
}
NUMERIC = ["minutes", "passes", "key", "forward", "lateral", "backward",
           "att_third", "mid_third", "def_third", "long", "mid_range", "short", "cross"]


def load():
    """'#'로 시작하는 주석 줄을 건너뛰고 숫자 칸을 정수로 바꿉니다."""
    with open(CSV_PATH, encoding="utf-8-sig") as f:
        lines = [ln for ln in f if not ln.startswith("#")]
    rows = list(csv.DictReader(lines))
    for r in rows:
        for k in NUMERIC:
            r[k] = int(r[k])
    return rows


def check(rows):
    """오류 문자열 목록을 돌려줍니다. 비어 있으면 통과."""
    errors = []
    for r in rows:
        for label, keys in GROUPS.items():
            total = sum(r[k] for k in keys)
            if total != r["passes"]:
                errors.append(f"{r['player']} {r['split']}: {label} 합 {total} != 패스 {r['passes']}")
    # 구간 두 개의 합이 시즌과 같은지 (선수별, 시즌 행과 두 구간이 모두 있을 때만)
    for name in {r["player"] for r in rows}:
        mine = {r["split"]: r for r in rows if r["player"] == name}
        if {"season", "김병수", "최성용"} <= mine.keys():
            for k in NUMERIC:
                if mine["김병수"][k] + mine["최성용"][k] != mine["season"][k]:
                    errors.append(f"{name}: 구간 합 != 시즌 ({k})")
    return errors


def pct(part, whole):
    return part / whole * 100


def draw(rows):
    a = next(r for r in rows if r["player"] == PLAYER and r["split"] == "김병수")
    b = next(r for r in rows if r["player"] == PLAYER and r["split"] == "최성용")
    back_a, back_b = pct(a["backward"], a["passes"]), pct(b["backward"], b["passes"])

    fig = cs.new_card(
        "숫자 거르기", "②", f"{PLAYER} 패스 방향",
        f"{PLAYER} 후방 패스 비율 {back_a:.1f}% → {back_b:.1f}%",
        "감독 교체 전(R1~8)과 후(R10~29), 패스를 전진·횡·후방으로 나눈 비율",
    )
    ax = fig.add_axes([0.30, 0.25, 0.64, 0.36])
    parts = [("전진", "forward", cs.MUTED), ("횡", "lateral", cs.TRACK), ("후방", "backward", cs.FOCUS)]
    for y, r in [(1, a), (0, b)]:
        left = 0
        for label, key, color in parts:
            w = pct(r[key], r["passes"])
            ax.barh(y, w, left=left, color=color, height=0.55, edgecolor=cs.SURFACE)
            text_color = "white" if key == "backward" else cs.TEXT_1
            ax.text(left + w / 2, y, f"{label} {w:.1f}%\n({r[key]})", ha="center", va="center",
                    fontsize=20, color=text_color, weight="bold")
            left += w
    ax.set_xlim(0, 100)
    ax.set_ylim(-0.5, 1.5)
    ax.set_yticks([1, 0])
    ax.set_yticklabels([
        f"김병수 R1~8\n{a['minutes']:,}분 · 패스 {a['passes']}",
        f"최성용 R10~29\n{b['minutes']:,}분 · 패스 {b['passes']}",
    ], fontsize=20, color=cs.TEXT_1)
    ax.set_xticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.tick_params(length=0)
    ax.set_facecolor(cs.SURFACE)

    fig.text(0.06, 0.17, "한계: 두 구간의 길이가 다름(784분 vs 1,746분) · 상대·경기 상황 미통제 · "
             "방향은 Bepro 각도 기준(정면 ±60° = 전진)", fontsize=17, color=cs.TEXT_2)
    fig.text(0.06, 0.125, "장성원(253분)·이림(285분)은 출전 시간이 짧아 비교에서 제외", fontsize=17, color=cs.TEXT_2)
    cs.add_footer(fig, "기준일: 2026-10-19 · K리그2 2026 · 출처: K리그 데이터포털 부가기록(Bepro11)")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT, dpi=100, facecolor=cs.SURFACE)
    plt.close(fig)
    return back_a, back_b


if __name__ == "__main__":
    data = load()
    errs = check(data)
    if errs:
        print("입력 검증 실패 — 그림을 만들지 않습니다:")
        print("\n".join("  - " + e for e in errs))
        sys.exit(1)
    print(f"입력 검증 통과 ({len(data)}행, 묶음 3종 + 구간합=시즌)")
    ba, bb = draw(data)
    print(f"후방 비율 {ba:.1f}% -> {bb:.1f}% / 저장: {OUT}")
