"""[분석 #6] 시즌 전체 재계산. sub_card_prelim.py 의 계산을 그대로 불러 씁니다(발행용 숫자 확인용).

    python sub_card_season.py   -> output/daegu2026/sub_card_season.csv

29경기(R31까지) 값이 초안 숫자와 같은지 먼저 확인한 뒤, 정규리그 전체와 에드가 제외를 계산합니다.
플레이오프는 넣지 않습니다.
"""
import contextlib
import io
import runpy
import sys

import pandas as pd

_read = pd.read_csv
MODES = [("① 그대로", None), ("② 같은 시간대", "no_added"), ("③ +추가시간(기록)", "obs_added"),
         ("④ +추가시간(최소 가정)", "floor_added")]


def run(last_round, tag):
    def read(path, *a, **k):
        df = _read(path, *a, **k)
        if "match_id" in df.columns:
            df = df[df.match_id.str[-2:].astype(int) <= last_round]
        return df
    pd.read_csv, old = read, sys.argv
    sys.argv = ["sub_card_prelim.py", "--tag", tag]
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return runpy.run_path("sub_card_prelim.py")
    finally:
        pd.read_csv, sys.argv = _read, old


def table(g, scope, drop=None):
    d, l = g["d"], g["l"]
    l = l[l.team == "대구FC"]
    if drop:
        d, l = d[d.player != drop], l[l.player != drop]
    out = []
    for label, mode in MODES:
        vals = []
        for started, grp in [(0, "A_교체투입"), (1, "B_선발잔류")]:
            if mode is None:
                x = l[l.started == started]
                ap, mins = x.goals.sum() + x.assists.sum(), x.minutes.sum()
            else:
                x = d[(d["mode"] == mode) & (d.group == grp)]
                ap, mins = x.goals.sum() + x.assists.sum(), x.minutes.sum()
            vals += [int(ap), int(mins), ap / mins * 90]
        out.append(dict(범위=scope, 단계=label, 교체_AP=vals[0], 교체_분=vals[1], 교체_90당=round(vals[2], 3),
                        선발_AP=vals[3], 선발_분=vals[4], 선발_90당=round(vals[5], 3), 배수=round(vals[2] / vals[5], 2)))
    return out


old29 = run(31, "check29g")
full = run(34, "season32g")
rows = (table(old29, "29경기") + table(full, "32경기") + table(full, "32경기-에드가 제외", "에드가")
        + table(old29, "29경기-에드가 제외", "에드가"))
res = pd.DataFrame(rows)
res.to_csv("output/daegu2026/sub_card_season.csv", index=False, encoding="utf-8-sig")
print(res.to_string(index=False))

for name, g in [("29", old29), ("32", full)]:
    l, e = g["l"], g["e"]
    l = l[l.team == "대구FC"]
    s = l[l.started == 0]
    by = s.groupby("player")[["goals", "assists", "minutes"]].sum()
    by = by[(by.goals + by.assists) > 0].assign(ap=lambda t: t.goals + t.assists).sort_values(["ap", "goals"], ascending=False)
    fs = e[(e.team == "대구FC") & (e.type == "sub")].sort_values("key").groupby("match_id").first()
    goals = e[(e.team == "대구FC") & (e.type == "goal")]
    print(f"\n== {name}경기: 선수기록 골 합 {l.goals.sum()} (교체 {s.goals.sum()}, 도움 {s.assists.sum()}), "
          f"사건 골 {len(goals)}, 76분 이후 {((goals.half == 2) & (goals.minute >= 76)).sum()}")
    print(f"첫 교체 중앙값 {fs.minute.median()} 최소 {fs.minute.min()} 최대 {fs.minute.max()} 하프타임 {((fs.half == 2) & (fs.minute == 45)).sum()}")
    print(by.to_string())

new = full["e"]
new = new[(new.match_id.str[-2:].astype(int) > 31) & (new.team == "대구FC") & new.type.isin(["goal", "assist", "sub"])]
print("\n== R32~R34\n" + new[["match_id", "half", "minute", "type", "player", "player_out"]].to_string(index=False))
