# 체크리스트

진행하면서 `[ ]` → `[x]`로 바꾸고, 새로 생긴 할 일은 해당 단계에 추가합니다.
누가 했는지는 `docs/WORKLOG.md`에 남깁니다.

## 0. 준비
- [x] 환경 선택: Atari Skiing (대안: MuJoCo Swimmer)
- [x] 레포 생성, LICENSE(MIT + 밑시딥4 원저작자), README, `.gitignore`
- [x] `make_env()` — RAM/화면 입력, sticky action 끔
- [x] 무작위 기준선 (평균 −15,873) → `results/random_baseline.csv`
- [x] Colab 노트북: clone → 실행 → push 동작 확인
- [x] 작업일지·체크리스트·CLAUDE.md
- [x] 발표 날짜 확인 → **2026-12-06(일)**
- [x] 로컬 학습 환경 `.venv` (torch CPU, gymnasium 1.4.0, ale-py 0.12.1 고정), 학습 속도 측정
- [x] 구현 방식 결정: RL 라이브러리(Stable-Baselines3 등) 없이 직접 구현 (수업 실습 코드 기반)
- [x] 보상 재정의 사용 결정 (근거: 07강 p.20 응용 표 / 원래 보상 결과도 함께 보고, 평가는 원래 점수)
- [x] 로컬 컴퓨터에 레포 clone, Claude Code 실행 확인
- [x] 로컬: 강의 PDF를 `reference/slides/`에 복사, 밑시딥4 코드를 `reference/dlfs4/`에 clone (한국어판 WegraLee/deep-learning-from-scratch-4)
- [x] 강의 내용 요약 `docs/course_notes.md` (Claude Code가 PDF 없이도 배운 범위 확인 가능)

## 1. 환경 분석
- [x] RAM에서 스키어 x좌표 주소 찾기 → `RAM[25]` (docs/ram_map.md)
- [x] RAM에서 게이트 관련 주소 찾기 → `RAM[107]` 남은 게이트 수(BCD)
- [x] 놓친 게이트 수를 `info`에 기록하는 래퍼 (`SkiingInfo`)
- [x] 보상 재정의 래퍼 (`GateBonusReward`, 통과 시 +보너스, `info["original_reward"]` 보존)
- [x] 보상 재정의 수정: `redistribute`(벌점 시점만 이동, 합 = 원래 + 10000) 기본, `add`는 비교용
- [x] 기준선에 "놓친 게이트 수"와 직진(NOOP) 정책 추가 → 직진 −9,013 / 무작위 −15,873
- [ ] (필요하면) 다음 게이트 위치 RAM 분석 — 물체 슬롯이 돌아가며 바뀌어 보류
- [x] 결과 영상 녹화 동작 확인 — `scripts/record_video.py <체크포인트>` (로컬 확인, Colab은 미확인)

## 2. 알고리즘 구현 (배운 범위만)
- [x] 공통: 학습 루프, CSV 로그, 체크포인트, 평가 (`scripts/train.py`)
- [x] REINFORCE
- [x] REINFORCE + baseline
- [x] Actor-Critic (1-step TD)
- [x] DQN (경험 재생 + 타깃 네트워크)
- [x] (선택) Double DQN (`--algo double_dqn`)
- [x] `/code-review` (8건 중 7건 수정, 2026-11-25)
- [x] PPO + A2C (`--algo ppo` / `a2c`, 같은 코드). 이점은 1-step TD, GAE·엔트로피 보너스 안 씀 (STUDY 8-6)

## 3. 가능성 테스트 → 진행 여부 결정
- [x] RAM 입력 + 알고리즘 4개로 짧게 학습 → DQN(redistribute)이 직진을 넘음 (STUDY 8-5)
- [x] **결정**: Skiing 계속 (WORKLOG 11-25 (2))

