"""공통 학습 루프: 모든 알고리즘을 같은 조건(총 step, 평가 방식, 로그 형식)으로 학습한다.

    .venv/bin/python scripts/train.py --algo reinforce --reward redistribute --gamma 0.999 --seed 0

결과 (실험마다 폴더가 달라서 로컬·Colab이 동시에 push해도 충돌하지 않음)
- results/<이름>/config.json   실행 설정
- results/<이름>/episodes.csv  학습 에피소드마다 1줄 (탐색이 섞인 행동)
- results/<이름>/eval.csv      eval_interval step마다 탐색 없는(greedy) 정책으로 1판
- runs/<이름>/init.pt, best.pt, last.pt   체크포인트 (git 제외, 영상 만들 때 사용)
  <이름> = <algo>_<reward>_g<γ>_s<seed>[_<tag>]

보상 처리
- 학습: --reward에 따른 보상(original / redistribute / add) × reward_scale
- 평가·로그의 `return`: **항상 원래 게임 점수** (CLAUDE.md 조건)
- reward_scale(기본 0.01): 보상을 1/100로 줄여 신경망 출력·경사가 너무 커지지 않게 한다.
  양수 상수를 곱하는 것이라 최적 정책은 바뀌지 않는다.

에피소드가 eval_interval 경계를 넘는 그 에피소드가 끝난 뒤에 평가한다 (평가는 별도 환경).
결정적 환경(sticky action 끔)이라 greedy 정책의 평가는 1판이면 충분하다.
"""
import argparse
import json
import os
import sys
import time
from collections import defaultdict

import numpy as np
import torch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from skiing_rl.agents import AGENTS, make_agent  # noqa: E402
from skiing_rl.envs import make_env  # noqa: E402
from skiing_rl.utils import CSVLogger, set_seed  # noqa: E402

# 알고리즘이 돌려주는 학습 통계 (없는 알고리즘은 빈칸): 정책/Q 손실, 가치 손실, 정책 엔트로피, Q 평균, ε
STAT_FIELDS = ["loss", "loss_v", "entropy", "q_mean", "epsilon"]
EPISODE_FIELDS = ["episode", "step", "return", "train_return", "length", "gates_passed",
                  "missed_gates", "clock_sec", "wall_sec"] + STAT_FIELDS
EVAL_FIELDS = ["step", "episode", "return", "length", "gates_passed", "missed_gates",
               "clock_sec", "wall_sec"]


