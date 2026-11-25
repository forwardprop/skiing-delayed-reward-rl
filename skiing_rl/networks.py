"""모든 알고리즘이 함께 쓰는 신경망: RAM 128바이트 → 은닉층 → 출력.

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


def to_tensor(state):
    """RAM 관측(uint8, 0~255)을 0~1 실수로 바꾼다. 한 개(128,)든 여러 개(N,128)든 받는다.

    정규화 이유: 0~255 그대로 넣으면 첫 층의 출력이 커져 학습이 불안정해진다.
    """
    x = torch.as_tensor(np.asarray(state), dtype=torch.float32) / 255.0
    if x.dim() == 1:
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
