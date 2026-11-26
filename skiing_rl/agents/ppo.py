# Based on deep-learning-from-scratch-4/pytorch/actor_critic.py (MIT License, Koki Saitoh)
# 수정: 11강 A2C·PPO 개념으로 확장 — 여러 환경의 경험을 모아 배치로 갱신(A2C), clipped 목적 함수 + 여러 번 재사용(PPO)
"""A2C와 PPO (11강, 개념만 배운 범위 → 직접 구현). 둘 다 Actor-Critic의 발전형.

출발점: Actor-Critic(10강)은 환경 1개에서 매 step 경험 1개로 갱신한다.
  → 연속된 경험이라 서로 비슷하고(상관), 1개짜리라 잡음이 크다.

A2C (Advantage Actor-Critic, 동기식)
  환경 N개를 동시에 돌려 경험을 rollout개 모은 뒤, 평균 경사로 1번 갱신한다.
  → 서로 다른 환경의 경험이 섞여 상관 ↓, 배치 평균이라 잡음 ↓.
  손실 = −평균[Âₜ · log π(Aₜ|Sₜ)]   (Actor-Critic과 같은 식, 배치만 다름)

PPO (Proximal Policy Optimization, A2C 기반)
  모은 경험을 버리지 않고 epochs번 미니배치로 재사용한다. 대신 정책이 너무 많이 바뀌지 않게 clip한다.
  비율 rₜ = π_new(Aₜ|Sₜ) / π_old(Aₜ|Sₜ)   (경험을 모을 때의 정책 대비 지금 정책)
  손실 = −평균[min(rₜ Âₜ, clip(rₜ, 1−ε, 1+ε) Âₜ)]
  → Âₜ > 0이면 rₜ가 1+ε를 넘어도 더 이득이 없고, Âₜ < 0이면 1−ε 밑으로 내려도 이득이 없다
    = 한 번의 갱신에서 정책 변화 폭을 제한 (Actor-Critic이 금방 굳는 문제에 대한 대책)

이점 Âₜ (수업 범위에 맞춤)
  1-step TD 오차 Âₜ = Rₜ + γV(Sₜ₊₁)(1 − terminated) − V(Sₜ)  (Actor-Critic의 δ와 같음)
  일반적인 PPO 구현은 GAE(λ)를 쓰지만 수업에 없어서 쓰지 않는다. 엔트로피 보너스도 쓰지 않는다.
  1-step TD 오차는 경험 하나(s, a, r, s')로 계산되므로 궤적 순서가 필요 없다
  → 학습 루프가 환경 N개를 번갈아 돌리며 observe만 불러 주면 된다 (다른 알고리즘과 같은 인터페이스).

a2c=True: epochs=1, 미니배치 = 전체 rollout, clip 없음 → A2C
"""
import numpy as np
import torch
import torch.nn.functional as F
import torch.optim as optim

from skiing_rl.networks import MLP, to_tensor


class PPO:
    def __init__(self, obs_size, action_size, gamma=0.999, lr=3e-4, lr_v=None, hidden=(128, 128),
                 rollout=1024, epochs=4, minibatch=256, clip=0.2, a2c=False, ent_coef=0.0):
        self.gamma = gamma
        self.rollout = rollout
        self.a2c = a2c
        self.epochs = 1 if a2c else epochs
        self.minibatch = rollout if a2c else minibatch
        self.clip = clip
        # 엔트로피 보너스 β (0이면 강의 그대로). 별첨 진단용 — 수업 밖 설정 (STUDY 11절 #31)
        self.ent_coef = ent_coef
        lr_v = lr * 2.5 if lr_v is None else lr_v  # 교재 Actor-Critic 비율
        self.pi = MLP(obs_size, action_size, hidden)
        self.v = MLP(obs_size, 1, hidden)
        self.optimizer_pi = optim.Adam(self.pi.parameters(), lr=lr)
        self.optimizer_v = optim.Adam(self.v.parameters(), lr=lr_v)
        self._reset_memory()

    def _reset_memory(self):
        self.mem = {k: [] for k in ("s", "a", "r", "s2", "done", "logp")}

    @torch.no_grad()
    def act(self, state):
        logits = self.pi(to_tensor(state))[0]
        dist = torch.distributions.Categorical(logits=logits)
        a = dist.sample()
        self._last_logp = dist.log_prob(a).item()  # π_old(a|s): PPO 비율의 분모
        return a.item()

    @torch.no_grad()
    def greedy(self, state):
        return self.pi(to_tensor(state))[0].argmax().item()

    def observe(self, state, action, reward, next_state, terminated, truncated):
        m = self.mem
        m["s"].append(state)
        m["a"].append(action)
        m["r"].append(reward)
        m["s2"].append(next_state)
        m["done"].append(float(terminated))  # truncated는 끝이 아님 → V(S') 그대로 사용
        m["logp"].append(self._last_logp)
        if len(m["s"]) < self.rollout:
            return None
        return self._update()

    def _update(self):
        m = self.mem
        s, s2 = to_tensor(np.stack(m["s"])), to_tensor(np.stack(m["s2"]))
        a = torch.as_tensor(m["a"])
        r = torch.as_tensor(m["r"], dtype=torch.float32)
        done = torch.as_tensor(m["done"])
        logp_old = torch.as_tensor(m["logp"], dtype=torch.float32)

        # 이점과 가치 목표는 갱신 전에 한 번만 계산해서 고정 (epochs 동안 바뀌지 않음)
        with torch.no_grad():
            target = r + self.gamma * self.v(s2).squeeze(1) * (1.0 - done)
            adv = target - self.v(s).squeeze(1)   # Âₜ = 1-step TD 오차

        n = len(a)
        stats = {"loss": [], "loss_v": [], "entropy": []}
        for _ in range(self.epochs):
            idx = torch.randperm(n)
            for start in range(0, n, self.minibatch):
                j = idx[start:start + self.minibatch]
                log_probs_all = F.log_softmax(self.pi(s[j]), dim=1)
                logp = log_probs_all.gather(1, a[j].unsqueeze(1)).squeeze(1)
                if self.a2c:
                    loss_pi = -(adv[j] * logp).mean()
                else:
                    ratio = torch.exp(logp - logp_old[j])
                    clipped = torch.clamp(ratio, 1 - self.clip, 1 + self.clip)
                    loss_pi = -torch.min(ratio * adv[j], clipped * adv[j]).mean()
                # 엔트로피 H = -Σ π log π (행동 3개면 0 ~ ln3 ≈ 1.10). 손실에서 β·H를 빼면
                # 손실을 줄이는 방향이 곧 H를 키우는 방향 → 정책이 한 행동으로 굳는 걸 막음
                entropy = -(log_probs_all.exp() * log_probs_all).sum(1).mean()
                loss_pi = loss_pi - self.ent_coef * entropy
                loss_v = F.mse_loss(self.v(s[j]).squeeze(1), target[j])

                self.optimizer_pi.zero_grad()
                loss_pi.backward()
                self.optimizer_pi.step()
                self.optimizer_v.zero_grad()
                loss_v.backward()
                self.optimizer_v.step()

                stats["loss"].append(loss_pi.item())
                stats["loss_v"].append(loss_v.item())
                stats["entropy"].append(entropy.item())
        self._reset_memory()
        return {k: float(np.mean(v)) for k, v in stats.items()}

    def end_episode(self):
        return None

    def state_dict(self):
        return {"pi": self.pi.state_dict(), "v": self.v.state_dict()}

    def load_state_dict(self, d):
        self.pi.load_state_dict(d["pi"])
        self.v.load_state_dict(d["v"])
