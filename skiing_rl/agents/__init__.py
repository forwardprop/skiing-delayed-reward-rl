"""알고리즘 모음. 모든 에이전트는 같은 인터페이스를 가진다 (scripts/train.py가 이것만 사용).

    act(state)        → 학습용 행동 (탐색 포함)
    greedy(state)     → 평가용 행동 (탐색 없음)
    observe(s, a, r, s', terminated, truncated) → 매 step 호출. 갱신했으면 통계 dict, 아니면 None
    end_episode()     → 에피소드 끝에 호출. 갱신했으면 통계 dict, 아니면 None
    state_dict() / load_state_dict(d) → 체크포인트

갱신 시점이 알고리즘마다 다르다: REINFORCE는 end_episode, Actor-Critic은 매 step observe,
DQN은 4 step마다 observe. 학습 루프는 이 차이를 몰라도 된다.
"""
import functools
import inspect

from skiing_rl.agents.actor_critic import ActorCritic
from skiing_rl.agents.dqn import DQN
from skiing_rl.agents.ppo import PPO
from skiing_rl.agents.reinforce import Reinforce
from skiing_rl.agents.reinforce_baseline import ReinforceBaseline

AGENTS = {
    "reinforce": Reinforce,
    "reinforce_baseline": ReinforceBaseline,
    "actor_critic": ActorCritic,
    "a2c": functools.partial(PPO, a2c=True),
    "ppo": PPO,
    "dqn": DQN,
    "double_dqn": functools.partial(DQN, double=True),
}

# 환경 여러 개를 번갈아 돌려도 되는 알고리즘 (경험 하나로 갱신 식이 완결되는 것).
# REINFORCE 계열은 한 에피소드의 궤적이 순서대로 필요하고, Actor-Critic·DQN은 교재 그대로 환경 1개.
MULTI_ENV_OK = {"a2c", "ppo"}


def make_agent(name, obs_size, action_size, **kwargs):
    """kwargs 중 그 알고리즘이 받는 것만 넘긴다 (예: lr_v는 DQN에 없음, eps_*는 DQN에만)."""
    cls = AGENTS[name]
    params = inspect.signature(cls.func if isinstance(cls, functools.partial) else cls).parameters
    return cls(obs_size, action_size, **{k: v for k, v in kwargs.items() if k in params})
