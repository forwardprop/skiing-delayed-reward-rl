# Skiing: Delayed-Reward RL

> Comparing REINFORCE, Actor-Critic, A2C, PPO and DQN on Atari Skiing, a delayed-reward problem
> (CBNU Reinforcement Learning term project, 2026-2)

<img src="docs/img/dqn_final.gif" align="right" width="160" alt="학습된 DQN이 게이트 20개를 모두 통과하는 장면">

Atari **Skiing**은 게이트를 놓친 벌점이 경기가 끝날 때 한꺼번에 주어지는 **지연 보상(delayed reward)** 문제입니다.
수업에서 배운 정책 기반·가치 기반 알고리즘 6개를 RL 라이브러리 없이 직접 구현해 같은 문제에 적용하고,
**목표값을 실제 수익(MC)으로 두느냐, 다음 상태 추정치(TD)로 두느냐**가 지연 보상 학습에 어떤 차이를 만드는지,
그리고 할인율 γ와 보상 정의가 결과를 어떻게 바꾸는지 비교했습니다.

오른쪽: 학습된 DQN (재정의 보상, 마지막 체크포인트) — 게이트 20개 모두 통과, 원래 게임 점수 −3,510.

**핵심 결과**
1. 원래(지연) 보상에서는 6개 알고리즘 모두 아무것도 안 하는 직진 정책(−9,013)을 넘지 못했습니다.
2. 벌점의 **시점만** 게이트 통과 순간으로 옮기면(목표는 같음) DQN은 seed 10개 모두 −4,018 ± 468, 놓친 게이트 0.1개.
3. MC(REINFORCE + baseline)는 γ를 키우면 나아지고(−30,030 → −14,743), TD(DQN)는 γ보다 **타깃망 동기화 횟수**가 실제 시야를 정했습니다.
4. 가장 큰 차이는 탐색 방식: on-policy 정책 경사 계열은 엔트로피 0으로 직진에 굳고, off-policy DQN은 경험 재생으로 벗어났습니다.

## 문제 정의

| 항목 | 내용 |
|---|---|
| 환경 | `ALE/Skiing-v5` (Gymnasium 1.4 + ale-py 0.12), sticky action 끔 → 매 판 같은 코스 |
| 상태 | RAM 128바이트 (/255), 화면 + CNN은 비교용 별첨 |
| 행동 | 이산 3개: `NOOP`, `RIGHT`, `LEFT` (1 step = 4프레임) |
| 보상 | 매 step 경과 시간만큼 −6~−7 + **마지막 step에 놓친 게이트 × −500** |
| 종료 | 결승선 통과, 또는 시간 제한 (옆으로 서서 멈추면 −30,000) |

기준선: 무작위 −15,873 ± 1,778 (놓침 16.1) · **직진(항상 NOOP) −9,013** (놓침 11) → 직진을 넘어야 학습했다고 봄.
RAM에서 직접 찾은 주소(스키어 x좌표 `RAM[25]`, 남은 게이트 수 `RAM[107]` 등)는 [`docs/ram_map.md`](docs/ram_map.md).

**보상 재정의 (`redistribute`)**: 게이트를 통과하는 순간 +500, 마지막 벌점은 되돌림 → 보상의 합 = 원래 점수 + 10,000.
정책의 순위는 원래 게임과 같고 **보상을 받는 시점만** 다른, "지연"만 없앤 대조군입니다. 평가는 항상 원래 게임 점수로 합니다.

## 알고리즘

| 알고리즘 | 분류 | 정책·가치를 고치는 기준 | MC / TD |
|---|---|---|---|
| REINFORCE | 정책 기반 | G<sub>t</sub> | MC |
| REINFORCE + baseline | 정책 기반 | G<sub>t</sub> − V(S<sub>t</sub>) | MC |
| Actor-Critic | 정책 기반 | R<sub>t</sub> + γV(S<sub>t+1</sub>) − V(S<sub>t</sub>) | TD (1-step) |
| A2C | 정책 기반 | 위와 같음, 환경 8개 배치 | TD |
| PPO | 정책 기반 | 위와 같음 + clip 0.2 | TD |
| DQN | 가치 기반 | R<sub>t</sub> + γ max<sub>a</sub> Q<sub>target</sub>(S<sub>t+1</sub>, a), 경험 재생 | TD |

공통: PyTorch, MLP 128 → 128 → 128, 학습 1번 = 200만 step. 학습률은 알고리즘마다 후보 3개를 seed 0으로 골랐고(REINFORCE 3e-3, +baseline 3e-4, AC 3e-6, A2C 3e-5, PPO 1e-4, DQN 1e-4), 본 실험은 seed 1~10.

