# CLAUDE.md — 프로젝트 안내 (Claude 세션용)

이 레포는 **두 곳의 Claude가 번갈아** 작업합니다: claude.ai 클라우드 세션과 사용자 컴퓨터의 Claude Code.
두 세션은 대화 내용을 공유하지 않으며, **공유되는 것은 이 GitHub 레포뿐**입니다.
그래서 맥락은 전부 이 파일, `docs/WORKLOG.md`, `docs/CHECKLIST.md`에 남깁니다.

## 세션 시작할 때
1. `git pull --rebase`
2. `docs/WORKLOG.md`의 **가장 최근 항목**과 `docs/CHECKLIST.md`를 읽고, 다음 할 일을 사용자에게 한 줄로 확인
3. 사용자가 Colab에서 올린 결과(`results/`)가 있으면 먼저 확인

## 세션 끝낼 때 (또는 큰 단계 하나를 마칠 때)
1. `docs/WORKLOG.md` **맨 위**에 새 항목 추가 (형식은 파일 안의 템플릿)
2. `docs/CHECKLIST.md` 체크 상태 갱신, 새로 생긴 할 일 추가
3. **`docs/STUDY.md` 갱신**: 새 코드·알고리즘·하이퍼파라미터·실험 결과가 생기면 해당 절을 채움 (한 줄 요약 → 자세히 → 코드 위치 → 예상 질문 → 스스로 점검)
   - **비판적으로 진행** (사용자 요청): 새 결정·결과마다 예상 비판과 대응을 STUDY.md 11절 표에 추가. 실험 전에 가설과 "반대로 나오면"의 해석을 적어 둘 것. 대응 못 한 비판은 숨기지 말고 한계로 표시.
4. **`README.md` 갱신**: 결과·실행 방법·구조가 바뀌었으면 README도 같이 (11-29까지 README만 초기 상태로 남아 있었음)
5. 커밋·push — 다른 쪽 세션이 이어받을 수 있게 **작업 도중이라도 push**

## 사용자
- 충북대 지능로봇공학과 「강화학습」 수강생, GitHub `forwardprop`. 대화는 한국어.
- **코드와 개념을 전부 직접 이해해야 함** (발표·면접 대비). 코드는 읽기 쉽게, 핵심 부분은 주석으로 설명하고, 새로 넣은 개념은 대화에서 설명할 것. 공부용 정리는 `docs/STUDY.md`에 누적.
- 컴퓨터 사양이 높지 않음 → 기본은 CPU(RAM 입력), GPU가 필요한 실험만 Colab.
- **오래 걸리는 작업(학습·실험 묶음·큰 설치)은 시작 전에 예상 시간을 먼저 알릴 것.** 토큰 낭비 없이 효율적으로 (긴 실행은 백그라운드, 결과는 요약만 읽기).

## 커밋 규칙
- 작성자: `forwardprop <313776354+forwardprop@users.noreply.github.com>` (레포 로컬 git config로 설정)
- AI 사용을 숨기지 않기로 함 → Claude가 만든 커밋에는 `Co-Authored-By` 줄을 **넣는다**.
- 모델 가중치·영상·실행 기록은 커밋하지 않음 (`.gitignore`). CSV·요약 PNG처럼 작은 결과만 `results/`에.
  예외(11-29 사용자 결정): 골라 놓은 **대표 실행 영상**은 포트폴리오용으로 `docs/videos/`에 커밋, 영상이 든 pptx는 GitHub Release에 첨부 — **12-07 완료** (Release `v1.0`, `docs/presentation.pdf`)
- **레포는 2026-12-07부터 public** → 학번·이메일·토큰·서버 접속 정보 같은 개인정보는 커밋하지 않음
- 밑시딥4 코드를 바탕으로 한 파일은 맨 위에 출처 주석:
  `# Based on deep-learning-from-scratch-4/<경로> (MIT License, Koki Saitoh)` + 수정 내용 한 줄

