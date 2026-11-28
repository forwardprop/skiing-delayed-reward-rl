"""강건성 평가 (학습 없음): 학습된 정책이 "코스를 외운 것"인지 확인한다 (STUDY 11절 #3).

    .venv/bin/python scripts/eval_robust.py runs/*/best.pt --episodes 20 -j 4
    .venv/bin/python scripts/eval_robust.py runs/dqn_*/best.pt --out results/robust/dqn.csv

왜 필요한가
- 학습은 sticky action을 끈 결정적 환경(매번 같은 코스, 같은 시작) → 정책이 "몇 번째 step에 왼쪽"처럼
  행동 순서를 외웠을 수도 있음. 그러면 조금만 흔들어도 무너진다
- Skiing은 코스가 하나뿐이라 "새 맵"으로는 못 시험함 → 대신 같은 코스에서 실행을 흔든다

평가 조건 (모두 greedy 정책, 원래 게임 점수)
- det      : 학습과 같은 조건 (결정적이라 1판이면 충분)
- sticky   : sticky action 25% — 매 step 25% 확률로 에이전트 행동 대신 직전 행동이 실행됨 (ALE v5 기본값)
- noop     : 시작 전에 0~30 step 동안 NOOP(직진) → 같은 코스를 다른 위치·타이밍에서 시작
- both     : sticky + noop
- shuffle15, shuffle30 : **처음 보는 코스** — 물체(게이트·나무)가 나타날 때마다 x를 ±15 / ±30 픽셀 안에서
             무작위로 옮김 (CourseShuffle, 2026-11-28 추가). 판마다 다른 코스, 모든 체크포인트가 같은 20개 코스
기준선: 직진(항상 NOOP)은 sticky·noop에 영향을 거의 안 받음 → 외운 정책이 흔들리면 직진(−9,013)보다 아래로 떨어짐

출력: CSV (체크포인트 × 조건마다 1줄: 평균 ± 표준편차, 놓친 게이트, 시간 초과 비율)
"""
import argparse
import csv
import multiprocessing as mp
import os
import sys

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from skiing_rl.envs import make_env  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from record_video import ckpt_obs_type, load_agent  # noqa: E402  (체크포인트 → 에이전트, 영상 녹화와 같은 함수)

CONDITIONS = {  # 이름: (sticky 확률, 시작 전 NOOP 최대 step 수, 코스 섞기 폭 — None이면 원래 코스)
    "det": (0.0, 0, None),
    "sticky": (0.25, 0, None),
    "noop": (0.0, 30, None),
    "both": (0.25, 30, None),
    "shuffle15": (0.0, 0, 15),
    "shuffle30": (0.0, 0, 30),
}
NOOP = 0
TIMEOUT = -30000  # 시간 초과(4,507 step)로 끝난 판의 점수


def play(agent, env, seed, max_noop, rng):
    """한 판. agent=None이면 직진(항상 NOOP) 기준선."""
    state, _ = env.reset(seed=seed)  # 코스 섞기면 이 seed가 코스를 정함
    total, info = 0.0, {}
    for _ in range(rng.integers(0, max_noop + 1) if max_noop else 0):  # 시작 전 무작위 대기
        state, r, term, trunc, info = env.step(NOOP)
        total += r
    while True:
        action = NOOP if agent is None else agent.greedy(state)
        state, r, term, trunc, info = env.step(action)
        total += r
        if term or trunc:
            return total, info["missed_gates"]


def evaluate(task):
    """(체크포인트 경로 또는 'straight', 조건 이름, 판 수) → 결과 dict. 프로세스 하나에서 실행."""
    ckpt_path, cond, episodes = task
    torch.set_num_threads(1)  # 프로세스 여러 개를 동시에 돌리므로 각자 코어 1개만
    sticky, max_noop, shuffle = CONDITIONS[cond]
    obs_type = "ram" if ckpt_path == "straight" else ckpt_obs_type(ckpt_path)
    env = make_env(obs_type=obs_type, sticky=sticky, course_shuffle=shuffle)  # 원래 보상 (보상 재정의 없음)
    if ckpt_path == "straight":
        agent, name, step = None, "straight", 0
    else:
        agent, ckpt = load_agent(ckpt_path, env)
        name = f"{os.path.basename(os.path.dirname(ckpt_path))}/{os.path.splitext(os.path.basename(ckpt_path))[0]}"
        step = ckpt["step"]
    n = 1 if cond == "det" else episodes  # det는 결정적이라 매번 같은 결과
    rng = np.random.default_rng(1000)     # 대기 step 수 — 모든 체크포인트가 같은 순서의 대기를 받음
    scores, missed = [], []
    for i in range(n):
        s, m = play(agent, env, seed=1000 + i, max_noop=max_noop, rng=rng)  # 평가 seed는 학습 seed와 겹치지 않게
        scores.append(s)
        missed.append(m)
    env.close()
    scores = np.array(scores)
    return {"run": name, "step": step, "condition": cond, "episodes": n,
            "mean": round(scores.mean()), "std": round(scores.std()), "min": round(scores.min()),
            "max": round(scores.max()), "missed": round(float(np.mean(missed)), 1),
            "timeout_rate": round(float(np.mean(scores <= TIMEOUT + 1e-6)), 2)}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("ckpts", nargs="+", help="runs/<실험 이름>/best.pt 등")
    p.add_argument("--episodes", type=int, default=20, help="흔드는 조건마다 몇 판")
    p.add_argument("--conditions", nargs="+", default=["det", "sticky", "noop", "both"], choices=list(CONDITIONS))
    p.add_argument("-j", "--jobs", type=int, default=4)
    p.add_argument("--out", default="results/robust/robust.csv")
    a = p.parse_args()

    tasks = [(c, cond, a.episodes) for c in ["straight"] + a.ckpts for cond in a.conditions]
    with mp.Pool(a.jobs) as pool:
        rows = pool.map(evaluate, tasks, chunksize=1)

    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    with open(a.out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

    # 터미널: 체크포인트마다 한 줄, 조건별 평균 (놓침)
    print(f"{'run':55s} " + " ".join(f"{c:>16s}" for c in a.conditions))
    for run in dict.fromkeys(r["run"] for r in rows):
        cells = {r["condition"]: r for r in rows if r["run"] == run}
        print(f"{run:55s} " + " ".join(f"{cells[c]['mean']:>9} ({cells[c]['missed']:>4})" for c in a.conditions))
    print(f"→ {a.out}")


if __name__ == "__main__":
    main()
