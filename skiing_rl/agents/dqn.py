# Based on deep-learning-from-scratch-4/pytorch/dqn.py (MIT License, Koki Saitoh)
# 수정: Gymnasium API·RAM 입력, numpy 원형 버퍼, ε 선형 감소, 4 step마다 갱신, 1만 step마다 타깃 동기화, Huber 손실
"""DQN (09강): 경험 재생 + 타깃 네트워크.  Q의 목표 = Rₜ + γ max_a Q_target(Sₜ₊₁, a).

- off-policy: ε-greedy로 모은 경험을 버퍼에 쌓고, 무작위 미니배치로 Q를 학습한다.
  경험 재생 = 연속된 경험 사이의 상관을 끊고 같은 경험을 여러 번 사용.
  타깃 네트워크 = 목표를 일정 기간 고정해 "움직이는 과녁" 문제를 줄임.
- TD라서 지연된 게이트 벌점은 Actor-Critic처럼 한 step씩 앞으로 전파된다.
  다만 경험 재생 덕분에 마지막 step 경험(벌점)을 여러 번 다시 학습할 수 있다.

이 프로젝트의 설정 (근거는 docs/STUDY.md 9절)
- 4 step마다 미니배치 1번 갱신, 1만 step마다 타깃 동기화: Nature DQN(2015) Atari 설정
- ε: 1.0 → 0.05로 처음 eps_decay_steps 동안 선형 감소 (교재는 고정 0.1. 처음엔 Q가 엉망이라 탐색 위주로)
- 손실: Huber(smooth L1). 교재는 MSE. 원래 보상에서는 마지막 step 보상이 최대 −100(축소 후)이라
  MSE면 그 하나의 경사가 매우 커진다 → Nature DQN의 "오차 클리핑"과 같은 Huber 사용
- 화면 입력(obs_size가 (4, 105, 80) 같은 튜플)이면 MLP 대신 CNN, GPU가 있으면 GPU 사용 (2026-11-28, 별첨 실험)
- double=True면 Double DQN(09강 개념): 다음 행동은 Q망으로 고르고, 그 가치는 타깃망으로 평가 → 과대평가 완화
"""
import copy

import numpy as np
import torch
import torch.nn.functional as F
import torch.optim as optim

from skiing_rl.networks import CNN, MLP, to_tensor


class ReplayBuffer:
    """교재 ReplayBuffer(deque)와 같은 역할. 미리 만든 numpy 배열에 돌아가며 덮어써서 더 빠르고 메모리가 적다.
    상태는 uint8 그대로 저장 (RAM: 10만 개 × 128바이트 × 2 ≈ 25MB, 화면: 10만 × 4×105×80 × 2 ≈ 6.7GB)."""

    def __init__(self, capacity, obs_shape, device="cpu"):
        self.capacity = capacity
        self.device = device
        obs_shape = tuple(np.atleast_1d(obs_shape))  # 128 → (128,), (4,105,80)는 그대로
        self.states = np.zeros((capacity, *obs_shape), dtype=np.uint8)
        self.next_states = np.zeros((capacity, *obs_shape), dtype=np.uint8)
        self.actions = np.zeros(capacity, dtype=np.int64)
        self.rewards = np.zeros(capacity, dtype=np.float32)
        self.dones = np.zeros(capacity, dtype=np.float32)  # terminated만 (truncated는 0)
        self.idx, self.size = 0, 0

    def add(self, s, a, r, s2, done):
        i = self.idx
        self.states[i], self.actions[i], self.rewards[i], self.next_states[i], self.dones[i] = s, a, r, s2, done
        self.idx = (i + 1) % self.capacity  # 가득 차면 가장 오래된 것부터 덮어씀
        self.size = min(self.size + 1, self.capacity)

    def __len__(self):
        return self.size

    def sample(self, batch_size):
        j = np.random.randint(0, self.size, size=batch_size)
        d = self.device
        return (to_tensor(self.states[j], d), torch.as_tensor(self.actions[j], device=d),
                torch.as_tensor(self.rewards[j], device=d), to_tensor(self.next_states[j], d),
                torch.as_tensor(self.dones[j], device=d))