## 과제 요구사항 (강의 11장 p.29)
- Gym 환경 하나에 **수업에서 배운 RL 알고리즘**을 적용, 여러 개 비교 가능. 프레임워크: DeZero 또는 PyTorch.
- **알고리즘은 직접 구현** (사용자 확인). Stable-Baselines3·RLlib 등 RL 라이브러리 사용 금지. 수업 실습 코드(밑시딥4)를 바탕으로 수정.
  Gymnasium·ALE(환경), PyTorch/DeZero, NumPy, Matplotlib은 사용.
- 보고서는 **PPT**, 전원 발표 **2026-12-06(일)** (사용자 확인). 일정·실험 계획은 `docs/CHECKLIST.md` 4절
  1. 문제 정의: 환경 설명, state·action·reward 정의
  2. 적용 방법: 알고리즘, 하이퍼파라미터 설정
  3. 결과: 학습 그래프, **결과 동영상**, 분석(알고리즘 비교, 하이퍼파라미터 비교)
  4. 결론 / 별첨: 프로그램 소스

## 배운 범위 (강의자료 기준) — 이 밖의 알고리즘은 쓰지 않음
- 실습 코드까지: Q-learning, SARSA, MC, Q-Network, **DQN**(경험 재생, 타깃 네트워크), Simple PG, **REINFORCE**, **REINFORCE + baseline**, **Actor-Critic**(1-step TD), CNN 특징 추출 + CarRacing 예제
- 개념만: Double DQN, PER, Dueling DQN, A2C/A3C, PPO, DDPG, SAC
- 수업에 없음: GAE/λ, n-step → 쓰지 않음
- **Actor-Critic 발전형** (2026-11-25 사용자 결정): A2C·PPO 구현(이점은 1-step TD). A3C는 A2C와 같은 알고리즘(비동기만 다름)이라 A2C로 대표, DDPG는 연속 행동 전용이라 제외.
  **SAC는 시간 남으면 마지막(4단계)에만** — 강의는 연속 행동용(11강 p.12)이라 이산판은 강의 밖 변형(2019 논문). 하게 되면 별첨으로, 출처 명시. 안 하면 결론에서 "엔트로피 붕괴의 대책"으로 소개
- **보상 재정의(게이트 통과 중간 보상)는 사용하기로 결정** (사용자 결정, 교수님 확인 없이 진행).
  근거: 07강 p.20 응용 표(오차 감소 +, 진척 + 같은 중간 보상 예시), 01강 p.13 희소·지연 보상, 과제 요구사항 "reward 정의".
  조건: 원래 보상 실험도 함께 보고하고, 평가는 항상 원래 게임 점수로.
  방식: `GateBonusReward(mode="redistribute")` 기본 — 통과 시 +500, 마지막 벌점은 되돌림 → 합 = 원래 점수 + 10000(목표 동일). `mode="add"`는 게이트 가치가 2배가 되는 비교용.
- 수업에서 이미 다룬 환경(피함): CartPole, MountainCar, CarRacing, 그리드월드

## 환경: Atari Skiing (`ALE/Skiing-v5`)
- `skiing_rl/envs.py`의 `make_env()` 사용. sticky action 끔(`repeat_action_probability=0`) → 매 에피소드 같은 코스.
- 관측: RAM 128바이트(기본) 또는 화면. 행동: `NOOP`, `RIGHT`, `LEFT`.
- 보상(직접 확인): 매 step −6~−7(경과 시간), **마지막 step에 놓친 게이트 벌점이 한꺼번에**(게이트당 약 −500).
- 무작위 정책: 10판 평균 −15,873 ± 1,778, 에피소드 약 1,000 step, RAM 입력 한 판 약 0.3초(CPU).
- 핵심 질문: **지연 보상에서 MC(REINFORCE) vs TD(Actor-Critic, DQN)가 어떻게 다른가** — 10강 요약의 Φₜ 정리와 연결.
- 대안: Skiing이 가능성 테스트에서 안 되면 **MuJoCo Swimmer**(γ 영향 분석)로 전환.

