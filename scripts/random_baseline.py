"""Random-policy baseline for Atari Skiing.

Every learned agent is compared against this score.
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


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--episodes", type=int, default=10)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--out", default="results/random_baseline.csv")
    args = p.parse_args()

    set_seed(args.seed)
    env = make_env(obs_type="ram", seed=args.seed)
    logger = CSVLogger(args.out, ["episode", "return", "steps", "time_reward", "final_penalty"])

    returns = []
    for ep in range(args.episodes):
        env.reset()
        total, steps, last_r = 0.0, 0, 0.0
        while True:
            _, r, term, trunc, _ = env.step(env.action_space.sample())
            total += r
            steps += 1
            last_r = r
            if term or trunc:
                break
        returns.append(total)
        logger.log(episode=ep, **{"return": total}, steps=steps,
                   time_reward=total - last_r, final_penalty=last_r)
        print(f"episode {ep}: return {total:.0f}, steps {steps}, final penalty {last_r:.0f}")

    print(f"mean return over {args.episodes} episodes: {np.mean(returns):.1f} +- {np.std(returns):.1f}")


if __name__ == "__main__":
    main()
