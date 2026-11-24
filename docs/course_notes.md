# 강의 내용 요약 (프로젝트에 필요한 부분만)

강의 슬라이드(충북대 「강화학습」 2026-2) 중 이 프로젝트에 쓰이는 내용을 **내 말로 요약**한 노트입니다.
슬라이드 원본은 레포에 올리지 않습니다(`reference/`에 로컬 보관). 쪽수는 원본 확인용입니다.
Claude 세션은 원본 PDF가 없을 때 이 파일을 기준으로 "배운 범위"를 판단합니다.

## 실습 코드 = 밑시딥4 공개 코드
수업 실습 코드는 전부 『밑바닥부터 시작하는 딥러닝 4』 예제입니다 (https://github.com/oreilly-japan/deep-learning-from-scratch-4, MIT).

| 강의 실습 | 밑시딥4 파일 (DeZero) | PyTorch 버전 |
|---|---|---|
| 09강 Practice #2 경험 재생 | `ch08/replay_buffer.py` | — |
| 09강 Practice #3 DQN | `ch08/dqn.py` | `pytorch/dqn.py` |
| 10강 Practice #1 Simple PG | `ch09/simple_pg.py` | `pytorch/simple_pg.py` |
| 10강 Practice #2 REINFORCE | `ch09/reinforce.py` | `pytorch/reinforce.py` |
| 10강 Practice #3 Actor-Critic | `ch09/actor_critic.py` | `pytorch/actor_critic.py` |

**주의 — gym API 차이**: 밑시딥4 코드는 옛 `gym` API입니다.
- 옛: `state = env.reset()`, `next_state, reward, done, info = env.step(a)`
- 지금(Gymnasium 1.x): `state, info = env.reset()`, `next_state, reward, terminated, truncated, info = env.step(a)`, `done = terminated or truncated`
- 가치 목표에서 "다음 상태 가치 0"은 원칙적으로 `terminated`일 때만 (시간 초과 `truncated`는 끝난 게 아니라 잘린 것). 이 차이를 코드 주석에 남길 것.

로컬에서는 `git clone https://github.com/oreilly-japan/deep-learning-from-scratch-4.git reference/dlfs4`로 받아 두면 Claude Code가 바로 참고할 수 있습니다 (`reference/`는 git 제외).

## 08강 Neural Networks (신경망 기초)
- MLP, 활성화 함수(sigmoid, tanh, ReLU), 손실 함수(MSE 등), 경사하강법, 오차역전파 (p.2–17)
- 옵티마이저: SGD, Momentum, AdaGrad, **Adam** (p.22–26)
- 기울기 소실, ReLU, 가중치 초기화 **Xavier(sigmoid/tanh), He(ReLU)** (p.27–34)
- 배치 정규화, 과적합, 가중치 감소, 드롭아웃 (p.35–40)
- 하이퍼파라미터 최적화: 층 수, 뉴런 수, 배치 크기, 학습률 등 (p.41–42)
- DeZero 사용법: Variable, Function, `backward()`, Layer/Model 클래스 (p.43–51)

## 09강 Deep Q-Network
- Q-learning 복습: 벨만 최적 방정식으로 평가, ε-greedy로 갱신 (p.2–3)
- Q-Network: 표 대신 신경망으로 Q 근사, 입력 상태 → 출력 행동별 Q(회귀). 목표 $T = R_t + \gamma \max_a Q(S_{t+1}, a)$ (p.4–9)
- **경험 재생**: $(S_t, A_t, R_t, S_{t+1})$를 버퍼에 저장, 무작위 미니배치로 학습 → 연속 데이터의 상관관계 약화 (p.22–26)
- **타깃 네트워크**: 목표값 계산용 신경망을 따로 두고 주기적으로 동기화 → 목표 고정 (p.27–30)
- **실습 하이퍼파라미터 예 (p.34, Quiz p.41)**: γ = 0.98, lr = 0.0005, ε = 0.05, 버퍼 크기 100,000, 배치 32, 에피소드 300, 동기화 주기 20, 신경망 구조(층 수·노드 수)
- 개념만: Double DQN(행동 선택과 가치 평가 분리, 과대평가 완화, p.36–38), PER(오차 큰 경험 우선, p.39), Dueling DQN(Q = V + A, p.40)

## 10강 Policy-Based Methods
- 가치 기반(SARSA, Q-learning, DQN) vs 정책 기반(PG, REINFORCE, Actor-Critic, PPO) (p.2)
- 정책망 $\pi_\theta(a \mid s)$: 상태 → 행동 확률(softmax, 분류 모델) (p.3)
- 목적 함수 $J(\theta) = \mathbb{E}_{\tau \sim \pi_\theta}[G(\tau)]$, **경사 상승** $\theta \leftarrow \theta + \alpha \nabla_\theta J$ (p.4–5)
- 정책 경사 $\nabla_\theta J = \mathbb{E}\left[\sum_t \Phi_t \nabla_\theta \log \pi_\theta(A_t \mid S_t)\right]$, 몬테카를로로 근사. 구현은 `loss = -J` (p.6–9)
- Φₜ 정리 (p.31 요약)
  - $G(\tau)$: Simple PG (모든 행동에 같은 가중치)
  - $G_t$: **REINFORCE** — 행동 이후의 수익만 → 분산 감소 (p.13–15)
  - $G_t - b(S_t)$: **baseline** — $b = V(S_t)$로 분산 감소, 시험 성적 평균 비유 (p.18–20)
  - $R_t + \gamma V_w(S_{t+1}) - V_w(S_t)$: **Actor-Critic(TD)** — 액터(정책망) + 크리틱(가치망) (p.21–25)
  - Advantage $A(S_t, A_t) = Q - V$: A2C
- Actor-Critic 구현: `loss_v` = TD 오차 제곱(크리틱), `loss_pi` = −TD오차 × log π (액터) (p.25)
- Quiz: Mountain Car에 Actor-Critic, 하이퍼파라미터 변경으로 최대 보상 (p.29–30)

## 11강 Advanced Methods
- 모델 기반 vs 모델 프리, 모델 프리 = 정책 경사 계열 / 가치 계열 / 액터-크리틱 계열 (p.2)
- A3C(비동기 다중 에이전트), A2C(동기), PPO(clipped 목적 함수, A2C 기반), DDPG(결정적 정책 + Q 크리틱, 연속 행동), SAC(엔트로피 최대화, double Q) — **개념만** (p.4–10)
- 요약표: DQN 가치 기반·결정적·이산·off-policy·ε-greedy / A2C·PPO 정책 기반·확률적·on-policy / SAC off-policy·연속 (p.12)
- CarRacing 예제: 96×96 RGB → CNN 특징 추출(Conv + Pooling + FC), (96,96,3)→(3,96,96) 변환, /255 정규화, 이산 행동 5개, 50만~200만 step 학습 (p.13–28)
- 프로젝트 공지 (p.29)

## 01·03·07강 중 프로젝트 근거로 쓰는 부분
- 01강 p.13 Challenges: **희소·지연 보상**, 데이터가 행동에 따라 달라짐 → Skiing 선택 근거
- 03강: 마르코프 성질(현재 상태만으로 미래 결정), Pong 프레임 예 → RAM 상태 선택 근거
- 07강 p.20 Q-learning 응용 표: 분야별 상태·행동·보상 설계 예, "오차 감소 +", "주행 진척 +" 같은 **중간 보상** → 보상 재정의 근거
- 06·07강: MC(실제 수익, 분산 큼) vs TD(부트스트래핑, 편향·분산 작음) → 핵심 비교 축