def parse_args(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--algo", choices=sorted(AGENTS), default="reinforce")
    p.add_argument("--reward", choices=["original", "redistribute", "add"], default="redistribute")
    p.add_argument("--gamma", type=float, default=0.999)
    p.add_argument("--lr", type=float, default=1e-4)
    p.add_argument("--hidden", type=int, nargs="+", default=[128, 128])
    p.add_argument("--lr-v", type=float, default=None,
                   help="가치망 학습률 (baseline, Actor-Critic). 기본 = lr × 2.5 (교재 비율)")
    # DQN 전용 (다른 알고리즘은 무시)
    p.add_argument("--buffer-size", type=int, default=100_000)
    p.add_argument("--batch-size", type=int, default=32)
    p.add_argument("--learning-starts", type=int, default=10_000)
    p.add_argument("--train-freq", type=int, default=4, help="몇 step마다 미니배치 갱신 1번")
    p.add_argument("--target-sync", type=int, default=10_000)
    p.add_argument("--eps-end", type=float, default=0.05)
    p.add_argument("--eps-decay-steps", type=int, default=200_000)
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--total-steps", type=int, default=2_000_000)
    p.add_argument("--eval-interval", type=int, default=50_000)
    p.add_argument("--reward-scale", type=float, default=0.01)
    p.add_argument("--gate-bonus", type=float, default=500.0)
    p.add_argument("--tag", default="", help="이름 끝에 붙일 말 (예: 튜닝 때 lr3e-4)")
    p.add_argument("--out-dir", default="results")
    p.add_argument("--ckpt-dir", default="runs")
    p.add_argument("--print-every", type=int, default=20, help="몇 에피소드마다 진행 상황 출력")
    return p.parse_args(argv)


def run_name(args):
    name = f"{args.algo}_{args.reward}_g{args.gamma}_s{args.seed}"
    return f"{name}_{args.tag}" if args.tag else name


def make_train_env(args):
    if args.reward == "original":
        return make_env(seed=args.seed)
    return make_env(seed=args.seed, gate_bonus=args.gate_bonus, reward_mode=args.reward)


def evaluate(agent, env):
    """탐색 없는 정책으로 1판. 반환값은 원래 게임 점수 (eval env는 보상 재정의 없음)."""
    state, _ = env.reset()
    total, length = 0.0, 0
    while True:
        state, r, term, trunc, info = env.step(agent.greedy(state))
        total += r
        length += 1
        if term or trunc:
            return total, length, info


def main(argv=None):
    args = parse_args(argv)
    torch.set_num_threads(1)  # 4개를 동시에 돌리므로 프로세스당 코어 1개
    set_seed(args.seed)

    name = run_name(args)
    out_dir = os.path.join(args.out_dir, name)
    ckpt_dir = os.path.join(args.ckpt_dir, name)
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(ckpt_dir, exist_ok=True)
    with open(os.path.join(out_dir, "config.json"), "w") as f:
        json.dump(vars(args), f, indent=2)

    env = make_train_env(args)
    eval_env = make_env(seed=args.seed)  # 평가는 항상 원래 보상
    agent = make_agent(args.algo, env.observation_space.shape[0], env.action_space.n,
                       gamma=args.gamma, lr=args.lr, hidden=tuple(args.hidden), lr_v=args.lr_v,
                       buffer_size=args.buffer_size, batch_size=args.batch_size,
                       learning_starts=args.learning_starts, train_freq=args.train_freq,
                       target_sync=args.target_sync, eps_end=args.eps_end,
                       eps_decay_steps=args.eps_decay_steps)

    ep_log = CSVLogger(os.path.join(out_dir, "episodes.csv"), EPISODE_FIELDS)
    eval_log = CSVLogger(os.path.join(out_dir, "eval.csv"), EVAL_FIELDS)

    def save(tag):
        torch.save({"agent": agent.state_dict(), "config": vars(args), "step": step},
                   os.path.join(ckpt_dir, f"{tag}.pt"))

    def run_eval():
        nonlocal best, last_eval_step
        last_eval_step = step
        ret, length, info = evaluate(agent, eval_env)
        eval_log.log(step=step, episode=episode, **{"return": ret}, length=length,
                     gates_passed=info["gates_passed"], missed_gates=info["missed_gates"],
                     clock_sec=info["clock_sec"], wall_sec=round(time.time() - t0, 1))
        save("last")
        if ret > best:
            best = ret
            save("best")
        print(f"[eval] step {step:>9,}  return {ret:>9.0f}  missed {info['missed_gates']:>2}  "
              f"best {best:.0f}", flush=True)

    step, episode, best, last_eval_step = 0, 0, -np.inf, -1
    t0 = time.time()
    save("init")  # 학습 전 정책 (영상: 학습 초기 vs 최종)
    run_eval()
    next_eval = args.eval_interval
    recent = []

    while step < args.total_steps:
        state, _ = env.reset()
        ret_orig = ret_train = 0.0
        length = 0
        stats = defaultdict(list)
        while True:
            action = agent.act(state)
            next_state, r, term, trunc, info = env.step(action)
            out = agent.observe(state, action, r * args.reward_scale, next_state, term, trunc)
            for k, v in (out or {}).items():
                stats[k].append(v)
            ret_orig += info.get("original_reward", r)  # 재정의 래퍼가 없으면 r이 곧 원래 보상
            ret_train += r
            state = next_state
            length += 1
            step += 1
            if term or trunc:
                break
        for k, v in (agent.end_episode() or {}).items():
            stats[k].append(v)
        episode += 1

        ep_log.log(episode=episode, step=step, **{"return": ret_orig}, train_return=ret_train,
                   length=length, gates_passed=info["gates_passed"],
                   missed_gates=info["missed_gates"], clock_sec=info["clock_sec"],
                   wall_sec=round(time.time() - t0, 1),
                   **{k: (np.mean(stats[k]) if stats[k] else "") for k in STAT_FIELDS})

        recent.append((ret_orig, info["missed_gates"]))
        if episode % args.print_every == 0:
            r_mean, m_mean = np.mean(recent, axis=0)
            sps = step / (time.time() - t0)
            print(f"ep {episode:>5}  step {step:>9,}  return {r_mean:>8.0f}  missed {m_mean:5.1f}  "
                  f"{sps:5.0f} step/s", flush=True)
            recent = []

        if step >= next_eval:
            run_eval()
            next_eval += args.eval_interval

    if last_eval_step != step:  # 마지막 정책도 평가 (방금 평가했으면 생략)
        run_eval()
    print(f"done: {name}  {step:,} steps  {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
