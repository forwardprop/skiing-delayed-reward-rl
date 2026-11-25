# Based on deep-learning-from-scratch-4/pytorch/actor_critic.py (MIT License, Koki Saitoh)
# 수정: Gymnasium API(terminated만 종료로 처리)·RAM 입력, TD 목표를 제대로 detach, logit 출력 + log_softmax
"""Actor-Critic (10강, 1-step TD): Φₜ = δₜ = Rₜ + γ V(Sₜ₊₁) − V(Sₜ).

- 크리틱 V가 "한 step 뒤의 추정값"으로 목표를 만든다 (부트스트랩) → 에피소드 끝을 기다리지 않고 매 step 갱신.
- 지연 보상과의 관계: 마지막 step의 게이트 벌점은 처음엔 마지막 상태의 V에만 반영되고,
  V가 학습되면서 한 step씩 앞 상태로 전파된다 (1,000 step 넘게 거슬러 올라가야 함).
  → MC(REINFORCE)는 벌점을 한 번에 모든 시점에 전달하지만 분산이 크고,
    TD는 분산이 작지만 전파가 느리고 V가 틀리면 편향이 생긴다. 이 프로젝트의 핵심 비교.

종료 처리 (Gymnasium)
- terminated: 게임이 정말 끝남 → 다음 상태 가치 0
- truncated: 시간 제한으로 잘렸을 뿐 → 다음 상태 가치를 그대로 씀
  (Skiing은 5분 시간 초과도 게임 자체의 종료라 terminated=True. ALE의 프레임 제한 truncated는 사실상 안 일어남)
"""
import torch
import torch.nn.functional as F
import torch.optim as optim

from skiing_rl.networks import MLP, to_tensor


class ActorCritic:
    def __init__(self, obs_size, action_size, gamma=0.999, lr=1e-4, lr_v=None, hidden=(128, 128)):
        self.gamma = gamma
        lr_v = lr * 2.5 if lr_v is None else lr_v  # 교재 비율 (lr_pi 0.0002 : lr_v 0.0005)
        self.pi = MLP(obs_size, action_size, hidden)  # 액터: 행동별 logit
        self.v = MLP(obs_size, 1, hidden)              # 크리틱: V(s)
        self.optimizer_pi = optim.Adam(self.pi.parameters(), lr=lr)
        self.optimizer_v = optim.Adam(self.v.parameters(), lr=lr_v)

    @torch.no_grad()
    def act(self, state):
        logits = self.pi(to_tensor(state))[0]
        return torch.distributions.Categorical(logits=logits).sample().item()

    @torch.no_grad()
    def greedy(self, state):
        return self.pi(to_tensor(state))[0].argmax().item()

    def observe(self, state, action, reward, next_state, terminated, truncated):
        """매 step 1번 갱신 (배치 크기 1)."""
        s = to_tensor(state)
        s2 = to_tensor(next_state)

        # TD 목표 = R + γ V(S') (끝났으면 R만). 목표는 "정답"으로 고정해야 하므로 no_grad로 계산.
        # (교재 코드의 `target.detach()`는 결과를 버려서 효과가 없음 → 여기서는 no_grad로 확실히 끊는다)
        with torch.no_grad():
            target = reward + self.gamma * self.v(s2)[0, 0] * (0.0 if terminated else 1.0)

        v = self.v(s)[0, 0]
        loss_v = F.mse_loss(v, target)
        delta = (target - v).detach()  # TD 오차 δ = Φₜ

        log_probs_all = F.log_softmax(self.pi(s), dim=1)[0]
        loss_pi = -delta * log_probs_all[action]

        self.optimizer_v.zero_grad()
        loss_v.backward()
        self.optimizer_v.step()
        self.optimizer_pi.zero_grad()
        loss_pi.backward()
        self.optimizer_pi.step()

        entropy = -(log_probs_all.exp() * log_probs_all).sum()
        return {"loss": loss_pi.item(), "loss_v": loss_v.item(), "entropy": entropy.item()}

    def end_episode(self):
        return None

    def state_dict(self):
        return {"pi": self.pi.state_dict(), "v": self.v.state_dict()}

    def load_state_dict(self, d):
        self.pi.load_state_dict(d["pi"])
        self.v.load_state_dict(d["v"])
