# Based on deep-learning-from-scratch-4/pytorch/reinforce.py (MIT License, Koki Saitoh)
# 수정: 가치망 V(s)를 추가해 Φₜ = Gₜ − V(Sₜ) (10강 REINFORCE + baseline). 나머지는 reinforce.py와 같음
"""REINFORCE + baseline (10강): Φₜ = Gₜ − V(Sₜ).

- V(Sₜ)는 "이 상태에서 평소에 받는 수익"의 추정. Gₜ − V(Sₜ) > 0이면 평소보다 잘한 행동 → 확률 ↑.
- baseline을 빼도 경사의 기댓값은 그대로(편향 없음)이고 분산만 줄어든다.
- 이 게임은 Gₜ가 항상 음수라서 baseline이 없으면 모든 행동을 낮추기만 한다 → baseline 효과가 클 것으로 예상.
- 여전히 Gₜ(끝까지의 실제 보상)를 쓰므로 Monte Carlo, 갱신은 에피소드마다 1번.
- 가치망 학습: V(Sₜ) → Gₜ 회귀 (평균 제곱 오차).
"""
import numpy as np
import torch
import torch.nn.functional as F
import torch.optim as optim

from skiing_rl.agents.reinforce import Reinforce, discounted_returns
from skiing_rl.networks import MLP, to_tensor


class ReinforceBaseline(Reinforce):
    def __init__(self, obs_size, action_size, gamma=0.999, lr=1e-4, lr_v=None, hidden=(128, 128)):
        super().__init__(obs_size, action_size, gamma=gamma, lr=lr, hidden=hidden)
        # 가치망 학습률: 교재 Actor-Critic 예(lr_pi 0.0002, lr_v 0.0005)의 비율 2.5배를 기본으로
        lr_v = lr * 2.5 if lr_v is None else lr_v
        self.v = MLP(obs_size, 1, hidden)
        self.optimizer_v = optim.Adam(self.v.parameters(), lr=lr_v)

    def end_episode(self):
        returns = torch.as_tensor(discounted_returns(self.rewards, self.gamma))
        states = to_tensor(np.stack(self.states))
        actions = torch.as_tensor(self.actions)

        # 1) 가치망: V(Sₜ)를 실제 수익 Gₜ에 맞춘다
        values = self.v(states).squeeze(1)
        loss_v = F.mse_loss(values, returns)
        self.optimizer_v.zero_grad()
        loss_v.backward()
        self.optimizer_v.step()

        # 2) 정책망: Φₜ = Gₜ − V(Sₜ).  V는 "기준값"일 뿐이라 정책 손실로 V를 학습하면 안 됨 → detach
        advantages = returns - values.detach()
        log_probs_all = F.log_softmax(self.pi(states), dim=1)
        log_probs = log_probs_all.gather(1, actions.unsqueeze(1)).squeeze(1)
        loss_pi = -(advantages * log_probs).mean()
        self.optimizer.zero_grad()
        loss_pi.backward()
        self.optimizer.step()

        entropy = -(log_probs_all.exp() * log_probs_all).sum(1).mean()
        self._reset_memory()
        return {"loss": loss_pi.item(), "loss_v": loss_v.item(), "entropy": entropy.item()}

    def state_dict(self):
        return {"pi": self.pi.state_dict(), "v": self.v.state_dict()}

    def load_state_dict(self, d):
        self.pi.load_state_dict(d["pi"])
        self.v.load_state_dict(d["v"])
