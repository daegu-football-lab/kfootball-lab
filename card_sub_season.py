"""분석 #6 카드: 교체 vs 선발 90분당 공격포인트 배수를 '거르는 단계'별로 보여 준다.
입력: data/raw/daegu2026/sub_card_prelim_season32g.csv (sub_card_season.py 결과, 정규리그 32경기)
규칙: 제목은 사실만(해석 금지), 파랑 강조는 1개, 입력 검산 통과 시에만 그림을 만든다.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, "src")
import card_style as cs  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

CSV = Path("data/raw/daegu2026/sub_card_prelim_season32g.csv")
OUTS = [Path("output/charts/card_06_sub_filter_season.png")]
EXTRA = Path("../blog-automation/drafts/images/2026-12-11/01.png")  # 있으면 같이 저장

STEPS = [("① 그대로 계산", "0_baseline_전경기"), ("② 같은 시간대만", "no_added"),
         ("③ + 추가시간(기록)", "obs_added"), ("④ + 추가시간(최소 가정)", "floor_added")]


def load():
    d = pd.read_csv(CSV, encoding="utf-8-sig")
    out = []
    for label, mode in STEPS:
        a = d[(d["mode"] == mode) & d["group"].str.startswith("A")].iloc[0]
        b = d[(d["mode"] == mode) & d["group"].str.startswith("B")].iloc[0]
        # 반올림 전 값으로 계산 (csv의 AP_per90은 반올림된 값)
        ra = a["공격포인트"] / a["출전분"] * 90
        rb = b["공격포인트"] / b["출전분"] * 90
        out.append(dict(label=label, a=ra, b=rb, ratio=ra / rb, a_r=a["AP_per90"], b_r=b["AP_per90"]))
    return out


def check(rows):
    errs = []
    for r in rows:
        if abs(r["a"] - r["a_r"]) > 0.0006 or abs(r["b"] - r["b_r"]) > 0.0006:
            errs.append(f"{r['label']}: csv 반올림값과 재계산값 불일치")
    if [round(r["ratio"], 2) for r in rows][0] != 2.74:
        errs.append("① 배수가 2.74가 아님(원고 숫자와 다름)")
    return errs


def draw(rows):
    fig = cs.new_card("숫자 거르기", "⑥", "교체 선수 공격포인트",
                      f"교체 ÷ 선발 배수 {rows[0]['ratio']:.2f}배 → {rows[-1]['ratio']:.2f}배",
                      "90분당 공격포인트(골+도움). 단계마다 비교 조건을 하나씩 바로잡음", sub_size=22)
    ax = fig.add_axes([0.34, 0.24, 0.60, 0.42])
    n = len(rows)
    for i, r in enumerate(rows):
        y = n - 1 - i
        color = cs.FOCUS if i == n - 1 else cs.MUTED
        ax.barh(y, r["ratio"], color=color, height=0.58)
        ax.text(r["ratio"] + 0.05, y, f"{r['ratio']:.2f}배", va="center", fontsize=26,
                color=cs.TEXT_1, weight="bold")
        ax.text(-0.06, y, r["label"], va="center", ha="right", fontsize=22, color=cs.TEXT_1)
        ax.text(-0.06, y - 0.30, f"교체 {r['a']:.3f} · 선발 {r['b']:.3f}", va="center", ha="right",
                fontsize=16, color=cs.TEXT_2)
    ax.axvline(1, color=cs.TEXT_3, lw=2, ls=(0, (4, 4)))
    ax.text(1, n - 0.32, "1배(차이 없음)", ha="center", fontsize=17, color=cs.TEXT_2)
    ax.set_xlim(0, 3.5)
    ax.set_ylim(-0.6, n - 0.2)
    ax.axis("off")
    cs.add_footer(fig, "기준일: 2026-11-29(정규리그 종료) · 대구FC 32경기 · 출처: K리그 공식 기록(kleague.com)", size=18)
    for p in OUTS + ([EXTRA] if EXTRA.parent.parent.parent.exists() else []):
        p.parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(p, dpi=100, facecolor=cs.SURFACE)
        print("저장:", p)
    plt.close(fig)


if __name__ == "__main__":
    rows = load()
    for r in rows:
        print(f"{r['label']}: 교체 {r['a']:.4f} / 선발 {r['b']:.4f} = {r['ratio']:.4f}")
    errs = check(rows)
    if errs:
        print("검증 실패:", *errs, sep="\n - "); sys.exit(1)
    draw(rows)
