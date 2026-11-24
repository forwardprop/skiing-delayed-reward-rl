"""Environment helpers for Atari Skiing (Gymnasium + ALE).

Skiing facts used throughout the project (checked with ale-py 0.12):
- Actions: Discrete(3) = NOOP, RIGHT, LEFT
- Reward: a small negative reward every step (elapsed time),
  plus one large negative reward at the very end for every missed gate.
"""
import gymnasium as gym
import ale_py

gym.register_envs(ale_py)

ENV_ID = "ALE/Skiing-v5"


def make_env(obs_type="ram", seed=None, render_mode=None, video_dir=None):
    """Create a Skiing environment.

    obs_type: "ram" (128 bytes, small MLP, CPU friendly) or "rgb" / "grayscale"
              (screen image, CNN, GPU recommended).
    repeat_action_probability=0 turns off sticky actions so every episode
    runs on the same course with deterministic dynamics.
    """
    if video_dir is not None:
        render_mode = "rgb_array"
    env = gym.make(
        ENV_ID,
        obs_type=obs_type,
        repeat_action_probability=0.0,
        render_mode=render_mode,
    )
    if video_dir is not None:
        env = gym.wrappers.RecordVideo(env, video_dir, episode_trigger=lambda ep: True)
    if seed is not None:
        env.reset(seed=seed)
        env.action_space.seed(seed)
    return env
