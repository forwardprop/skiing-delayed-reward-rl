"""학습된 정책으로 한 판을 녹화한다 (발표용 결과 동영상: 학습 초기 vs 최종).

    .venv/bin/python scripts/record_video.py runs/<실험 이름>/best.pt
    .venv/bin/python scripts/record_video.py runs/<실험 이름>/init.pt --out videos/init

- 에이전트는 RAM을 보고 행동하고, 환경은 따로 화면을 그려 녹화한다 → CNN이 없어도 영상은 만들어짐
- 평가와 똑같이 greedy 정책 + 원래 보상(보상 재정의 없음). --sample이면 확률적으로 행동 (정책 경사 계열 비교용)
- 결과: <out>/*.mp4 (git 제외 — 발표 자료에 직접 넣음)
"""
import argparse
import os
import sys

import torch

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from skiing_rl.agents import make_agent  # noqa: E402
from skiing_rl.envs import make_env  # noqa: E402


def ckpt_obs_type(ckpt_path):
    """체크포인트가 RAM으로 학습했는지 화면으로 학습했는지 (--obs가 없던 옛 체크포인트는 RAM)."""
    return torch.load(ckpt_path, map_location="cpu", weights_only=False)["config"].get("obs", "ram")


def load_agent(ckpt_path, env):
    """체크포인트(train.py의 save)에서 설정을 읽어 같은 구조의 에이전트를 만들고 가중치를 넣는다."""
    ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    c = ckpt["config"]
    keys = ("gamma", "lr", "lr_v", "buffer_size", "batch_size", "learning_starts", "train_freq",
            "target_sync", "eps_end", "eps_decay_steps", "rollout", "epochs", "minibatch", "clip")
    shape = env.observation_space.shape
    obs_size = shape[0] if len(shape) == 1 else tuple(shape)  # RAM 128 / 화면 (4, 105, 80)
    agent = make_agent(c["algo"], obs_size, env.action_space.n,
                       hidden=tuple(c["hidden"]), **{k: c[k] for k in keys if k in c})
    agent.load_state_dict(ckpt["agent"])
    return agent, ckpt


def main():
    p = argparse.ArgumentParser()
    p.add_argument("ckpt")
    p.add_argument("--out", default=None, help="저장 폴더 (기본: videos/<실험 이름>_<체크포인트>)")
    p.add_argument("--sample", action="store_true", help="greedy 대신 확률적으로 행동")
    args = p.parse_args()

    run, tag = os.path.basename(os.path.dirname(args.ckpt)), os.path.splitext(os.path.basename(args.ckpt))[0]
    out = args.out or os.path.join("videos", f"{run}_{tag}{'_sample' if args.sample else ''}")
    # 원래 보상, sticky action 끔 (평가와 같은 조건). make_env(seed=...)는 안에서 reset을 한 번 더 해서
    # 빈 영상이 하나 더 생기므로, seed는 아래 reset에서 직접 준다
    env = make_env(obs_type=ckpt_obs_type(args.ckpt), video_dir=out)
    agent, ckpt = load_agent(args.ckpt, env)

    state, _ = env.reset(seed=0)
    total, length = 0.0, 0
    while True:
        action = agent.act(state) if args.sample else agent.greedy(state)
        state, r, term, trunc, info = env.step(action)
        total += r
        length += 1
        if term or trunc:
            break
    env.close()  # 여기서 mp4 파일이 마무리됨
    print(f"{run} [{tag}, step {ckpt['step']:,}]  score {total:.0f}  missed {info['missed_gates']}  "
          f"length {length}  → {out}/")


if __name__ == "__main__":
    main()
