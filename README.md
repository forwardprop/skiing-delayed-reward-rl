# Skiing: Delayed-Reward RL

> Comparing DQN, REINFORCE and Actor-Critic on Atari Skiing, a delayed-reward problem
> (CBNU Reinforcement Learning term project)

Atari **Skiing**은 게이트를 놓친 벌점이 에피소드가 끝날 때 한꺼번에 주어지는 **지연 보상(delayed reward)** 문제로, DQN 계열이 특히 고전하는 게임으로 알려져 있습니다.
이 프로젝트는 수업에서 배운 가치 기반·정책 기반 알고리즘을 같은 문제에 적용해, **목표값을 무엇으로 두느냐(MC 수익 vs TD 목표)** 가 지연 보상 학습에 어떤 차이를 만드는지 비교합니다.

> 🚧 진행 중 — 결과 그래프와 영상은 실험이 끝나는 대로 추가됩니다.

## 문제 정의

| 항목 | 내용 |
|---|---|
| 환경 | `ALE/Skiing-v5` (Gymnasium + ALE), sticky action 끔 (`repeat_action_probability=0`) |
| 상태 | RAM 128바이트 (기본, CPU용 MLP) 또는 화면 이미지 (CNN, GPU) |
| 행동 | 이산 3개: `NOOP`, `RIGHT`, `LEFT` |
| 보상 | 매 step 경과 시간만큼 작은 음수(약 −6~−7) + **에피소드 마지막에 놓친 게이트마다 약 −500** |
| 종료 | 결승선 통과, 또는 시간 제한 5분 (옆으로 멈춰 서면 −30,000) |

기준선 (seed 0) → [`results/random_baseline.csv`](results/random_baseline.csv)

| 정책 | 평균 수익 | 놓친 게이트 (/20) |
|---|---|---|
| 무작위 (10판) | −15,873 ± 1,778 | 16.1 |
| 직진 (항상 NOOP) | −9,013 | 11 |

무작위 정책 점수의 절반가량(−6,505 ~ −9,501)이 마지막 step의 게이트 벌점이고, 아무것도 안 하고 직진만 해도 무작위보다 낫습니다. RAM에서 찾은 게임 정보(스키어 위치, 남은 게이트 수 등)는 [`docs/ram_map.md`](docs/ram_map.md)에 정리했습니다.

## 비교할 알고리즘 (계획)

정책 경사의 가중치 Φ<sub>t</sub>를 바꿔 가며 MC ↔ TD 스펙트럼을 비교합니다.

| 알고리즘 | 분류 | 학습 목표 / Φ<sub>t</sub> | 지연 벌점 전달 |
|---|---|---|---|
| REINFORCE | 정책 기반 | G<sub>t</sub> (MC) | 에피소드 끝 벌점이 그대로 반영, 분산 큼 |
| REINFORCE + baseline | 정책 기반 | G<sub>t</sub> − V(S<sub>t</sub>) | 분산 감소 |
| Actor-Critic | 정책 기반 | R<sub>t</sub> + γV(S<sub>t+1</sub>) − V(S<sub>t</sub>) (TD) | 크리틱을 거쳐 천천히 |
| DQN / Double DQN | 가치 기반 | R<sub>t</sub> + γ max Q(S<sub>t+1</sub>, a) (TD) | 가장 느릴 것으로 예상 |

하이퍼파라미터 비교: 할인율 γ ∈ {0.99, 0.999, 0.9999} 외.
평가지표: 원래 게임 점수, 놓친 게이트 수, 학습 곡선.

## 구조

```
skiing_rl/        환경 생성(make_env), 래퍼(게이트 기록·보상 재정의), 공용 유틸
scripts/          실행 스크립트 (random_baseline.py, 이후 train_*.py)
notebooks/        Colab 실행용 노트북 (colab_run.ipynb)
results/          에피소드별 CSV·요약 그래프 (작은 파일만 커밋)
docs/             작업일지(WORKLOG.md), 체크리스트(CHECKLIST.md), 공부 노트(STUDY.md), RAM 지도, README용 그림
```

## 실행

```bash
pip install -r requirements.txt
python scripts/random_baseline.py --episodes 10
```

Colab: `notebooks/colab_run.ipynb`를 열어 위에서부터 실행 (사용법은 노트북 첫 셀 참고).

## Acknowledgements

- 알고리즘 구현의 일부는 『밑바닥부터 시작하는 딥러닝 4』(사이토 고키, 한빛미디어, 2024)의 예제 코드
  ([oreilly-japan/deep-learning-from-scratch-4](https://github.com/oreilly-japan/deep-learning-from-scratch-4), MIT License)를 바탕으로 수정했습니다.
  원본을 바탕으로 한 파일은 파일 맨 위에 출처를 표기합니다.
- 충북대학교 지능로봇공학과 「강화학습」(2026-2) 텀 프로젝트로 진행했습니다.

## License

[MIT](LICENSE)