## 강의자료·실습 코드
- **강의 내용 요약은 `docs/course_notes.md`** — 원본 PDF가 없어도 이걸로 배운 범위·수식·슬라이드 쪽수를 확인.
- 강의 슬라이드 PDF는 **커밋하지 않음** (나중에 공개 예정, git 기록에 남음). 로컬은 `reference/slides/`에 두면 됨 (`.gitignore`로 제외). 클라우드 세션은 대화 첨부로 받음.
- **실습 코드는 전부 밑시딥4 공개 코드** (교수님 별도 코드 없음): DQN `ch08/dqn.py`, 경험 재생 `ch08/replay_buffer.py`, `ch09/simple_pg.py`·`reinforce.py`·`actor_critic.py`, PyTorch판 `pytorch/`.
  로컬: `git clone https://github.com/WegraLee/deep-learning-from-scratch-4.git reference/dlfs4`
  **옛 gym API**(4개 반환)라서 Gymnasium(5개 반환, terminated/truncated)에 맞게 고쳐 쓸 것.

## 로컬 실행 환경
- 레포 안 `.venv/` (virtualenv, git 제외): `.venv/bin/python scripts/...`. torch CPU판, gymnasium 1.4.0, ale-py 0.12.1 (`requirements.txt`에 고정).
- 사용자 컴퓨터: CPU 4코어, RAM 18GB, GPU 없음, sudo 없음. 측정한 학습 속도(4개 동시): REINFORCE 약 690, DQN(매 step 갱신) 약 380, Actor-Critic 약 260 step/s.
- RAM 입력 실험은 로컬이 무료 Colab(2코어)보다 빠름. 11-26부터 본 실험은 Oracle 서버(아래 Colab 절 참고), 노트북은 분석·짧은 실험용.

## Oracle 서버 (본 실험, 2026-11-26~, 체험 크레딧 기한 약 12/26)
- **2026-12-07 Terminate 완료** (발표 후, 사용자 결정). 아래 내용은 기록용 — 서버는 이제 없음. 체크포인트는 노트북 `runs_server/`
- `skiing-e5` (E5.Flex 6 OCPU = vCPU 12, 24GB, 도쿄). 접속 `ssh -i ~/.ssh/oci_skiing ubuntu@161.33.217.181` (키는 사용자 노트북에만). 관리는 로컬 Claude Code가 OCI CLI·SSH로
- 실행: tmux 안에서 `remote_runner.py experiments/oracle_<n>.txt -j 12 --label oracle<n>` → 30분마다 push 전용 clone(`~/push-clone`)에서 results/ push. 다음 대기열은 `while tmux has-session -t <앞 세션>; do sleep 60; done; ...`로 이어 붙임
- **서버 레포에서 `git pull` 금지** (push-clone이 올린 results/와 충돌). 코드·대기열 갱신은 `git fetch && git checkout origin/main -- <파일>`
- 진행 확인: `tail runs/logs/queue_oracle<n>.log`. 끝나면 `runs/*/best.pt`를 노트북으로 scp한 뒤 인스턴스 Terminate

## Colab
- **2026-11-26부터 실험은 Oracle 서버에서만** (12 vCPU, `scripts/remote_runner.py`, 결과 30분마다 자동 push — WORKLOG 11-26). **Colab은 화면+CNN처럼 GPU가 꼭 필요한 실험(4단계, 선택)에만** 쓰고, 그 경우 아래 중간 push가 실제로 되는지부터 확인.
- `notebooks/colab_run.ipynb`: GitHub 토큰(Colab 보안 비밀 `GH_TOKEN`, 이 레포 Contents 읽기·쓰기)으로 clone → `scripts/run_queue.py`로 대기열 실행(2개 동시) → **30분마다 중간 push**(push 전용 clone에 results/ 복사해서 올림 — 학습 중인 폴더에서 pull하면 쓰는 중인 CSV 때문에 실패). 2026-11-25 개편, push 함수는 로컬 가짜 원격으로만 확인 → **Colab 실제 실행은 아직 미확인**.
- 로컬과 Colab은 **서로 다른 대기열 파일**을 돌릴 것 (같은 실험이면 결과 폴더가 겹침). 분석은 `summary.json` 있는 폴더만.
- 드라이브 연결은 `USE_DRIVE = True`일 때만(긴 학습의 체크포인트·영상 보관용).
- Colab에서 결과를 push하므로, 로컬 작업 전에는 항상 `git pull --rebase`.
