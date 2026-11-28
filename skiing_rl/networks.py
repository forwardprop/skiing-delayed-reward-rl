"""모든 알고리즘이 함께 쓰는 신경망: RAM 128바이트 → 은닉층 → 출력. (화면 입력은 아래 CNN, DQN만)

출력 크기만 알고리즘마다 다르다.
- 정책망 (REINFORCE, Actor-Critic의 액터): 행동 3개의 logit (softmax 전 값)
- 가치망 (baseline, 크리틱): 1개 = V(s)
- Q망 (DQN): 행동 3개의 Q(s, a)

밑시딥4 실습 코드는 은닉층 1개(128)지만, RAM은 원시 바이트라서
여러 바이트를 조합한 특징이 필요할 수 있어 은닉층을 2개로 둔다 (`hidden`으로 바꿀 수 있음).
"""
import numpy as np
import torch
import torch.nn as nn


def to_tensor(state, device="cpu"):
    """관측(uint8, 0~255)을 0~1 실수로 바꾼다.
    RAM은 한 개(128,)든 여러 개(N,128)든, 화면은 한 개(4,105,80)든 여러 개(N,4,105,80)든 받는다.

    정규화 이유: 0~255 그대로 넣으면 첫 층의 출력이 커져 학습이 불안정해진다.
    device: GPU로 학습할 때 "cuda" (uint8로 옮긴 뒤 GPU에서 실수로 바꿔 전송량을 1/4로)
    """
    x = torch.as_tensor(np.asarray(state), device=device).float() / 255.0
    if x.dim() in (1, 3):
        x = x.unsqueeze(0)  # (128,) → (1, 128): 신경망은 항상 배치 차원을 받는다
    return x


class MLP(nn.Module):
    def __init__(self, in_size, out_size, hidden=(128, 128)):
        super().__init__()
        layers, prev = [], in_size
        for h in hidden:
            layers += [nn.Linear(prev, h), nn.ReLU()]
            prev = h
        layers.append(nn.Linear(prev, out_size))  # 마지막 층은 활성화 함수 없음
        self.net = nn.Sequential(*layers)

    def forward(self, x):
        return self.net(x)


class CNN(nn.Module):
    """화면 입력용 Q망 (Nature DQN 2015 구조, 수업의 "CNN 특징 추출"과 같은 역할).

    입력: (N, 4, 105, 80) — 흑백 화면 4프레임을 쌓은 것 (skiing_rl/wrappers.py ScreenPreprocess)
      4프레임을 쌓는 이유: 화면 한 장으로는 속도·방향(움직임)을 알 수 없음
    합성곱 3층이 화면에서 특징(스키어·깃발·나무의 위치)을 뽑고, 완전연결층 2개가 Q값으로 바꾼다.
      conv 8×8 stride 4 → (32, 25, 19)
      conv 4×4 stride 2 → (64, 11, 8)
      conv 3×3 stride 1 → (64, 9, 6) → 펼치면 3,456
      fc 3,456 → 512 → 행동 수
    """

    def __init__(self, in_shape, out_size):
        super().__init__()
        c, h, w = in_shape
        self.features = nn.Sequential(
            nn.Conv2d(c, 32, kernel_size=8, stride=4), nn.ReLU(),
            nn.Conv2d(32, 64, kernel_size=4, stride=2), nn.ReLU(),
            nn.Conv2d(64, 64, kernel_size=3, stride=1), nn.ReLU(),
            nn.Flatten(),
        )
        with torch.no_grad():  # 펼친 크기를 직접 계산하지 않고 빈 입력을 한 번 통과시켜 알아냄
            n = self.features(torch.zeros(1, c, h, w)).shape[1]
        self.head = nn.Sequential(nn.Linear(n, 512), nn.ReLU(), nn.Linear(512, out_size))

    def forward(self, x):
        return self.head(self.features(x))
