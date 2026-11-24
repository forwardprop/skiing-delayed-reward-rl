"""Baselines for Atari Skiing: random policy and "go straight" (always NOOP).

Every learned agent is compared against these two scores.
The final (last-step) reward is logged separately because it holds the
missed-gate penalty, which is the delayed part of the reward.

    python scripts/random_baseline.py --episodes 10
"""
import argparse
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from skiing_rl.envs import make_env  # noqa: E402
from skiing_rl.utils import CSVLogger, set_seed  # noqa: E402

POLICIES = {
    "random": lambda env: env.action_space.sample(),
    "straight": lambda env: 0,  # NOOP: never turn
}


def run_episode(env, policy):
    env.reset()
    total, steps = 0.0, 0
    while True:
        _, r, term, trunc, info = env.step(policy(env))
        total += r
        steps += 1
        if term or trunc:
            return total, steps, r, info


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--episodes", type=int, default=10)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", default="results/random_baseline.csv")
    args = p.parse_args()

    set_seed(args.seed)
    env = make_env(obs_type="ram", seed=args.seed)
    fields = ["policy", "episode", "return", "steps", "time_reward", "final_penalty",
              "gates_passed", "missed_gates", "clock_sec"]
    logger = CSVLogger(args.out, fields)

    for name, policy in POLICIES.items():
        # "straight" is deterministic (same course, no randomness), so one episode is enough
        n = args.episodes if name == "random" else 1
        returns, missed = [], []
        for ep in range(n):
            total, steps, last_r, info = run_episode(env, policy)
            returns.append(total)
            missed.append(info["missed_gates"])
            logger.log(policy=name, episode=ep, **{"return": total}, steps=steps,
                       time_reward=total - last_r, final_penalty=last_r,
                       gates_passed=info["gates_passed"], missed_gates=info["missed_gates"],
                       clock_sec=info["clock_sec"])
            print(f"[{name}] episode {ep}: return {total:.0f}, steps {steps}, "
                  f"missed gates {info['missed_gates']}, final penalty {last_r:.0f}")
        print(f"[{name}] mean return {np.mean(returns):.1f} +- {np.std(returns):.1f}, "
              f"mean missed gates {np.mean(missed):.1f} / 20\n")


if __name__ == "__main__":
    main()
