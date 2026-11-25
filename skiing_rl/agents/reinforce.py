# Based on deep-learning-from-scratch-4/pytorch/reinforce.py (MIT License, Koki Saitoh)
# 수정: Gymnasium API·RAM 입력, 에피소드 끝에 한 번에 계산(배치), logit 출력 + log_softmax, 손실은 합 대신 평균
"""REINFORCE (10강): 정책 경사에서 Φₜ = Gₜ (그 시점부터 에피소드 끝까지의 할인 수익).

    ∇θ J(θ) ≈ Σₜ Gₜ ∇θ log πθ(Aₜ | Sₜ)
    Gₜ = Rₜ + γ Rₜ₊₁ + γ² Rₜ₊₂ + ...   (끝까지 실제로 받은 보상 → Monte Carlo)

- 에피소드가 끝나야 Gₜ를 알 수 있으므로, 갱신은 에피소드마다 1번.
- 지연 보상과의 관계: 마지막 step의 게이트 벌점이 γ^(T−t)만큼 줄어든 채 모든 Gₜ에 들어간다.
  γ가 1에 가까울수록 앞쪽 행동까지 벌점이 전달되지만, 분산도 커진다.
- 이 게임은 보상이 항상 음수라서 Gₜ < 0 → 모든 행동의 확률을 "덜 나쁜 쪽은 덜" 낮추는 식으로만
  학습한다. 이 비효율(분산)을 줄이는 것이 REINFORCE + baseline (Gₜ − V(Sₜ)).
"""
import numpy as np
import torch
import torch.nn.functional as F
import torch.optim as optim

from skiing_rl.networks import MLP, to_tensor


def discounted_returns(rewards, gamma):
    """[R₀, R₁, ..., R_T−1] → [G₀, G₁, ..., G_T−1].  뒤에서부터 G = R + γG (교재 update()와 같은 식)."""
    G = 0.0
    out = np.zeros(len(rewards), dtype=np.float32)
    for t in reversed(range(len(rewards))):
        G = rewards[t] + gamma * G
        out[t] = G
    return out


class Reinforce:
    def __init__(self, obs_size, action_size, gamma=0.999, lr=1e-4, hidden=(128, 128)):
        self.gamma = gamma
        self.pi = MLP(obs_size, action_size, hidden)  # 출력 = 행동별 logit
        self.optimizer = optim.Adam(self.pi.parameters(), lr=lr)
        self._reset_memory()

    def _reset_memory(self):
        self.states, self.actions, self.rewards = [], [], []

    # --- 행동 선택 -------------------------------------------------------
    @torch.no_grad()
    def act(self, state):
        """학습용: πθ(a|s)에서 확률적으로 뽑는다 (탐색은 이 무작위성으로)."""
        logits = self.pi(to_tensor(state))[0]
        return torch.distributions.Categorical(logits=logits).sample().item()

    @torch.no_grad()
    def greedy(self, state):
        """평가용: 확률이 가장 큰 행동."""
        return self.pi(to_tensor(state))[0].argmax().item()

    # --- 학습 ------------------------------------------------------------
    def observe(self, state, action, reward, next_state, terminated, truncated):
        """매 step 호출. REINFORCE는 저장만 한다 (갱신은 에피소드 끝에)."""
        self.states.append(state)
        self.actions.append(action)
        self.rewards.append(reward)
        return None

    def end_episode(self):
        """에피소드가 끝나면 Gₜ를 계산하고 정책을 1번 갱신한다.

        교재 코드는 매 step의 확률(계산 그래프)을 저장해 두지만, 여기서는 상태·행동만 저장하고
        끝에서 한 번에 다시 계산한다. 에피소드 도중에는 정책이 안 바뀌므로 결과는 같고 더 빠르다.
        """
        returns = torch.as_tensor(discounted_returns(self.rewards, self.gamma))
        states = to_tensor(np.stack(self.states))
        actions = torch.as_tensor(self.actions)

        log_probs_all = F.log_softmax(self.pi(states), dim=1)          # log π(·|Sₜ)
        log_probs = log_probs_all.gather(1, actions.unsqueeze(1)).squeeze(1)  # log π(Aₜ|Sₜ)

        # 경사 "상승"을 하려면 손실 = −Σ Gₜ log π. 에피소드 길이가 528~4,507 step으로 크게 달라서
        # 교재의 합(sum) 대신 평균(mean)을 써서 갱신 크기를 길이와 무관하게 한다.
        loss = -(returns * log_probs).mean()

        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()

        entropy = -(log_probs_all.exp() * log_probs_all).sum(1).mean()  # 정책이 얼마나 무작위인지
        self._reset_memory()
        return {"loss": loss.item(), "entropy": entropy.item()}

    # --- 저장 ------------------------------------------------------------
    def state_dict(self):
        return {"pi": self.pi.state_dict()}

    def load_state_dict(self, d):
        self.pi.load_state_dict(d["pi"])
