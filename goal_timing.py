"""대구FC 득점·실점 15분 구간 분포 (events.csv만 읽는 독립 스크립트)

실행 (kfootball-lab 폴더에서):
    python goal_timing.py --inspect   # 1) 열 이름 확인용 (처음 한 번)
    python goal_timing.py             # 2) 집계 + 차트 생성

설계 원칙: 숫자와 차트만 만든다. 해석은 사람이 쓴다.
"""
import re
import sys
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

# ───────────── 설정: 실제 events.csv에 맞게 여기만 고친다 ─────────────
EVENTS_CSV = Path("data/raw/daegu2026/events.csv")
OUT_DIR = Path("output/daegu2026")
TEAM_KEYWORD = "대구"            # team 열에서 '우리 팀'을 찾는 글자
COL_MATCH = "match_id"
COL_TEAM = "team"
COL_TYPE = "type"
COL_MIN = "minute"               # 45, "45+2", "90+3" 모두 처리
GOAL_TYPES = {"goal"}            # 일반 골을 뜻하는 값 (--inspect로 확인함)
OWN_GOAL_TYPES = {"own_goal"}    # 자책골을 뜻하는 값 (--inspect로 확인함)
OWN_GOAL_TEAM_IS_OWNER = True    # True: team 열 = 자책골을 넣은 선수의 소속팀
EXPECT = (48, 35)                # 검증값: (대구 득점, 대구 실점). 모르면 None
# ────────────────────────────────────────────────────────────────

LABELS = ["0-15", "16-30", "31-45+", "46-60", "61-75", "76-90+"]
SOURCE = "본 분석에 사용된 데이터의 저작권 및 소유권은 한국프로축구연맹(K LEAGUE)에 있습니다."


def base_minute(value) -> int:
    """'45+2' -> 45, 47 -> 47. 추가시간은 해당 전·후반의 마지막 구간에 넣는다."""
    m = re.match(r"\s*(\d+)", str(value))
    if not m:
        raise ValueError(f"분을 읽을 수 없음: {value!r}")
    return int(m.group(1))


def bin_index(minute: int) -> int:
    if minute <= 15:
        return 0
    if minute <= 30:
        return 1
    if minute <= 45:
        return 2
    if minute <= 60:
        return 3
    if minute <= 75:
        return 4
    return 5  # 76분 이후 + 90분 초과(추가시간) 포함


def inspect(df: pd.DataFrame) -> None:
    print("열 이름:", list(df.columns))
    print(df.head(5).to_string())
    for col in (COL_TYPE, COL_TEAM):
        if col in df.columns:
            print(f"\n[{col}] 값 목록:", sorted(df[col].dropna().astype(str).unique())[:30])


def main() -> None:
    df = pd.read_csv(EVENTS_CSV, encoding="utf-8-sig")
    if "--inspect" in sys.argv:
        inspect(df)
        return

    missing = [c for c in (COL_MATCH, COL_TEAM, COL_TYPE, COL_MIN) if c not in df.columns]
    if missing:
        print(f"설정한 열이 없습니다: {missing}")
        print("--inspect로 실제 열 이름을 확인한 뒤 위쪽 설정을 고치세요.")
        sys.exit(1)

    n_games = df[COL_MATCH].nunique()
    is_ours = df[COL_TEAM].astype(str).str.contains(TEAM_KEYWORD)
    t = df[COL_TYPE].astype(str)
    goals = df[t.isin(GOAL_TYPES)].copy()
    own = df[t.isin(OWN_GOAL_TYPES)].copy()

    # 득점/실점 방향 결정
    goals["side"] = is_ours[goals.index].map({True: "득점", False: "실점"})
    # 자책골: team이 '넣은 선수의 소속팀'이면 그 팀의 실점이다
    own_ours = is_ours[own.index]
    own["side"] = (~own_ours if OWN_GOAL_TEAM_IS_OWNER else own_ours).map(
        {True: "득점", False: "실점"}
    )
    allg = pd.concat([goals, own])
    allg["bin"] = allg[COL_MIN].map(base_minute).map(bin_index)

    table = (
        allg.groupby(["bin", "side"]).size().unstack(fill_value=0)
        .reindex(range(6), fill_value=0)
        .reindex(columns=["득점", "실점"], fill_value=0)
    )
    table.index = LABELS
    total_for, total_against = int(table["득점"].sum()), int(table["실점"].sum())

    print(f"경기 수 {n_games} / 득점 {total_for} / 실점 {total_against} (자책골 {len(own)}건 포함)")
    print(table.to_string())
    if EXPECT and (total_for, total_against) != EXPECT:
        print(f"\n[경고] 합계가 기대값 {EXPECT}와 다릅니다. 자책골 방향(OWN_GOAL_TEAM_IS_OWNER)과 "
              "GOAL_TYPES 값을 확인하세요. 이 차트는 아직 쓰면 안 됩니다.")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    table.to_csv(OUT_DIR / "goal_timing.csv", encoding="utf-8-sig")
    draw_chart(table, n_games, total_for, total_against)


def draw_chart(table: pd.DataFrame, n_games: int, tf: int, ta: int) -> None:
    plt.rcParams["font.family"] = ["Malgun Gothic", "NanumGothic", "AppleGothic", "sans-serif"]
    plt.rcParams["axes.unicode_minus"] = False
    fig, ax = plt.subplots(figsize=(9, 5.2))
    x = range(6)
    w = 0.38
    b1 = ax.bar([i - w / 2 for i in x], table["득점"], w, label="득점", color="#2a6fbb")
    b2 = ax.bar([i + w / 2 for i in x], table["실점"], w, label="실점", color="#e08a1e")
    for bars in (b1, b2):
        ax.bar_label(bars, padding=2, fontsize=10)
    ax.set_xticks(list(x))
    ax.set_xticklabels(LABELS)
    ax.set_xlabel("경기 시간(분)  ※ 추가시간은 전·후반 마지막 구간에 포함")
    ax.set_ylabel("골 수")
    ax.set_title(f"대구FC 시간대별 득점·실점 (n={n_games}경기, 득점 {tf} / 실점 {ta})", fontsize=13)
    ax.legend(frameon=False)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, 0.01, "한계: 구간당 골이 10개 안팎이라 우연의 영향이 큽니다.   " + SOURCE,
             fontsize=7.5, color="#555")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(OUT_DIR / "goal_timing.png", dpi=150)
    print(f"저장: {OUT_DIR / 'goal_timing.png'}")


if __name__ == "__main__":
    main()