## 결과

발표 자료: [`docs/presentation.pdf`](docs/presentation.pdf) (25쪽, 2026-12-06 발표) · 영상이 들어간 pptx는 [Releases](https://github.com/forwardprop/skiing-delayed-reward-rl/releases)

### 결과 동영상

| ① 학습 전 DQN | ② 학습 후 DQN (재정의 보상) | ③ Actor-Critic (재정의 보상) |
|:---:|:---:|:---:|
| <img src="docs/img/dqn_before.gif" width="160" alt="학습 전 DQN: 나무에 걸려 멈춤"> | <img src="docs/img/dqn_final.gif" width="160" alt="학습된 DQN이 게이트 20개를 모두 통과"> | <img src="docs/img/actor_critic_straight.gif" width="160" alt="Actor-Critic이 직진만 함"> |
| 출발하자마자 꺾어 나무에 걸림 → 시간 초과 −30,000 (앞 15초만) | 게이트 20개 모두 통과, −3,510 | 직진에 굳음: 게이트 11개 놓침, −9,013 |
| [mp4](docs/videos/dqn_before_training.mp4) | [mp4](docs/videos/dqn_after_training.mp4) | [mp4](docs/videos/actor_critic_straight.mp4) |

γ 0.999, ②는 seed 9의 마지막 체크포인트(greedy), ③은 seed 1. `scripts/record_video.py`로 녹화.

### 최종 성능

![학습 곡선 (γ 0.999, seed 10개 평균)](results/analysis/curve_g0.999.png)

γ 0.999, seed 10개, 학습 마지막 20% 에피소드의 원래 게임 점수 평균 ([`results/analysis/table.csv`](results/analysis/table.csv)):

| 알고리즘 | 원래 보상 | 놓친 게이트 | 재정의 보상 | 놓친 게이트 | 직진을 넘은 seed (원래 / 재정의) |
|---|---|---|---|---|---|
| REINFORCE | −25,803 | 18.2 | −19,639 | 16.3 | 0/10 · 0/10 |
| REINFORCE + baseline | −28,223 | 19.4 | −13,245 | 13.6 | 0/10 · 0/10 |
| Actor-Critic | −10,322 | 12.4 | −9,013 | 11.0 | 0/10 · 0/10 |
| A2C | −9,141 | 11.2 | −12,700 | 14.2 | 0/10 · 0/10 |
| PPO | −22,064 | 16.7 | −9,029 | 11.0 | 0/10 · 0/10 |
| **DQN** | −28,884 | 16.8 | **−4,018** | **0.1** | 0/10 · **10/10** |

추가 실험 (자세한 해석은 [`docs/STUDY.md`](docs/STUDY.md) 8절)
- **할인 수익 함정**: 원래 보상을 할인하면 "멈춤(시간 초과)"이 무작위보다 좋아 보임 → MC·TD 모두 멈춤으로 무너짐
- **γ 비교** {0.99, 0.999, 0.9999}: 재정의 보상 DQN은 γ와 무관하게 성공, 원래 보상은 γ를 키워도 아무도 직진을 못 넘음
- **타깃망 동기화** {250, 1,000, 2,500, 10,000}: Q값 전파 속도는 동기화 횟수에 비례하지만, 이미 멈춤에 빠진 정책은 탐색이 없어 못 벗어남
- **일반화**: RAM의 물체 x좌표를 옮겨 만든 새 코스에서 원래 코스로만 학습한 DQN은 놓침 5.4개 → 코스를 섞어 학습하면 0.2개
- **화면 + CNN DQN** (Kaggle GPU): RAM과 같은 속도로 같은 최고 점수까지 학습 → RAM 입력이 학습을 쉽게 만든 것은 아님

## 구조

```
skiing_rl/
  envs.py            make_env(): Skiing-v5, RAM/화면 입력, sticky·코스 섞기 옵션
  wrappers.py        SkiingInfo(놓친 게이트 기록), GateBonusReward(보상 재정의), CourseShuffle(새 코스)
  networks.py        MLP, CNN
  agents/            reinforce, reinforce_baseline, actor_critic, ppo(A2C·PPO), dqn
scripts/
  train.py           공통 학습 루프·평가·기록 (모든 알고리즘)
  run_queue.py       experiments/*.txt의 학습 명령을 N개씩 동시에 실행
  analyze.py         seed를 묶어 결과 표·학습 곡선
  eval_robust.py     강건성(sticky, 시작 지연)·새 코스 평가
  record_video.py    결과 동영상
experiments/         실험 대기열 (실제로 돌린 설정 전부)
results/             에피소드별 CSV, 요약 표·그림 (가중치·영상은 커밋하지 않음)
presentation/        발표 PPT 생성 스크립트 (pptxgenjs)
docs/                작업일지, 체크리스트, 공부 노트, RAM 지도
```

## 실행

```bash
pip install torch --index-url https://download.pytorch.org/whl/cpu   # CPU판으로 충분
pip install -r requirements.txt

# 학습 1번 (CPU 1코어로 약 1시간) → results/<이름>/, runs/<이름>/{init,best,last}.pt
python scripts/train.py --algo dqn --reward redistribute --gamma 0.999 --lr 1e-4 --seed 1
python scripts/train.py --algo reinforce_baseline --reward original --lr 3e-4 --seed 1

# 실험 묶음 (동시에 4개), 결과 정리, 영상, 강건성 평가
python scripts/run_queue.py experiments/tune.txt -j 4
python scripts/analyze.py
python scripts/record_video.py runs/dqn_redistribute_g0.999_s1/last.pt
python scripts/eval_robust.py runs/dqn_*/last.pt --episodes 20 -j 4
```

`--algo`: `reinforce`, `reinforce_baseline`, `actor_critic`, `a2c`, `ppo`, `dqn`, `double_dqn` ·
`--reward`: `original`(원래), `redistribute`(재정의), `add`(보너스만 더함, 비교용) ·
그 밖에 `--obs screen`(화면 + CNN), `--sticky 0.25`, `--course-shuffle 15`, `--target-sync`, `--ent-coef`

## 느낀 점

정책 기반 방법이 무조건 더 좋을 줄 알았는데, 그렇지 않았습니다. 어떤 문제를 푸느냐에 따라 가치 기반 방법이 더 좋은 경우도 있었습니다.
이 프로젝트에서는 재정의 보상에서 가치 기반인 DQN만 직진 정책을 넘었고, 정책 기반 5개는 모두 넘지 못했습니다. 다만 가치 기반은 DQN 하나만 해 봤고, 차이가 탐색 방식(on-policy / off-policy)에서 왔을 수도 있어서 아래 향후 계획 1번으로 확인해 보려 합니다.

## 향후 계획 (아직 하지 않음)

아래 두 가지는 다음에 해 보고 싶은 실험이며, 아직 구현하거나 돌린 결과가 없습니다.

1. **정책 기반 off-policy 방법**: 이번 실험에서 on-policy 정책 경사 계열(REINFORCE ~ PPO)은 모두 엔트로피 0으로 직진에 굳었고, off-policy인 DQN만 경험 재생으로 벗어났습니다.
   정책을 직접 배우면서 경험 재생을 쓰는 방법으로, 이 차이가 "정책 기반 vs 가치 기반"이 아니라 "on-policy vs off-policy" 때문인지 확인하려 합니다.
   후보: 이산 행동용 SAC ([`docs/STUDY.md`](docs/STUDY.md) 8-6에 다음 단계로 적어 둔 것).
2. **행동 개수 바꾸기**: 지금은 게임의 최소 행동 집합인 `NOOP`, `RIGHT`, `LEFT` 3개를 씁니다.
   행동 개수를 바꿔도 위 결과(정책 경사 계열이 직진에 굳고, 재정의 보상의 DQN은 성공)가 유지되는지 보려 합니다. 구체적인 방법은 아직 정하지 않았습니다 (후보 예: 전체 행동 집합으로 늘리기, 2개로 줄이기).
   참고: ALE의 전체 행동 집합(`full_action_space=True`)은 Skiing에서 9개지만, 짧은 시험(ale-py 0.12.1)에서는 `UP`·`DOWN`이 들어간 행동이 모두 `NOOP`·`RIGHT`·`LEFT` 중 하나와 똑같이 움직였습니다. 그래서 개수만 늘고 새로운 움직임은 생기지 않을 수 있습니다.

## Acknowledgements

- 알고리즘 구현은 『밑바닥부터 시작하는 딥러닝 4』(사이토 고키, 한빛미디어, 2024)의 예제 코드
  ([WegraLee/deep-learning-from-scratch-4](https://github.com/WegraLee/deep-learning-from-scratch-4), MIT License)를 바탕으로 수정했습니다.
  원본을 바탕으로 한 파일은 파일 맨 위에 출처와 바꾼 내용을 표기합니다.
- 충북대학교 지능로봇공학과 「강화학습」(2026-2) 텀 프로젝트로 진행했습니다.
- 코드 작성, 실험 진행, 문서 정리에 Anthropic의 AI인 Claude(claude.ai, Claude Code)의 도움을 받았습니다.

## License

[MIT](LICENSE)