class DQN:
    def __init__(self, obs_size, action_size, gamma=0.999, lr=1e-4, hidden=(128, 128),
                 buffer_size=100_000, batch_size=32, learning_starts=10_000, train_freq=4,
                 target_sync=10_000, eps_start=1.0, eps_end=0.05, eps_decay_steps=200_000,
                 double=False):
        self.gamma = gamma
        self.action_size = action_size
        self.batch_size = batch_size
        self.learning_starts = learning_starts
        self.train_freq = train_freq
        self.target_sync = target_sync
        self.eps_start, self.eps_end, self.eps_decay_steps = eps_start, eps_end, eps_decay_steps
        self.double = double

        image = np.ndim(obs_size) == 1 and len(obs_size) == 3  # (채널, 높이, 너비) = 화면 입력
        # 화면(CNN)은 GPU가 있으면 GPU로. RAM(MLP)은 작아서 CPU가 더 빠름 → 기존 실험과 똑같이 CPU
        self.device = "cuda" if image and torch.cuda.is_available() else "cpu"
        net = CNN(obs_size, action_size) if image else MLP(obs_size, action_size, hidden)
        self.qnet = net.to(self.device)
        self.qnet_target = copy.deepcopy(self.qnet)
        self.optimizer = optim.Adam(self.qnet.parameters(), lr=lr)
        self.buffer = ReplayBuffer(buffer_size, obs_size, self.device)
        self.steps = 0  # 지금까지 환경 step 수 (ε 스케줄·갱신 주기에 사용)

    @property
    def epsilon(self):
        frac = min(1.0, self.steps / self.eps_decay_steps)
        return self.eps_start + frac * (self.eps_end - self.eps_start)

    @torch.no_grad()
    def act(self, state):
        if np.random.rand() < self.epsilon:
            return np.random.randint(self.action_size)
        return self.greedy(state)

    @torch.no_grad()
    def greedy(self, state):
        return self.qnet(to_tensor(state, self.device))[0].argmax().item()

    def observe(self, state, action, reward, next_state, terminated, truncated):
        self.buffer.add(state, action, reward, next_state, float(terminated))
        self.steps += 1
        if self.steps % self.target_sync == 0:
            self.qnet_target.load_state_dict(self.qnet.state_dict())
        if self.steps < self.learning_starts or self.steps % self.train_freq != 0:
            return None
        return self._update()

    def _update(self):
        s, a, r, s2, done = self.buffer.sample(self.batch_size)
        q = self.qnet(s).gather(1, a.unsqueeze(1)).squeeze(1)  # Q(Sₜ, Aₜ)

        with torch.no_grad():  # 목표는 고정된 정답
            if self.double:
                next_a = self.qnet(s2).argmax(1, keepdim=True)              # 고르는 건 Q망
                next_q = self.qnet_target(s2).gather(1, next_a).squeeze(1)  # 평가는 타깃망
            else:
                next_q = self.qnet_target(s2).max(1)[0]
            target = r + self.gamma * next_q * (1.0 - done)

        loss = F.smooth_l1_loss(q, target)
        self.optimizer.zero_grad()
        loss.backward()
        self.optimizer.step()
        return {"loss": loss.item(), "q_mean": q.mean().item(), "epsilon": self.epsilon}

    def end_episode(self):
        return None

    def state_dict(self):
        return {"qnet": {k: v.cpu() for k, v in self.qnet.state_dict().items()}}  # GPU에서 학습해도 CPU로 저장

    def load_state_dict(self, d):
        self.qnet.load_state_dict(d["qnet"])
        self.qnet_target.load_state_dict(d["qnet"])
