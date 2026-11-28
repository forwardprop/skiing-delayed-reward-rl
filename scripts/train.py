"""공통 학습 루프: 모든 알고리즘을 같은 조건(총 step, 평가 방식, 로그 형식)으로 학습한다.

    .venv/bin/python scripts/train.py --algo reinforce --reward redistribute --gamma 0.999 --seed 0

결과 (실험마다 폴더가 달라서 로컬·Colab이 동시에 push해도 충돌하지 않음)
- results/<이름>/config.json   실행 설정
- results/<이름>/episodes.csv  학습 에피소드마다 1줄 (탐색이 섞인 행동)
- results/<이름>/eval.csv      eval_interval step마다 탐색 없는(greedy) 정책으로 1판
- results/<이름>/summary.json  끝까지 학습했을 때만 생김 (완료 표시)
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
from skiing_rl.agents import AGENTS, MULTI_ENV_OK, make_agent  # noqa: E402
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
    # A2C / PPO 전용
    p.add_argument("--num-envs", type=int, default=None,
                   help="동시에 돌릴 환경 수. 기본: a2c·ppo 8, 나머지 1 (나머지는 1만 허용)")
    p.add_argument("--rollout", type=int, default=None,
                   help="몇 개의 경험을 모아 갱신할지. 기본: ppo 1024, a2c 128")
    p.add_argument("--epochs", type=int, default=4, help="PPO: 모은 경험을 몇 번 재사용할지")
    p.add_argument("--minibatch", type=int, default=256)
    p.add_argument("--clip", type=float, default=0.2, help="PPO clip ε")
    p.add_argument("--ent-coef", type=float, default=0.0,
                   help="a2c·ppo 엔트로피 보너스 β (기본 0 = 강의 그대로, 별첨 진단용)")
    p.add_argument("--obs", choices=["ram", "screen"], default="ram",
                   help="관측: RAM 128바이트(기본) 또는 화면 4×105×80 (CNN, dqn만, GPU 권장)")
    p.add_argument("--threads", type=int, default=1,
                   help="프로세스당 CPU 스레드 (기본 1 = 여러 개 동시 실행용. 화면을 CPU로 돌릴 때만 늘림)")
    p.add_argument("--sticky", type=float, default=0.0,
                   help="학습 환경의 sticky action 확률 (기본 0 = 결정적). 0.25 = 무작위성 켜고 학습 (11절 #3 ③)")
    p.add_argument("--course-shuffle", type=int, default=None,
                   help="학습 때 판마다 다른 코스: 물체 x를 ±N 픽셀 섞음 (CourseShuffle, STUDY 8-11 ③). "
                        "기본 None = 원래 코스 하나. 학습 중 평가(eval.csv)는 항상 원래 코스")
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


def make_train_env(args, i=0):
    seed = args.seed * 1000 + i  # 환경마다 다른 seed (sticky action을 끄면 코스·동작은 같음)
    if args.course_shuffle is not None:
        # 코스 섞기 난수가 평가 코스(eval_robust: seed 1000~1019)와 겹치지 않게 큰 수를 더함
        seed += 1_000_000
    kw = dict(obs_type=args.obs, seed=seed, sticky=args.sticky, course_shuffle=args.course_shuffle)
    if args.reward == "original":
        return make_env(**kw)
    return make_env(**kw, gate_bonus=args.gate_bonus, reward_mode=args.reward)


def obs_size(env):
    """신경망 입력 크기: RAM이면 128 (정수), 화면이면 (4, 105, 80) (튜플 → DQN이 CNN을 씀)."""
    shape = env.observation_space.shape
    return shape[0] if len(shape) == 1 else tuple(shape)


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


PAUSE_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "runs", "PAUSE")


def main(argv=None):
    if os.path.exists(PAUSE_FILE):  # 대기열 일시정지 중 (scripts/run_queue.py 설명 참고)
        raise SystemExit(f"일시정지 중: {PAUSE_FILE} 를 지우면 다시 시작할 수 있음")
    args = parse_args(argv)
    if args.num_envs is None:
        args.num_envs = 8 if args.algo in MULTI_ENV_OK else 1
    if args.rollout is None:
        args.rollout = 128 if args.algo == "a2c" else 1024
    if args.num_envs > 1 and args.algo not in MULTI_ENV_OK:
        raise SystemExit("환경 여러 개(--num-envs > 1)는 a2c·ppo만 가능")
    if args.obs == "screen" and args.algo not in ("dqn", "double_dqn"):
        raise SystemExit("화면 입력(--obs screen)은 dqn만 구현")
    torch.set_num_threads(args.threads)  # 여러 개를 동시에 돌리므로 기본은 프로세스당 코어 1개
    set_seed(args.seed)

    name = run_name(args)
    out_dir = os.path.join(args.out_dir, name)
    ckpt_dir = os.path.join(args.ckpt_dir, name)
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(ckpt_dir, exist_ok=True)
    with open(os.path.join(out_dir, "config.json"), "w") as f:
        json.dump(vars(args), f, indent=2)

    envs = [make_train_env(args, i) for i in range(args.num_envs)]
    eval_env = make_env(obs_type=args.obs, seed=args.seed)  # 평가는 항상 원래 보상
    agent = make_agent(args.algo, obs_size(envs[0]), envs[0].action_space.n,
                       gamma=args.gamma, lr=args.lr, hidden=tuple(args.hidden), lr_v=args.lr_v,
                       buffer_size=args.buffer_size, batch_size=args.batch_size,
                       learning_starts=args.learning_starts, train_freq=args.train_freq,
                       target_sync=args.target_sync, eps_end=args.eps_end,
                       eps_decay_steps=args.eps_decay_steps, rollout=args.rollout,
                       epochs=args.epochs, minibatch=args.minibatch, clip=args.clip,
                       ent_coef=args.ent_coef)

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

    # 환경 N개를 번갈아 1 step씩 진행한다 (N=1이면 평범한 한 판씩 학습).
    # step = 모든 환경의 step 합 → 알고리즘끼리 "환경과 상호작용한 총량"이 같아지게.
    # total_steps에 도달하면 진행 중인 에피소드는 끝까지 하지 않고 버린다 (총 step을 정확히 맞추려고.
    # 버리는 양은 최대 한 판 ≈ 4,500 step, 100만 step의 0.45%. 환경 N개면 최대 N−1 step 더 진행).
    states = [e.reset()[0] for e in envs]
    ep_ret_orig = [0.0] * len(envs)
    ep_ret_train = [0.0] * len(envs)
    ep_len = [0] * len(envs)
    # 학습 통계는 환경마다 따로 모은다. 갱신 1번의 통계는 그때 진행 중인 모든 에피소드에 기록
    # (PPO·A2C는 갱신 1번이 여러 환경의 경험으로 이뤄지므로)
    stats = [defaultdict(list) for _ in envs]

    while step < args.total_steps:
        for i, env in enumerate(envs):
            state = states[i]
            action = agent.act(state)
            next_state, r, term, trunc, info = env.step(action)
            out = agent.observe(state, action, r * args.reward_scale, next_state, term, trunc)
            for k, v in (out or {}).items():
                for st in stats:
                    st[k].append(v)
            ep_ret_orig[i] += info.get("original_reward", r)  # 재정의 래퍼가 없으면 r이 곧 원래 보상
            ep_ret_train[i] += r
            ep_len[i] += 1
            step += 1
            states[i] = next_state
            if not (term or trunc):
                continue

            # --- 에피소드 하나가 끝남 ---
            for k, v in (agent.end_episode() or {}).items():
                stats[i][k].append(v)
            episode += 1
            ep_log.log(episode=episode, step=step, **{"return": ep_ret_orig[i]},
                       train_return=ep_ret_train[i], length=ep_len[i],
                       gates_passed=info["gates_passed"], missed_gates=info["missed_gates"],
                       clock_sec=info["clock_sec"], wall_sec=round(time.time() - t0, 1),
                       **{k: (np.mean(stats[i][k]) if stats[i][k] else "") for k in STAT_FIELDS})
            recent.append((ep_ret_orig[i], info["missed_gates"]))
            stats[i] = defaultdict(list)
            states[i] = env.reset()[0]
            ep_ret_orig[i] = ep_ret_train[i] = 0.0
            ep_len[i] = 0

            if episode % args.print_every == 0:
                r_mean, m_mean = np.mean(recent, axis=0)
                sps = step / (time.time() - t0)
                print(f"ep {episode:>5}  step {step:>9,}  return {r_mean:>8.0f}  "
                      f"missed {m_mean:5.1f}  {sps:5.0f} step/s", flush=True)
                recent = []
            if step >= next_eval:
                run_eval()
                # 다음 평가 = 다음 eval_interval 배수 (긴 에피소드로 여러 간격을 건너뛰어도 밀리지 않게)
                next_eval = (step // args.eval_interval + 1) * args.eval_interval

    if last_eval_step != step:  # 마지막 정책도 평가 (방금 평가했으면 생략)
        run_eval()
    # 끝났다는 표시 겸 요약 (scripts/run_queue.py는 이 파일이 있으면 그 실험을 건너뜀)
    with open(os.path.join(out_dir, "summary.json"), "w") as f:
        json.dump({"steps": step, "episodes": episode, "best_eval": best,
                   "wall_sec": round(time.time() - t0, 1)}, f, indent=2)
    print(f"done: {name}  {step:,} steps  {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
