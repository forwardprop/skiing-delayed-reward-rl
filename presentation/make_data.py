"""발표 슬라이드의 그래프 데이터를 results/에서 계산해 presentation/data.json으로 저장한다.
    .venv/bin/python presentation/make_data.py
그래프는 PowerPoint 기본 차트로 그리므로(편집 가능), 여기서는 숫자만 만든다.
"""
import csv, glob, json, os
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda *p: os.path.join(ROOT, "results", *p)
ALGOS = ["reinforce", "reinforce_baseline", "actor_critic", "a2c", "ppo", "dqn"]
BIN = 50_000  # 학습 곡선 구간 (analyze.py와 같음)
EDGES = np.arange(0, 2_000_000 + BIN, BIN)


def episodes(run):
    with open(R(run, "episodes.csv")) as f:
        return list(csv.DictReader(f))


def binned(rows, key):
    s = np.array([float(r["step"]) for r in rows])
    v = np.array([float(r[key]) if r[key] != "" else np.nan for r in rows])
    idx = np.digitize(s, EDGES) - 1
    return [float(np.nanmean(v[idx == i])) if np.any(idx == i) else None for i in range(len(EDGES) - 1)]


def seed_mean(curves):
    a = np.array([[np.nan if x is None else x for x in c] for c in curves])
    return [None if np.isnan(x) else round(float(x), 3) for x in np.nanmean(a, axis=0)]


out = {"x": [round((e + BIN / 2) / 1e6, 3) for e in EDGES[:-1]]}

# 1) 학습 곡선 (γ 0.999, seed 1~10 평균, 원래 게임 점수)
out["curve"] = {}
for rw in ("original", "redistribute"):
    out["curve"][rw] = {}
    for a in ALGOS:
        runs = [os.path.basename(d) for d in glob.glob(R(f"{a}_{rw}_g0.999_s*")) if os.path.basename(d).split("_s")[-1].isdigit()]
        out["curve"][rw][a] = [round(v) if v is not None else None for v in seed_mean([binned(episodes(r), "return") for r in runs])]

# 2) 엔트로피 곡선 (정책 경사 계열, redistribute γ 0.999)
out["entropy"] = {}
for a in ALGOS[:-1]:
    runs = [os.path.basename(d) for d in glob.glob(R(f"{a}_redistribute_g0.999_s*")) if os.path.basename(d).split("_s")[-1].isdigit()]
    out["entropy"][a] = seed_mean([binned(episodes(r), "entropy") for r in runs])

# 3) 보상 시간축 예시: 직진 정책 1판의 step별 원래 보상 (gymnasium으로 직접 실행)
import sys
sys.path.insert(0, ROOT)
from skiing_rl.envs import make_env
env = make_env()
env.reset(seed=0)
rewards = []
while True:
    _, r, term, trunc, info = env.step(0)
    rewards.append(r)
    if term or trunc:
        break
out["straight_rewards"] = rewards

with open(os.path.join(ROOT, "presentation", "data.json"), "w") as f:
    json.dump(out, f)
print("steps", len(rewards), "sum", sum(rewards), "last", rewards[-3:])
print({k: out["entropy"][k][::8] for k in out["entropy"]})
