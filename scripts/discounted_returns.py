"""간단한 정책들의 할인 수익 G₀를 γ와 보상 방식별로 계산한다 (학습 없음, 약 10초).

질문: "학습 목표(할인 수익)로 본 정책 순위"가 "실제 게임 점수 순위"와 같은가?
- 원래 보상 + γ<1: 게이트 벌점이 마지막에 한꺼번에 오므로 할인되어 작아진다.
  → 5분 동안 멈춰 있는 정책(시간 초과, 벌점 없음)이 무작위보다 좋게 계산될 수 있다.
- redistribute: 벌점을 게이트 시점으로 옮겨서 할인의 영향이 작다.

    .venv/bin/python scripts/discounted_returns.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from skiing_rl.envs import make_env  # noqa: E402
from skiing_rl.utils import CSVLogger  # noqa: E402

GAMMAS = [0.99, 0.999, 0.9999, 1.0]
SCALE = 0.01  # scripts/train.py의 reward_scale과 같게
POLICIES = {
    "straight": lambda env: 0,       # NOOP
    "always_left": lambda env: 2,    # 옆으로 돌아 멈춤 → 5분 시간 초과
    "always_right": lambda env: 1,
    "random": lambda env: env.action_space.sample(),
}


def discounted(rewards, gamma):
    return float(sum(r * gamma ** t for t, r in enumerate(rewards)))


def main():
    fields = ["policy", "seed", "score", "length", "missed_gates"] + \
        [f"G0_{mode}_g{g}" for mode in ("original", "redistribute") for g in GAMMAS]
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    log = CSVLogger(os.path.join(root, "results", "discounted_returns.csv"), fields)
    for name, policy in POLICIES.items():
        for seed in range(5 if name == "random" else 1):
            env = make_env(seed=seed, gate_bonus=500, reward_mode="redistribute")
            env.reset(seed=seed)
            orig, redis = [], []
            while True:
                _, r, term, trunc, info = env.step(policy(env))
                orig.append(info["original_reward"] * SCALE)
                redis.append(r * SCALE)
                if term or trunc:
                    break
            row = {"policy": name, "seed": seed, "score": sum(orig) / SCALE,
                   "length": len(orig), "missed_gates": info["missed_gates"]}
            for g in GAMMAS:
                row[f"G0_original_g{g}"] = round(discounted(orig, g), 2)
                row[f"G0_redistribute_g{g}"] = round(discounted(redis, g), 2)
            log.log(**row)
            print(row)


if __name__ == "__main__":
    main()