## 4. 실험 (2026-11-24 확정: A안, 약 150번 학습, 순수 계산 약 50시간)
설계: **알고리즘(MC ↔ TD) × 보상 시점(원래=지연 / `redistribute`=즉시)**. `redistribute`는 목표는 그대로, 벌점 시점만 바꿔 "지연"만 없앤 대조군.
알고리즘 4개 = REINFORCE, REINFORCE+baseline, Actor-Critic, DQN. 학습 1번 = 200만 step. 로컬 4개 동시, Colab은 추가 병렬.
DQN: **4 step마다 갱신**(Nature DQN 2015 Atari 설정, 1 step = 4프레임), **타깃망 동기화는 1만 step마다**(강의는 20 에피소드마다, Skiing은 에피소드 길이가 528~4,507로 들쑥날쑥).
- [x] 1단계 튜닝 (실제 약 5시간 반): 학습률 3개 × 알고리즘 6개(+A2C·PPO), 같은 튜닝 예산. + DQN 매 step vs 4 step 비교 → 매 step이 확실히 좋음 (STUDY 8-7)
- [x] DQN 갱신 주기 = 매 step (사용자 결정)
- **(11-26 결정) 실험은 Oracle 서버(12 vCPU, `-j 12`)에서만, 노트북은 분석·다른 작업용. Colab 안 씀.** `stage2_local.txt`·`stage2_colab.txt`는 `oracle_1.txt`로 대체(참고용으로만 남김)
- [x] lr 선택 기준 = 후반 20% 평균 (사용자 결정, Claude Code 추천 D1). 두 기준이 다른 lr을 고른 baseline·PPO만 검증 seed 100~102 × 100만 step으로 결정 (STUDY 11절 #28·#29)
- [x] **Oracle 1차 `experiments/oracle_1.txt` (97번, 예상 약 16~20시간)**: ① lr 검증 12번 → ② 2단계 4개 알고리즘(AC·DQN·REINFORCE·A2C) × 보상 2 × seed 1~10 = 80번 → ③ DQN ε 0 진단 × seed 1~5 (11절 #30)
- [x] Oracle 2차 `oracle_2.txt` **작성 완료(11-26, 124번, 예상 약 12시간)**, 서버 tmux `rl2`가 1차 끝나면 자동 시작(`--label oracle2`): ⓪ 엔트로피 β 고르기 4번 → baseline 3e-4·PPO 1e-4 2단계 40번 → 3단계 γ 비교 **seed 5**(사용자 결정 D3, 80번). 4단계는 3차로
- [x] (D5, 별첨) 엔트로피 보너스 진단: A2C·PPO, β 2개(seed 0으로 고르고 본 실험 seed 1~5). **11-26 구현 완료** (`--ent-coef`, β {0.01, 0.05} 사용자 확인, STUDY 8-8·11절 #31). 고르기 4번은 11-26 노트북에서 실행(`ent_select_local.txt`) → **β 0.01**(A2C·PPO 모두) → `oracle_3.txt` 10번, 서버 tmux `rl3`가 2차 뒤에 자동 시작 (약 1시간)
- [x] **Oracle 4차 `oracle_4.txt` (DQN 동기화 주기 {250, 1000, 2500}, 24번, 11-27 07:23 UTC 시작, 약 4시간)** — 원래 보상 γ 0.9999 실패가 TD 전파 한계(동기화 횟수)인지 확인 (STUDY 8-10, 11절 #33) — 완료(11-27, STUDY 8-10)
- [ ] ~~MC 타깃 DQN~~ — 하지 않음 (5차가 마지막, 탐색 문제 앞에서는 같이 막힐 가능성). 결론에서 "다음 단계"로만
- [x] (D6) 평가 전용 코스 섞기 — 11/29까지 다른 일이 끝나면 — 완료(11-28, 8-11 결과 1)
- [ ] **실험 목록 동결: 5차(`oracle_5.txt`)가 마지막** (11-27 사용자 결정, 원래 12/1). 이후는 재실행만 — (이후는 재실행만, D8). Terminate 전에 `runs/*/best.pt` 체크포인트를 노트북으로 scp
- [x] 3단계 γ 비교: 알고리즘 4 × 보상 2 × γ {0.99, 0.9999} × seed 5 = 80번
- [x] 4단계 추가 (약 5시간): sticky action 평가(학습 없음), (선택) Double DQN, `add` 방식, 화면+CNN(Colab GPU) — sticky 평가·화면+CNN(Kaggle GPU, 8-12) 완료 11-28. Double DQN·add는 기존 결과로 대체
- [ ] (선택, 맨 마지막) 이산 SAC: 구현 약 1시간 + 튜닝 1.5시간 + seed 몇 개. 강의 밖 변형이라 별첨으로, 가능하면 교수님께 먼저 확인. 안 하면 결론에서 "다음 단계"로 소개
- 우선순위대로 진행. 2단계까지만 끝나도 발표가 성립하게. 3단계 이후는 가능성 테스트 결과로 확정.
- 결과 파일은 실험마다 다른 이름(`results/<algo>_<reward>_g<γ>_s<seed>.csv`) → 로컬·Colab push 충돌 방지. Colab 노트북은 중간 push 추가.

### 일정
- (11-27 갱신) 실험은 5차로 끝, **11/28부터 그래프·영상·PPT** → 12/6 발표
- 11/24~26 구현 + 가능성 테스트 · 11/26~27 튜닝 · 11/27~12/2 실험 · 12/3~5 그래프·영상·분석·PPT·연습 · **12/6 발표**

- [x] 강건성 평가: sticky action 25%, 시작 시 무작위 대기 환경에서 최종 정책 평가 (STUDY 11절 #3 — Skiing은 코스가 하나뿐이라 새 맵 테스트는 불가) — **11-26 `scripts/eval_robust.py` 완료, 튜닝 체크포인트 결과 STUDY 8-9** → [x] 본 실험 체크포인트(서버)로 실행 (`main_last.csv`), 결과·영상은 last 기준(11절 #32)
- [x] (선택) 무작위성 켜고 학습 vs 끄고 학습 비교 — 외운 정책인지 확인 — 완료(11-28 서버 6차, 8-11 결과 2: 안 고쳐짐)
- [x] (선택, 본 실험 후 시간 남으면) **평가 전용 코스 섞기**: 새 물체가 나타날 때마다 `RAM[62..69]` x좌표를 무작위로 옮겨 다른 코스 만들기 → 학습된 정책을 섞인 코스 몇 개에서 평가. 학습까지 섞는 건 실험 수가 2배라 하지 않음 (예상 작업 반나절~하루) — 완료(11-28). **학습까지 섞기도 함**(서버 7차, 8-11 결과 3: 새 코스 놓침 5.4 → 0.2)
- [x] Oracle 인스턴스: 발표(12/6)까지 재실행 보험으로 유지 → 발표 후 Terminate (사용자 확인). 체크포인트는 노트북 `runs_server/`에 전부 백업 — **12-07 Terminate(부트 볼륨도 삭제)**, 서버에만 있던 결과 없음 확인
- [x] 모든 알고리즘 같은 총 step 수·튜닝 예산·seed 3개 이상 (STUDY 11절 #5) — 학습 1번 200만 step, 학습률 후보 3개씩, 본 실험 seed 1~10 (README)
- [x] 실험 전에 가설과 "반대로 나오면" 해석을 STUDY에 적기 (11절 #6) — STUDY 8-5·8-7·8-9·8-10

## 5. 결과 정리
- [x] 학습 곡선 그래프 (알고리즘별, γ별) — `scripts/analyze.py` 작성(11-26), 4~7차 포함 최종본 11-29: seed 묶어 `results/analysis/table.csv` + `curve_g<γ>.png`. 튜닝 표(STUDY 8-7)와 값 일치 확인
- [x] 결과 표: 최종 점수, 놓친 게이트 수, 무작위 대비 — PPT 초안(11-29)
- [x] 결과 동영상: 학습 초기 vs 최종 (11-29, `videos/ppt/` 3개, git 제외): DQN redistribute γ0.999 seed 9 init(15초로 자름)·last(−3,510, 놓침 0) + Actor-Critic seed 1 last(직진 −9,013). seed 9 = last.pt greedy 점수 1등 → 슬라이드에 "가장 잘된 seed" 명시
- [x] 분석: 지연 보상에서 MC vs TD 차이 해석 — PPT 초안(11-29)

## 6. 보고서 (PPT)
- [x] 1) 문제 정의 — 환경, state·action·reward — PPT 초안(11-29)
- [x] 2) 적용 방법 — 알고리즘, 하이퍼파라미터 표 — PPT 초안(11-29)
- [x] 3) 결과 — 그래프, 동영상, 비교 분석 — PPT 초안(11-29)
- [x] 4) 결론 — PPT 초안(11-29)
- [x] 별첨: 소스 (레포 링크 또는 코드) — PPT 초안(11-29)
- [x] PPT 초안 다듬기: 표지 이름·학번(○○○) 채우기, 발표 시간에 맞춰 장 수 조정(본문 20장 + 별첨 4장) — 12-07 공개본 표지는 학번 대신 `github.com/forwardprop`(사용자 결정), `docs/presentation.pdf` 25쪽
- [x] AI 활용 명시 여부 결정 — 12-12 README Acknowledgements에 명시 (사용자 결정)
- [ ] `docs/STUDY.md`의 예상 질문을 소리 내어 답해 보기, 스스로 점검 항목 모두 체크
- [ ] 발표 연습
- [x] **2026-12-06 발표 완료**

## 7. 포트폴리오 (채점 후)
- [x] README 완성 — 결과 그래프, GIF, 실행 방법 (11-29)
- [x] **(발표 후, 11-29 사용자 결정 — 그전엔 PPT·영상을 고칠 수 있어서 올리지 않음)** 결과물 올리기 — 12-07 완료
  - 대표 영상 3개(`videos/ppt/`: 학습 전 DQN, 학습 후 DQN, 직진에 굳은 AC)를 `docs/videos/`에 커밋, README 결과 절에 "학습 전 → 후"로 연결
  - PPT를 PDF로 내보내 레포에 커밋 (GitHub에서 바로 보이게) → `docs/presentation.pdf` (표지는 이름·학번 대신 `github.com/forwardprop`, 사용자 결정)
  - 영상이 들어간 pptx는 GitHub Release에 첨부 (git 기록에 안 남게) → Release `v1.0`
- [x] 레포 About: 설명, 토픽 (12-07: 알고리즘 5개 명시, a2c·ppo·reward-shaping 추가)
- [x] public 전환 (12-07, 사용자 결정)
