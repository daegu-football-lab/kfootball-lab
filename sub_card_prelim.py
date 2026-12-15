"""교체 카드 예비 계산 (발행용 아님, 문서 50번 기준)
비교: 대구 첫 교체 이후 구간에서 (A) 교체 투입 선수 vs (B) 그때까지 남은 선발 선수의 90분당 공격포인트.
추가시간: 실제 길이 컬럼이 없어 각 하프의 '마지막 이벤트 added 값'을 대리값(하한)으로 사용.
원본 CSV는 읽기만 하고, 결과는 data/raw/daegu2026/ 에 새 파일로 저장한다.
"""
import argparse
from datetime import date

import pandas as pd

RAW = "data/raw/daegu2026/"
MY = "대구FC"
FLOOR = (2, 5)  # [가정] 추가시간 최소값(전반, 후반) - 민감도 확인용, 실제 값 아님

# 출력 파일 이름표. 기본값 = 실행일+경기 수 (예: 1103_29g) → 재계산해도 이전 결과를 덮어쓰지 않는다.
ap_ = argparse.ArgumentParser(description="교체 카드 계산 (문서 50·76·102번)")
ap_.add_argument("--tag", help="출력 파일 이름표. 생략하면 MMDD_경기수g")
args = ap_.parse_args()

e = pd.read_csv(RAW + "events.csv", encoding="utf-8-sig")
l = pd.read_csv(RAW + "lineups.csv", encoding="utf-8-sig")
e["key"] = list(zip(e.half, e.minute, e.added, e.seq))   # 시간 순서 비교용


def clock(h, m, a, S1, S2, with_added):
    """경기 시계(분). with_added=False면 추가시간을 0으로 본다(기존 09번 방식)."""
    if h == 1:
        return min(m, 45) + (a if with_added else 0)
    base = 45 + (S1 if with_added else 0)
    return base + (min(max(m, 45), 90) - 45) + (a if with_added else 0)


rows, skipped = [], []
for mid, em in e.groupby("match_id"):
    subs = em[(em.team == MY) & (em.type == "sub")].sort_values("key")
    if subs.empty:
        skipped.append(mid); continue
    obs = {h: em[em.half == h].added.max() for h in (1, 2)}
    t0 = subs.iloc[0]
    t0_hma = (t0.half, t0.minute, t0.added)
    lm = l[(l.match_id == mid) & (l.team == MY)]

    # 퇴장(교체 아웃·레드) 시점
    exits = {r.player_out: r for r in subs.itertuples()}
    for r in em[(em.team == MY) & (em.type == "red")].itertuples():
        exits[r.player] = r
    # 공격포인트 (첫 교체 이후만)
    ga = em[(em.team == MY) & em.type.isin(["goal", "assist"]) & (em.key > t0.key)]

    def player_rows(group, name, start):
        ex = exits.get(name)
        out = []
        for mode, (S1, S2) in {"no_added": (0, 0), "obs_added": (obs[1], obs[2]),
                               "floor_added": (max(obs[1], FLOOR[0]), max(obs[2], FLOOR[1]))}.items():
            wa = mode != "no_added"
            st = clock(*start, S1, S2, wa)
            en = clock(ex.half, ex.minute, ex.added, S1, S2, wa) if ex is not None else (90 + (S1 + S2 if wa else 0))
            out.append(dict(match_id=mid, group=group, player=name, mode=mode, minutes=max(en - st, 0)))
        g = ga[(ga.player == name) & (ga.type == "goal")].shape[0]
        a = ga[(ga.player == name) & (ga.type == "assist")].shape[0]
        for o in out: o.update(goals=g, assists=a)
        return out

    # (B) 첫 교체 시점에 남아 있던 선발: 그 시점 이전/동시에 나간 선수 제외
    for name in lm[lm.started == 1].player:
        ex = exits.get(name)
        if ex is not None and (ex.half, ex.minute, ex.added) <= t0_hma:
            continue
        rows += player_rows("B_선발잔류", name, t0_hma)
    # (A) 교체 투입 선수
    for r in subs.itertuples():
        rows += player_rows("A_교체투입", r.player, (r.half, r.minute, r.added))

    # 매칭 안 된 공격포인트 점검
    names = set(lm[lm.started == 1].player) | set(subs.player)
    miss = ga[~ga.player.isin(names)]
    if len(miss): print("UNMATCHED", mid, miss[["type", "player"]].values.tolist())

d = pd.DataFrame(rows)
summ = (d.groupby(["mode", "group"])
          .agg(경기수=("match_id", "nunique"), 선수경기n=("player", "size"),
               출전분=("minutes", "sum"), 골=("goals", "sum"), 도움=("assists", "sum"))
          .reset_index())
summ["공격포인트"] = summ.골 + summ.도움
summ["AP_per90"] = (summ.공격포인트 / summ.출전분 * 90).round(3)
summ["골_per90"] = (summ.골 / summ.출전분 * 90).round(3)
summ["라벨"] = summ.공격포인트.map(lambda x: "표본 부족, 해석 안 함" if x < 5 else "")

# 0단계: 기존 참고값(전 경기 라인업 합계, 추가시간 제외) 재현
lm_all = l[l.team == MY]
base = []
for s, gname in [(0, "A_교체투입"), (1, "B_선발잔류")]:
    x = lm_all[lm_all.started == s]
    ap = x.goals.sum() + x.assists.sum()
    base.append(dict(mode="0_baseline_전경기", group=gname.replace("선발잔류", "선발(전체)"),
                     경기수=x.match_id.nunique(), 선수경기n=int((x.minutes > 0).sum()), 출전분=x.minutes.sum(),
                     골=x.goals.sum(), 도움=x.assists.sum(), 공격포인트=ap,
                     AP_per90=round(ap / x.minutes.sum() * 90, 3), 골_per90=round(x.goals.sum() / x.minutes.sum() * 90, 3),
                     라벨="표본 부족, 해석 안 함" if ap < 5 else ""))
out = pd.concat([pd.DataFrame(base), summ], ignore_index=True)
order = {"0_baseline_전경기": 0, "no_added": 1, "obs_added": 2, "floor_added": 3}
out = out.sort_values(["mode", "group"], key=lambda s: s.map(order) if s.name == "mode" else s)
tag = args.tag or f"{date.today():%m%d}_{e.match_id.nunique()}g"
out_path = RAW + f"sub_card_prelim_{tag}.csv"
out.to_csv(out_path, index=False, encoding="utf-8-sig")
print("saved:", out_path)

# 첫 교체 시점 분포 + 추가시간 대리값 분포 (참고)
fs = (e[(e.team == MY) & (e.type == "sub")].sort_values("key").groupby("match_id").first())
print("matches", e.match_id.nunique(), "skipped(no sub)", skipped)
print("first sub minute: median", fs.minute.median(), "min", fs.minute.min(), "max", fs.minute.max(),
      "| half-time(2,45):", ((fs.half == 2) & (fs.minute == 45)).sum())
obs_tbl = e.groupby(["match_id", "half"]).added.max().unstack()
print("obs added H1 mean %.2f zeros %d | H2 mean %.2f zeros %d" % (obs_tbl[1].mean(), (obs_tbl[1] == 0).sum(),
                                                                    obs_tbl[2].mean(), (obs_tbl[2] == 0).sum()))
# 첫 교체 이후 대구 공격포인트 전체 vs 집계 합 (누락 점검)
pd.set_option("display.width", 200)
print(out.to_string(index=False))
