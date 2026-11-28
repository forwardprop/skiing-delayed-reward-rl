"""Environment helpers for Atari Skiing (Gymnasium + ALE).

Skiing facts used throughout the project (checked with ale-py 0.12):
- Actions: Discrete(3) = NOOP, RIGHT, LEFT
- Reward: a small negative reward every step (elapsed time),
  plus one large negative reward at the very end for every missed gate.
"""
import gymnasium as gym
import ale_py

from skiing_rl.wrappers import CourseShuffle, GateBonusReward, ScreenPreprocess, SkiingInfo

gym.register_envs(ale_py)

ENV_ID = "ALE/Skiing-v5"


def make_env(obs_type="ram", seed=None, render_mode=None, video_dir=None,
             gate_bonus=None, reward_mode="redistribute", sticky=0.0,
             course_shuffle=None):
    """Create a Skiing environment.

    obs_type: "ram" (128 bytes, small MLP, CPU friendly), "screen" (grayscale 105×80,
              4 frames stacked → (4, 105, 80), CNN DQN, GPU recommended) or raw "rgb" / "grayscale".
    repeat_action_probability=0 turns off sticky actions so every episode
    runs on the same course with deterministic dynamics.

    Every env is wrapped with SkiingInfo (gate / position info in `info`).
    gate_bonus: None = original reward; a number = reward redefinition
                (+gate_bonus at the step a gate is passed, see GateBonusReward).
    reward_mode: "redistribute" (default, same objective as the original game)
                 or "add" (keeps the final penalty too, gates count double).
    sticky: repeat_action_probability. 0 for training (default); 0.25 = ALE v5 default,
            used for robustness evaluation (scripts/eval_robust.py) and the sticky-training run.
    course_shuffle: None = the one original course. A number: every object's x is moved by up to
            ±course_shuffle pixels when it appears (CourseShuffle) → a new course. reset() without a
            seed keeps the random stream going, so each episode gets a different course
            (evaluation: scripts/eval_robust.py; training: train.py --course-shuffle, 11-28).
    """
    if video_dir is not None:
        render_mode = "rgb_array"
    screen = obs_type == "screen"
    env = gym.make(
        ENV_ID,
        obs_type="grayscale" if screen else obs_type,
        repeat_action_probability=sticky,
        render_mode=render_mode,
    )
    if video_dir is not None:
        env = gym.wrappers.RecordVideo(env, video_dir, episode_trigger=lambda ep: True)
    if course_shuffle is not None:
        env = CourseShuffle(env, max_shift=course_shuffle, seed=seed or 0)  # SkiingInfo보다 안쪽
    if screen:
        env = gym.wrappers.FrameStackObservation(ScreenPreprocess(env), 4)  # (4, 105, 80)
    env = SkiingInfo(env)
    if gate_bonus is not None:
        env = GateBonusReward(env, gate_bonus=gate_bonus, mode=reward_mode)
    if seed is not None:
        env.reset(seed=seed)
        env.action_space.seed(seed)
    return env
