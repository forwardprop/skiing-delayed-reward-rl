# 작업일지

새 항목은 **맨 위**에 추가합니다. 작업 환경은 `클라우드`(claude.ai), `로컬`(컴퓨터의 Claude Code), `Colab`, `직접`(사용자) 중 하나로 적습니다.

<!-- 템플릿
## YYYY-MM-DD · 작업 환경
**한 일**
-
**결정 / 알게 된 것**
-
**다음 할 일**
-
-->

## 2026-12-07 · 로컬 (발표 후 포트폴리오 공개, Oracle 정리)
**한 일**
- 12-06 발표 끝남 → CHECKLIST 7절 진행
- 대표 영상 3개 `docs/videos/`(학습 전·후 DQN, 직진에 굳은 Actor-Critic) + README용 GIF 2개 `docs/img/` 추가. README 결과 절에 "결과 동영상" 표, PDF·Release 링크
- PPT 표지 `○○○ (학번)` → `「강화학습」 github.com/forwardprop`(`build_deck.js`), 다시 만든 뒤 LibreOffice로 `docs/presentation.pdf`(25쪽). 영상 든 pptx는 **Release `v1.0`**에 첨부(파일명 `skiing_rl_presentation.pptx`)
- `.gitignore`: `videos/` → `/videos/`(루트만), `!docs/videos/*.mp4`
- **레포 public 전환** + About 설명(알고리즘 5개)·토픽(a2c, ppo, reward-shaping) 갱신
- **Oracle `skiing-e5` Terminate**(부트 볼륨 포함). 그 전에 서버 results/가 전부 로컬에 있는지, 체크포인트가 `runs_server/`에 있는지 확인
**결정 / 알게 된 것**
- 사용자 결정: 실제 발표본(PowerPoint에서 고친 판)이 아니라 이 컴퓨터의 초안에 표지만 바꿔 공개. 학번은 공개하지 않음
- 공개 전 git 기록 검사: 토큰·키 없음. 서버 IP는 CLAUDE.md·WORKLOG에 남아 있으나 인스턴스가 없어져 무의미. 첫 커밋 작성자는 Apple 이메일 가리기 주소(그대로 둠)
- LibreOffice PDF는 한글·영문 사이에 띄어쓰기를 조금 더 넣음("MC 와") — 읽는 데 지장 없어 그대로
- 처음 Terminate 명령은 `--wait-for-state`와 함께 성공(exit 0)으로 끝났는데 인스턴스는 RUNNING이었음 → 다시 실행해 TERMINATED 확인
- 이 PC의 `gh`가 오래되어 `gh repo edit --visibility`가 안 됨 → `gh api -X PATCH repos/... -f visibility=public`
**다음 할 일**
- (선택) 이산 SAC 등 남은 항목은 과제와 무관 — 할지 사용자 결정

## 2026-11-29 · 로컬 (최종 표·영상·PPT 초안)
**한 일**
- `analyze.py` 다시 실행 → `results/analysis/table.csv`에 4~7차 태그 실험 14줄 추가(기존 줄·곡선 그림은 그대로)
- 결과 동영상 3개 `videos/ppt/` (git 제외): DQN 재정의 γ0.999 seed 9 학습 전(init, 앞 15초)·후(last, −3,510, 놓침 0), Actor-Critic seed 1 last(직진 −9,013). seed 9 = last.pt greedy 점수 1등. 480×630으로 키움(nearest)
- **PPT 초안** `presentation/`: `make_data.py`(results/ → data.json, 그래프 숫자) + `build_deck.js`(pptxgenjs, 차트는 PowerPoint 기본 차트라 편집 가능, 영상 내장, 슬라이드마다 발표자 노트). 실행: `cd presentation && npm install && node build_deck.js` → `skiing_rl_발표.pptx`(git 제외). 본문 20장(과제 요구 순서: 문제 정의 → 적용 방법 → 결과 → 결론) + 별첨 4장(소스, 화면 CNN, 탐색 진단, DQN 코드)
**결정 / 알게 된 것**
- 디자인: 흰 배경, 가로줄만 있는 표, 맑은 고딕, 파랑(DQN·강조)·빨강(직진 기준선) 두 색만 — "AI 티 나는" 카드·아이콘·장식 줄 없이 (사용자 요청)
- pptxgenjs는 한 문단에 굵은 글씨 등 run이 여럿이면 run마다 `<a:pPr>`를 써서 글머리표가 지워짐 → 저장할 때 문단마다 첫 pPr만 남기도록 후처리
- 결론 축: ① 지연 보상은 MC·TD 모두를 막음 ② 시점만 옮기면 DQN 10/10 ③ MC는 γ로 지연을 견디고 TD는 동기화 횟수에 묶임 ④ 가장 큰 차이는 탐색(on/off-policy)
**다음 할 일**
- 사용자가 PowerPoint에서 열어 확인: 표지 이름·학번, 발표 시간에 맞춰 장 수 조정, 영상 재생 확인
- AI 활용 명시 여부 결정, 발표 연습(STUDY 10절 예상 질문)

**추가 (같은 날)**
- 7번 슬라이드 알고리즘 표: '강의' 열 → '분류'(정책 기반 / 가치 기반) (사용자 요청)
- 제출용 소스 zip `submission/skiing_rl_source.zip` (git 제외): skiing_rl/, scripts/(서버·Kaggle용 제외), experiments/, requirements.txt, LICENSE — md 문서 없이 (사용자 요청). 압축을 풀어 4개 알고리즘 3,000 step 학습·analyze 실행 확인
- README를 최종 결과로 다시 씀(11-24 초기 상태로 남아 있었음) + `docs/img/dqn_final.gif`. CLAUDE.md 세션 끝 규칙에 README 갱신 추가

## 2026-11-28 · 로컬 (추가 실험 4개: 코스 섞기 평가, sticky 학습, 코스 섞기 학습, 화면+CNN)
**한 일**
- `CourseShuffle` 래퍼(`skiing_rl/wrappers.py`): 물체가 화면에 들어올 때 RAM x좌표를 ±N 섞어 새 코스. `eval_robust.py`에 shuffle15·shuffle30 조건, `train.py --course-shuffle`
- 서버 6차 `oracle_6.txt`(sticky 25% 켜고 학습, DQN seed 1~5, 50분), 7차 `oracle_7.txt`(코스 ±15 섞어 학습, DQN seed 1~10, 68분) → `results/robust/{main_shuffle,sticky_train,shuffle_train}.csv`
- 화면+CNN DQN: `networks.CNN`, `ScreenPreprocess`, `--obs screen`. **Kaggle 무료 GPU**(T4, 사용자가 가입·토큰만, CLI로 자동 실행: `kaggle/push.sh <대기열>`, 코드는 비공개 데이터셋) `experiments/kaggle_1.txt` seed 1~3, 4~5시간 → `results/*_screen/`, `results/robust/screen*.csv`
- 서버 체크포인트 전부(282개) 노트북 `runs_server/`로 백업, 화면 체크포인트도 `runs_server/*_screen/`
**결정 / 알게 된 것** (자세히 STUDY 8-11, 8-12)
- 원래 코스 하나로 학습한 DQN: 타이밍 흔들기엔 강하지만 새 코스에서 놓침 0.1 → 5.4(±15) → 코스 배치에 맞춰짐
- sticky 켜고 학습: 안 고쳐짐. seed 5의 갇힘은 ε 0.05 평가로 일부 풀림(85% → 25%)
- **코스 섞어 학습: 새 코스 놓침 0.2(±15), 1.3(±30), sticky 시간 초과 0%, 원래 코스 점수도 그대로** → 일반화는 데이터 다양성이 좌우 (11절 #3 ✅)
- 화면+CNN: RAM과 같은 속도·최고 점수 → RAM은 반칙 아님(11절 #4 ✅). 단 후반 불안정, 새 코스는 더 나쁨
- 사용자: Oracle은 Terminate하지 않고 **발표 때까지 보험으로 유지**(재실행용). 실험은 이걸로 끝, 발표가 복잡해지지 않게
**다음 할 일 (11-29~)**
- `analyze.py`로 최종 표·학습 곡선, 결과 동영상(`record_video.py`, last.pt), PPT 뼈대
- 발표 후 Oracle Terminate(사용자 확인)

## 2026-11-27 (2) · 로컬 (실험 검토 → DQN 동기화 주기 대기열)
**한 일**
- `analyze.py` 전체 실행 → `results/analysis/` 커밋 (2·3단계 + 별첨 31개 설정)
- 실험 검토: DQN 원래 보상의 `q_mean`이 **동기화 1번에 한 step 보상(−0.067)씩만** 내려가 γ 0.999·0.9999에서 학습 끝까지 수렴 안 함(−10, −11.5 vs 참값 −66, −242) → 실질 시야 ≈ 동기화 횟수(약 200 step). γ 0.9999 반대 결과의 원인 후보 (STUDY 8-10, 11절 #33)
- `experiments/oracle_4.txt` (DQN 24번): 원래 보상 γ 0.9999 × 동기화 {250, 1000, 2500} × seed 1~5, γ 0.999 × 1000 × seed 1~5, 대조군 redistribute × {250, 1000} × seed 1~2
- 노트북: `experiments/local_4.txt` 4번(γ 0.99 × 동기화 1000, γ 0.9999 × 동기화 100, seed 1~2, 약 2시간 반, 16:27 KST 시작) — 결과는 노트북 `results/`에 생기므로 **로컬에서 커밋**해야 함
- 서버: tmux `rl4` 시작(07:23 UTC, 12개 동시, **예상 약 4시간 → 11-27 20시 KST 무렵**), tmux `rob`이 rl4 끝나면 강건성 평가(`runs/*/last.pt`, 20판 × 4조건 → `results/robust/main_last.csv`) 후 push

**결정 / 알게 된 것**
- 동기화 주기는 수업 하이퍼파라미터(09강 p.27~30, p.34 "동기화 주기 20") → 본 실험 범위 안. 해석(동기화 1번 = 가치 반복 1번)은 05강 가치 반복 + 09강 타깃망으로 설명
- 사용자 질문 "결승선에 반드시 가게 하면?" → 하지 않음: 멈춤 금지는 게임 규칙 변경, 시간 초과 벌점은 4,507 step째라 TD 시야에 더 안 보임. 결승선을 피할 이유를 없애는 건 redistribute가 이미 함
- MC 타깃 DQN(강의 밖 조합, 별첨 후보)은 4차 결과 보고 결정
- 정책 경사 계열은 더 바꿀 것 없음(엔트로피까지 확인) → 한계로 보고. REINFORCE 계열 γ 비교는 실제 수익이라 유효

**결과 (19시 1차 정리, STUDY 8-10 표)**
- (a) Q값 전파 속도는 동기화 횟수에 거의 비례(1,000까지), 250·100은 학습률 병목·과대 추정 (b) 그래도 정책은 대부분 멈춤 그대로 — 250에서 2/5만 벗어남(결승선까지만, 게이트 15개 놓침) → **탐색 문제** (c) redistribute 대조군은 그대로 성공. γ 0.99는 Q 수렴해도 멈춤 = 목표 탓

- 사용자: 학습률은 이번엔 안 건드림(한 번에 하나만), ε 감쇠 진단 15번 Oracle로 (`oracle_5.txt`, A 동기화 1000+감쇠 100만 / B +끝값 0.2 / C 동기화 1만+감쇠 100만, × seed 1~5). 서버 tmux `rl5`가 `rob`(강건성 평가) 끝나면 `-j 15`로 자동 시작, 약 2시간 20분 → **11-27 23시~자정 KST 무렵**
- **사용자 결정: 5차가 마지막 실험** (동결 12/1 → 11-27로 앞당김). 11-28부터 결과물(그래프·영상·PPT)
- 사용자 질문 "redistribute는 배웠나?" → 방법 자체는 강의에 없음(직접 설계한 보상 정의). 근거 07강 p.20 중간 보상("주행 진척 +"), 01강 p.13 지연 보상, 과제의 "reward 정의". 발표에서 "직접 설계"라고 밝힐 것. 교수님 확인은 사용자 선택으로 남김

**다음 할 일 (11-28~)**
- 5차·강건성 끝나면: `analyze.py`로 8-10 표 최종값, 강건성 결과로 8-9 갱신 → 서버 `runs/*/last.pt`(+best.pt) 노트북으로 scp → 인스턴스 Terminate는 **사용자 확인 후**
- 그래프: 발표용 학습 곡선(알고리즘별·보상별), 결과 표, 동기화 실험 q_mean 그림
- 영상 (`scripts/record_video.py`, last.pt 기준 — 11절 #32): 학습 전 / 원래 보상 DQN(멈춤) / redistribute DQN(완주) 나란히, + sticky 판
- PPT 뼈대 (과제 4항목)
- 서버 4차는 다 끝남(156분) → `analyze.py` 다시 돌려 8-10 표 최종값 확인
- 서버 남은 8번 끝나면 `analyze.py` 다시 돌려 표 갱신(값은 거의 그대로일 것)
- MC 타깃 DQN 할지 사용자 결정 (탐색 문제라면 MC 타깃만으로는 안 풀릴 수 있음 — 가설에 적을 것)
- 4차 결과: q_mean 기울기가 동기화 횟수에 비례하는지, 멈춤에서 벗어나는지 → 8-10 가설 확인. `scripts/analyze.py`는 tag별로 묶음
- 강건성 결과로 STUDY 8-9 갱신, 체크포인트(`runs/*/last.pt`) 노트북으로 scp

## 2026-11-27 · 클라우드 (전체 결과 1차 확인)
**한 일**
- `oracle_1~3` **215개 모두 완료**(summary.json 전부 있음, 마지막 push 11-27 03:11 UTC) → 서버는 그 뒤로 놀고 있음
- `scripts/analyze.py`를 임시 폴더로 돌려 표만 확인 (results/analysis는 로컬이 만들어 커밋할 것)

**결정 / 알게 된 것**
- DQN + redistribute: **γ 0.99·0.999·0.9999 모두 seed 전부 직진을 넘음**, 놓침 약 0.1, 후반 20% 약 −3,900 → 지연만 없애면 γ와 무관하게 해결 (예측대로)
- 원래 보상 γ 0.99: 모두 멈춤·무작위 수준 (예측대로 — 직진이 학습 목표상 최악)
- **예측과 반대: 원래 보상 γ 0.9999에서도 DQN 5/5가 멈춤(−29,513)**, 25만 step 안에 무너짐. STUDY 8-5(271행)는 "0.9999면 순위가 실제 점수와 같아짐"이라 예측 → 학습 목표는 맞아도 **학습 과정**이 못 따라감. 가설(확인 필요): 직진 쪽 벌점은 마지막 한 step에 크게 보여 빨리 전파되고, 멈춤의 손해는 4,507 step에 걸쳐 조금씩이라 TD로 늦게 전파됨 → 초반에 멈춤이 더 좋아 보이고 버퍼가 멈춤 데이터로 채워짐
- 정책 경사 계열은 **어떤 설정에서도 직진을 못 넘음**(0/n). 엔트로피 β 0.01도 해결 못 함: PPO −9,716(엔트로피 0.04, 거의 굳음), A2C −15,780(엔트로피 1.0, 무작위에 머묾) → "굳음만이 원인"은 아님
- DQN `eps0`(ε 끝값 0)은 기본과 차이 없음(−3,977 vs −4,018)

**다음 할 일**
- 로컬: `analyze.py` 결과 커밋, STUDY에 γ 0.9999 반대 결과와 해석을 11절 비판으로 추가(가설은 Q값 변화나 멈춤으로 무너지는 시점 분석으로 확인)
- 서버가 놀고 있음 → 강건성 평가(`eval_robust.py runs/*/last.pt -j 12`)·체크포인트 받기 후 다음 대기열 또는 Terminate

## 2026-11-26 (6) · 로컬 (강건성 평가)
**한 일**
- 사용자: 오라클 크레딧 잔액은 더 신경 쓰지 말 것 (메모리 저장). 엔트로피 보너스는 수업 밖이지만 **별첨으로 유지** (사용자 확인)
- 노트북 1시간 추가 → 강건성 평가 `scripts/eval_robust.py` 작성(`make_env(sticky=)` 추가, 기본 0) + 튜닝 체크포인트 27개 × best·last × 조건 4개 × 20판 실행(22분) → `results/robust/tune_s0.csv`, STUDY 8-9

**결정 / 알게 된 것**
- **가장 잘한 DQN(매 step 갱신)은 sticky 25% + 시작 대기에서도 놓침 0, −3,742** → 코스를 외운 게 아니라 RAM을 보고 고치는 정책 (11절 #3 근거)
- 덜 학습된 정책(DQN lr 3e-4, PPO β 0.05 best)은 흔들면 크게 무너짐
- **best.pt 선택 편향**: DQN 4 step은 best가 det에선 높지만 흔들면 last보다 훨씬 약함 → 결과·영상은 last 기준, best는 참고만 (11절 #32)

**다음 할 일**
- 1차 끝나면(11-27 새벽) `scripts/analyze.py`로 2단계 분석, 서버에서 `eval_robust.py runs/*/last.pt -j 12`
- 4단계 범위 결정(sticky 평가는 위 도구로 해결 → 남은 건 `add` 방식, Double DQN) → 사용자 확인

## 2026-11-26 (5) · 로컬 (브라우저 연결 확인, 분석 스크립트)
**한 일**
- Playwright MCP(브라우저 자동화, 이전 세션에서 등록) 동작 확인: 오라클 콘솔 로그인(사용자 직접) 후 결제 화면 열람. `.playwright-mcp/`는 `.gitignore`
  - 체험 크레딧 잔액은 콘솔에 아직 안 뜸(가입 첫날). 가격표 기준 추정: E5 6 OCPU($0.03/OCPU·h) + 24GB($0.002/GB·h) ≈ **$0.23/h ≈ $5.5/일 → 30일 내내 켜도 약 $165 < $300**
- 엔트로피 β 고르기 4번을 **노트북에서 실행**(사용자가 1시간 비워 줌, `experiments/ent_select_local.txt`, 약 30분) → `oracle_2.txt`에서 빼고 서버에도 반영(120번)
- `scripts/analyze.py`: seed 묶음 결과 표 + γ별 학습 곡선. 튜닝 결과로 STUDY 8-7 표와 값 일치 확인

**결정 / 알게 된 것**
- 1차 중간(seed 1~2, 15~65% 진행, 결론 아님): 원래 보상에서 AC·DQN이 30만 step 안에 멈춤(−30,000)으로 무너짐(할인 수익 함정, 8-5와 같음), A2C만 직진까지 회복. redistribute에서 DQN은 직진을 넘음(약 −5,700). **REINFORCE lr 3e-3 seed 1은 두 보상 모두 10만 step 만에 멈춤에 굳음**(튜닝 seed 0은 직진에 굳음 → seed마다 굳는 곳이 다름)

- **β 고르기 결과**(STUDY 8-8 표): 기준대로 A2C·PPO 모두 **β 0.01**. 엔트로피는 유지됨. PPO β 0.01은 점수가 끝까지 오르고(놓침 17 → 13.7) greedy가 −7,687로 직진을 넘은 적 있음. A2C는 β를 줘도 무작위 수준에서 제자리. 후반 20%는 확률적 정책 점수라 β > 0에 불리한 지표 → greedy와 함께 보고
- `oracle_3.txt`(A2C·PPO × β 0.01 × seed 1~5, 10번) 작성, 서버 tmux `rl3`가 `rl2` 끝나길 기다렸다가 자동 시작
- CLAUDE.md: Oracle 서버 절 추가, Colab은 GPU 필요한 실험에만

**다음 할 일**
- 1차 결과가 쌓이면 `scripts/analyze.py --include-running`으로 중간 점검 (예상 1차 끝 11-27 05~06시 KST, 2차 18시, 3차 19시 무렵)
- 4단계 대기열(sticky action 평가, `add` 방식, Double DQN) 범위 결정 → 사용자 확인

## 2026-11-26 (4) · 로컬 (2차 대기열 + 엔트로피 보너스)
**한 일**
- `experiments/oracle_2.txt` 작성 (124번): ⓪ 엔트로피 β 고르기 4번 → ④ baseline 3e-4·PPO 1e-4 2단계 × 보상 2 × seed 1~10 = 40번 → ⑤ 3단계 γ {0.99, 0.9999} × 핵심 4개(REINFORCE, baseline, AC, DQN) × 보상 2 × seed 1~5 = 80번
- 서버에 연결: tmux `rl2`가 `rl`(1차)이 끝나길 기다렸다가 `remote_runner.py experiments/oracle_2.txt -j 12 --label oracle2` 자동 시작 (로그 `runs/logs/queue_oracle2.log`)
  - 서버 파일은 `git checkout origin/main -- <파일>`로만 갱신 (서버 레포에서 pull하면 push-clone이 올린 results/와 충돌)
- 엔트로피 보너스 구현 (`--ent-coef`, 기본 0 = 기존과 같음) + `run_queue.py` 설정 비교 수정(옛 config에 없는 항목은 기본값으로 봄). 짧은 시험 실행·옛 튜닝 결과 건너뛰기 확인 (STUDY 8-8, 11절 #31)

**결정 / 알게 된 것**
- β 후보 {0.01, 0.05} (사용자 확인). 고르기 = seed 0 × 100만 step 후반 20% 평균
- 서버 실측(12개 동시, 프로세스당): AC 약 340, A2C 약 1,100, DQN 약 300, REINFORCE 약 650 step/s
- 예상: 1차 끝 ≈ 11-26 20~21시 UTC(11-27 05~06시 KST), 2차 약 12시간 → **11-27 18시 KST 무렵**

**다음 할 일**
- 2차 시작 후 약 1시간: `results/tune/*_ent*` 4개로 β 고르기 → `oracle_3.txt` (A2C·PPO × 고른 β × seed 1~5 = 10번 + 4단계) 작성, `rl3`로 2차 뒤에 연결
- 1차 결과가 쌓이면 2단계 중간 분석 (학습 곡선, 놓친 게이트)

## 2026-11-26 (3) · 로컬 (Oracle 1차 이어받음)
**한 일**
- Hermes Agent 사용 중단(사용자 결정): 이후 Oracle 실험 관리는 로컬 Claude Code가 직접 맡음
- 서버 상태 확인: `skiing-e5` RUNNING, `oracle_1.txt` 97개 중 lr 검증 12개 완료·실패 0, 2단계 진행 중 (11:15 UTC 기준 12개 실행 중)
- lr 검증 결과 (seed 100~102 × 100만 step, 후반 20% 평균):
  - PPO lr 1e-4 **−9,013** / lr 1e-3 −9,018 → 6개 모두 엔트로피 0, 직진에 굳음
  - baseline lr 3e-4 **−14,969**(엔트로피 약 1.09, 거의 균등) / lr 1e-3 −16,299(seed별 −9,848·−9,050·−30,000)

**결정 / 알게 된 것**
- **기준(D1) 그대로 적용: PPO lr 1e-4, baseline lr 3e-4** (사용자 확인). 두 lr 모두 직진(−9,013)을 못 넘어 사실상 구분 안 됨 → 발표 표에 그대로 표기 (STUDY 11절 #28)
- **D5 엔트로피 보너스 별첨 진행** (사용자 확인): A2C·PPO, β 2개(seed 0으로 선택) → seed 1~5. 본 비교에는 넣지 않음(수업 밖). DQN ε 0 진단(#30)과 짝: "탐색을 빼면 굳고, 넣으면 풀린다"
- 참고: tmux 출력 사본 `runs/remote_runner.out`은 `runs/` 폴더가 없어 생성 안 됨 — 개별 로그와 `runs/logs/queue_oracle.log`는 정상

**다음 할 일**
- 첫 자동 push(11:26 UTC 예정) 확인
- `oracle_2.txt` 작성: baseline lr 3e-4·PPO lr 1e-4 2단계 40번 + 3단계 γ 비교 seed 5 → 1차 대기열 끝나면 이어서 실행
- 엔트로피 보너스 코드 설명 → 사용자 확인 후 구현, 대기열에 추가

## 2026-11-26 (2) · 로컬 (Oracle 서버 준비)
**한 일**
- 노트북 OCI CLI 설정 완료 (`~/.oci/config`, 지역 ap-tokyo-1, API 키 콘솔 등록 — fingerprint e0:58:…:94:40)
- 네트워크: `skiing-vcn`(10.0.0.0/16) + 인터넷 게이트웨이 + `skiing-subnet`(10.0.0.0/24), 기본 보안 목록(22번만 열림)
- 서버: **`skiing-e5` = VM.Standard.E5.Flex 6 OCPU(vCPU 12)/24GB, Ubuntu 22.04(Python 3.10, 로컬과 같음)**, 공용 IP `161.33.217.181`
  - 접속: `ssh -i ~/.ssh/oci_skiing ubuntu@161.33.217.181` (키는 사용자 노트북에만)
- GitHub 접근: 토큰 대신 **이 레포 전용 deploy key**(쓰기 허용, 제목 `oracle-skiing-e5`)를 서버에서 만들어 등록 → 서버에는 다른 비공개 레포 권한 없음. 서버 레포 원격은 `git@github.com:...`
- `scripts/setup_server.sh` 실행 완료. 속도: DQN(매 step 갱신) 5,000 step 단독 10초(노트북 20초), **동시 6개 3,000 step/s, 동시 12개 3,529 step/s(합)** → `-j 12` 권장

**결정 / 알게 된 것**
- 체험 계정 실제 한도(도쿄, AD-1): E5 13코어, E4 16코어, A1 41코어 (전 항목의 E4·E5 6은 실제보다 낮게 적었던 것)
- 새 API 키는 몇십 초 동안 일부 서비스(iaas)에서 401 → 잠깐 기다리면 해결
- 실험이 끝나면 인스턴스 Terminate (`oci compute instance terminate --instance-id <id>`), 크레딧 기한 약 12/26

**다음 할 일**
- (11-26 저녁 갱신) **Oracle 1차 대기열 `oracle_1.txt` 실행 중** (서버 tmux `rl`, 10:56 UTC 시작, 30분마다 결과 자동 push). 사용자 결정: 실험은 Oracle에서만, 노트북은 다른 작업. 계획 변경은 Claude Code 추천(D1~D8) 그대로 — CHECKLIST 4절
  - 측정: 12개 동시에서 baseline 약 1,260, PPO 약 1,080 step/s(프로세스당) → lr 검증 12번은 약 15~20분
  - lr 검증 끝나면: 후반 20% 평균(seed 100~102)으로 baseline·PPO lr 결정 → `oracle_2.txt`(baseline·PPO 2단계 40번 + 3단계 seed 5) 작성
  - 확인: `ssh -i ~/.ssh/oci_skiing ubuntu@161.33.217.181 'tail -3 ~/skiing-delayed-reward-rl/runs/logs/queue_oracle.log'`
- 노트북의 11-25 미완료 seed 1 폴더 4개는 사용자 요청으로 삭제(Oracle 결과와 이름 충돌 방지)
- (이전) 사용자 확인: 2단계 대기열(lr 선택 기준, DQN 갱신 주기) → 서버용 대기열 파일(`experiments/stage2_oracle.txt`)을 만들어 tmux에서 `remote_runner.py -j 12 --label oracle` 시작 — 완료(파일 이름은 `oracle_1.txt`)
- 필요하면 E4(16코어)·A1 인스턴스 추가

## 2026-11-26 · 클라우드
**결정 / 알게 된 것**
- 클라우드 무료 크레딧 비교 (동시에 돌릴 수 있는 코어 수가 핵심):
  - Azure for Students: $100·12개월, 카드 불필요, **학생 구독은 vCPU 약 4개 제한·GPU 불가** → 로컬보다 나을 게 없음
  - Google Cloud 체험: $300·90일, 카드 필요, **동시에 vCPU 8개까지·GPU 불가** → 로컬의 약 1.5~2배
  - **Oracle Cloud 체험: $300·30일, 카드 필요.** 체험 계정 기본 한도(가용 도메인당): x86 E4 6 OCPU + E5 6 OCPU(1 OCPU = 물리 코어 1개 = vCPU 2개), ARM A1 16 OCPU, GPU는 지원 요청 필요 → **최대 약 28개 동시 실행, 셋 중 가장 좋음**
- 추천: x86(E4·E5)부터 쓰고(설치 걱정 없음), A1은 자리가 있으면 추가. 30일 기한이라 쓰기 직전에 가입. `scripts/setup_server.sh` 사용
- **사용자 Oracle 가입·보안 인증 완료 (11-26)** → 체험 크레딧은 약 12/26까지. 서버 접속은 Oracle Cloud Shell(브라우저 터미널)에서 SSH 키 만들어 하는 방식으로 안내. 첫 서버: VM.Standard.E5.Flex 6 OCPU / 24GB, Ubuntu
- 아이패드 Cloud Shell은 복사·붙여넣기가 안 돼 콘솔 작업이 번거로움 → **서버 만들기·관리는 노트북 Claude Code가 OCI CLI로 하기로** (사용자 요청)
  - 로컬 할 일: `pip install --user oci-cli`(sudo 불필요) → `oci setup config`(지역 ap-tokyo-1, API 키 생성) → 사용자가 콘솔 **프로필 → API keys → Add API key → 공개 키 붙여넣기** 후 나온 설정값(user/tenancy OCID, fingerprint) 확인
  - 그다음 CLI로: VCN(인터넷 게이트웨이·라우트·22번 포트) → 노트북에서 만든 SSH 키로 **VM.Standard.E5.Flex 6 OCPU/24GB Ubuntu** 생성(공용 IP 포함) → SSH 접속 → `scripts/setup_server.sh` → 속도 측정 결과를 사용자에게 → 대기열 실행
  - 아이패드에서 만들다 만 인스턴스가 있으면(Cloud Shell 키로 만든 것) 삭제하고 새로 만들 것. 실험 끝나면 인스턴스 Terminate
  - 주의: API 키는 테넌시 전체 권한 → `~/.oci/`는 절대 커밋 금지, 사용자 컴퓨터에만
- 계산이 늘면 할 수 있는 것(우선순위): 2단계 120번 → PG 계열 굳음(11절 #26) 원인 확인용 엔트로피 보너스 비교 + 튜닝 seed 추가(#25·#28) → 학습까지 코스 섞기(#3, 계산보다 구현 시간이 병목)

## 2026-11-25 (4) · 로컬
**한 일**
- 1단계 튜닝 19개 전부 완료 (남은 14개 104분) → `results/tune/`, 정리는 STUDY 8-7 표
- 결과 영상 녹화 `scripts/record_video.py` (DQN 매 step: 학습 전 시간 초과 → 학습 후 35초 완주 확인)

**결정 / 알게 된 것**
- **정책 경사 계열(REINFORCE, baseline, AC, A2C, PPO) 15개 설정 모두 학습 후반에 직진(−9,013)을 못 넘음** — 대부분 엔트로피 0으로 직진에 굳거나, 거의 균등한 채 못 배움. PPO lr 1e-3만 잠깐 −7,616
- DQN은 lr 1e-4에서 완주(놓침 0). **같은 lr에서 매 step 갱신이 4 step보다 확실히 좋음** (후반 20% −3,967 vs −5,408)
- 해석: 직진 = 결정적 지역 최적, 확률적 정책은 굳으면 탐색이 사라지고 DQN은 ε-greedy로 탐색이 강제됨 → 결론 축이 "MC vs TD" + "탐색 유지"로 넓어짐
- baseline lr 3e-4의 greedy −5,336은 거의 균등한 정책의 argmax 잡음 → lr 선택은 후반 20% 평균으로 (STUDY 11절 #27)

**다음 할 일**
- 사용자 확인: lr 선택 기준(후반 20% vs greedy 최고), DQN 갱신 주기(매 step 권장) → 2단계 대기열(로컬 seed 1~8 / Colab seed 9~10) 작성·시작
- Colab 첫 실행으로 중간 push 확인

## 2026-11-25 (3) · 로컬
**한 일**
- A2C·PPO 구현 (`skiing_rl/agents/ppo.py`, 이점 1-step TD), 학습 루프 환경 N개 지원, 실험 대기열 `scripts/run_queue.py` (끝난 실험 건너뜀, `runs/PAUSE`로 일시정지)
- `/code-review` 8건 중 7건 수정
- Colab 노트북 개편: 대기열 실행 + 30분마다 중간 push(별도 clone 사용). Colab 실제 실행은 아직 미확인
- 1단계 튜닝 19개 중 5개 완료 후 **일시정지** (사용자 요청) → `results/tune/`

**결정 / 알게 된 것**
- Actor-Critic 발전형: A2C·PPO 포함, A3C는 A2C로 대표, DDPG 제외, SAC는 시간 남으면 맨 마지막 (CLAUDE.md)
- **DQN 매 step 갱신 lr 1e-4: −3,530, 놓친 게이트 0** (전부 통과). 4 step 갱신 lr 3e-5는 −10,021. 같은 lr의 4 step 결과가 나오면 2단계 DQN 갱신 주기 결정
- Actor-Critic은 lr 1e-6~1e-5 모두 직진에 굳거나 못 배움
- 실측: AC 100만 step ≈ 98분, DQN 매 step ≈ 72분, DQN 4 step ≈ 31분 (4개 동시)

**다음 할 일**
- 튜닝 재개: `rm runs/PAUSE && .venv/bin/python scripts/run_queue.py experiments/tune.txt -j 4` (남은 14개, 약 1시간 40분)
- 튜닝 결과로 알고리즘별 lr, DQN 갱신 주기 확정 → 2단계 대기열 파일(로컬/Colab 분리) 작성
- 결과 영상 녹화 스크립트 (체크포인트 `runs/<실험 이름>/best.pt` 사용, git 제외라 로컬에만 있음)

## 2026-11-25 (2) · 로컬
**한 일**
- 공통 학습 루프 `scripts/train.py` (episodes.csv·eval.csv·config.json, 평가는 항상 원래 점수 greedy 1판, init/best/last 체크포인트)
- 알고리즘 구현: REINFORCE, REINFORCE+baseline, Actor-Critic, DQN, Double DQN (`skiing_rl/agents/`, 공통 인터페이스)
- 가능성 테스트 2차례(50만 step, seed 0, 8번) → `results/feasibility/`, 정리는 STUDY 8-5
- `scripts/discounted_returns.py`: 정책별 할인 수익 G₀ 표 → `results/discounted_returns.csv`

**결정 / 알게 된 것**
- **할인 수익 함정**: 원래 보상 + γ 0.999면 학습 목표상 "멈춤(시간 초과)"이 무작위보다 좋음 → REINFORCE·DQN 모두 원래 보상에서 멈춤으로 무너짐. redistribute면 사라짐 (발표 핵심 결과 후보)
- DQN(redistribute)만 직진을 넘음(−8,312, 놓침 8). AC는 lr 1e-5에서도 직진에 굳고, REINFORCE 계열은 50만 step에 거의 못 배움
- **Skiing 계속** (가능성 테스트 통과)
- 교재 Actor-Critic의 `target.detach()`는 효과 없음 → 고쳐서 구현
- lr은 알고리즘마다 범위를 따로 (AC는 매 step 갱신이라 같은 lr이어도 실제 변화가 훨씬 큼)
- 실측 속도(4개 동시): REINFORCE 계열 약 620, DQN(4 step 갱신) 약 520, AC 약 226 step/s → AC 200만 step ≈ 2.5시간

**다음 할 일**
- 1단계 튜닝(알고리즘마다 lr 3개, 100만 step, redistribute) + DQN 갱신 주기 비교
- `/code-review`

## 2026-11-25 · 클라우드
**결정 / 알게 된 것**
- "맵 만들기" 검토: 직접 스키 게임을 만드는 건 과제 조건(Gym 5개 분류) 위반이라 본 실험 불가. RAM 물체 x좌표(`RAM[62..69]`)를 바꾸면 게이트 위치가 실제로 바뀌고 통과 판정도 동작함을 확인(직진 −9,013 → −8,182)
- 결정: 학습까지 섞인 코스로 하는 건 실험 수가 2배라 제외. 본 실험 후 시간이 남으면 **평가 전용 코스 섞기**만 추가(선택, 반나절~하루) → STUDY 11절 #3 "코스 암기" 비판에 숫자로 답하는 용도

## 2026-11-24 (6) · 로컬
**한 일**
- 로컬 clone, 강의 PDF `reference/slides/`, 밑시딥4 한국어판(WegraLee) `reference/dlfs4/` 준비
- 로컬 학습 환경 `.venv` (virtualenv — sudo 없어 apt venv 불가). 버전 고정: gymnasium 1.4.0, ale-py 0.12.1 (`requirements.txt`, Colab 노트북)
- 프로젝트 비판적 검토 + 직접 실행 확인: 직진 −9,013 재현(seed 무관), `redistribute` 합 = 원래 + 10,000 확인, 5분 시간 초과는 4,507 step·`terminated=True`, 1 step = 4프레임
- 학습 속도 측정(4개 동시): REINFORCE 약 690, DQN(매 step 갱신) 약 380, Actor-Critic 약 260 step/s
- STUDY 2·3·7·9·11절 갱신(비판 #11~15), CHECKLIST 4절에 확정 실험 계획·일정

**결정 / 알게 된 것**
- 발표 **2026-12-06(일)**
- 실험 설계: **알고리즘(MC↔TD) × 보상 시점(지연/즉시)**. `redistribute`는 지연만 없앤 대조군 → 핵심 질문에 직접 답하는 도구
- A안 확정: 핵심 실험 seed 10개(80번), γ 비교 seed 3개(48번), 튜닝 12번 + 추가 실험. 학습 1번 = 200만 step
- DQN: 4 step마다 갱신(Nature DQN Atari 설정, 강의 코드는 매 step — 강의자료에 갱신 주기 언급 없음 확인), 타깃망 동기화는 1만 step마다
- STUDY 3절 오류 수정: "MC는 벌점을 그대로 반영"은 γ≈1일 때만 맞음 → MC vs TD 차이는 γ와 얽혀 있음
- Colab: RAM 실험은 로컬(4코어)이 무료 Colab(2코어)보다 빠름 → Colab은 추가 병렬·CNN용. 노트북에 중간 push 추가, 결과 파일명을 실험마다 다르게

**다음 할 일**
- 공통 학습 루프(CSV 로그, 체크포인트, 평가, 실행 대기열) + REINFORCE 구현 → 나머지 알고리즘 → `/code-review` → 가능성 테스트
- 오래 걸리는 실행은 시작 전에 예상 시간을 사용자에게 알릴 것

## 2026-11-24 (6) · 클라우드
**결정 / 알게 된 것**
- ALE Skiing은 모드 0(코스 하나)만 제공 → "새 맵 일반화"는 테스트할 수 없음. 강건성 테스트(sticky action, 무작위 시작)로 대신하고 한계로 명시
- PPO는 최고 성능 후보로 추가. 단 공정 비교(같은 step·튜닝 예산) 결과로만 "가장 좋다"고 주장, GAE 대신 수업 범위의 이점 계산

## 2026-11-24 (5) · 클라우드
**한 일**
- `docs/course_notes.md`: 08~11강과 프로젝트 근거가 되는 01·03·07강 부분을 요약 (수식, 슬라이드 쪽수, 실습 하이퍼파라미터 예)
- 실습 코드가 전부 밑시딥4 공개 코드임을 확인(사용자), 강의 실습 ↔ 밑시딥4 파일 대응표 정리
- 강의 PDF·코드는 커밋하지 않고 로컬 `reference/`(git 제외)에 두기로 함

**결정 / 알게 된 것**
- 밑시딥4 코드는 옛 gym API(step이 4개 반환) → Gymnasium(terminated/truncated)에 맞게 고쳐야 함. 시간 초과(truncated)는 진짜 종료가 아니라는 점을 TD 목표에서 구분할 것
- 09강 실습 DQN 하이퍼파라미터 예: γ 0.98, lr 0.0005, ε 0.05, 버퍼 100,000, 배치 32, 동기화 20 → 출발점으로 사용 가능

**다음 할 일**
- 공통 학습 루프 + REINFORCE 구현 (밑시딥4 `ch09/reinforce.py` 기반), 실험 전에 가설 적기

## 2026-11-24 (4) · 클라우드
**한 일**
- 비판적 검토 시작: STUDY.md 11절 "비판과 반박 노트" 추가 (10개 항목, 상태 표시)
- 보상 재정의 수정: 처음 버전(`add`)은 마지막 벌점을 그대로 두고 보너스만 더해 게이트 가치가 2배가 되는 문제 → `redistribute`(통과 시 +500, 마지막 벌점 되돌림) 기본으로 변경
- 검증: `redistribute`는 직진·무작위 모두 학습 보상 합 = 원래 점수 + 10,000, `add`는 통과 수에 따라 차이가 달라짐(4,500 / 3,000), 시간 초과 시 둘 다 원래와 같음

**결정 / 알게 된 것**
- 원래 점수 = −(경과 시간) − 500 × 놓친 게이트 = −시간 + 500 × 통과 − 10,000 (게임 시계에 벌점 5초씩이 더해진 값과 같음)
- 앞으로 결정·결과마다 예상 비판과 대응을 11절에 추가 (CLAUDE.md 규칙)
- 남은 큰 비판: 결정적 환경이라 "코스 암기" 비판 → sticky action 켠 환경에서 강건성 평가 예정

**다음 할 일**
- 공통 학습 루프 + REINFORCE 구현, 실험 전에 가설 적기

## 2026-11-24 (3) · 클라우드
**한 일**
- `docs/STUDY.md` 공부 노트 추가: 30초 소개, MDP 정의, 지연 보상과 γ 표, RAM 분석, 코드 구조, 기준선, 보상 재정의, 알고리즘 비교 틀, 하이퍼파라미터 사전, 예상 질문
- CLAUDE.md에 "세션 끝날 때 STUDY.md도 갱신" 규칙 추가

**다음 할 일**
- 알고리즘을 구현할 때마다 STUDY.md 8·9절 채우기

## 2026-11-24 (2) · 클라우드
**한 일**
- RAM 분석: 스키어 x좌표 `RAM[25]`, 남은 게이트 수 `RAM[107]`(BCD), 경과 시간 `RAM[104..106]` 확인 → `docs/ram_map.md`
- `skiing_rl/wrappers.py`: `SkiingInfo`(info에 위치·남은 게이트·통과 여부·놓친 게이트 수), `GateBonusReward`(게이트 통과 시 +보너스) — `make_env(gate_bonus=...)`로 사용
- 기준선 갱신: 무작위 −15,873 (놓친 게이트 16.1), **직진(NOOP) −9,013 (놓친 게이트 11)**

**결정 / 알게 된 것**
- 놓친 게이트 수 × 500 = 마지막 step 벌점이 정확히 일치 → RAM[107]로 게이트 정보를 믿고 쓸 수 있음
- 아무것도 안 하는 직진이 무작위보다 훨씬 좋음 → 학습 결과는 최소 −9,013을 넘어야 의미 있음
- 옆으로만 꺾으면 스키어가 멈춰 5분 시간 초과(−30,000). 학습 곡선에서 −30,000이 보이면 "멈춤" 정책
- 보너스 500 적용 시 직진 정책의 학습용 보상 합은 −4,513, 원래 점수는 그대로 −9,013 (평가와 학습 보상이 분리됨을 확인)

**다음 할 일**
- 공통 학습 루프(로그, 체크포인트, 평가) + REINFORCE부터 구현, RAM 입력 정규화(/255)와 보상 스케일 조정
- 가능성 테스트: 원래 보상 vs 게이트 보너스로 짧게 학습해 놓친 게이트 수가 줄어드는지 확인

## 2026-11-24 · 클라우드
**한 일**
- 프로젝트 환경을 Atari Skiing으로 결정, 레포 생성 및 기본 구성 (LICENSE, README, `.gitignore`, `skiing_rl/envs.py`, `scripts/random_baseline.py`)
- 무작위 기준선 측정: 10판 평균 −15,873 ± 1,778 → `results/random_baseline.csv`
- Colab 노트북 작성, 사용자 Colab에서 clone·실행·push 권한까지 확인 (드라이브 연결은 선택으로 변경)
- CLAUDE.md, 작업일지, 체크리스트 추가

**결정 / 알게 된 것**
- 환경 후보 비교 끝에 Skiing 선택: 흔하지 않고, 행동이 이산이라 수업에서 코드로 배운 알고리즘(DQN, REINFORCE, baseline, Actor-Critic)을 모두 쓸 수 있고, 지연 보상이라는 분석 주제가 뚜렷함. 강의 CarRacing 예제(CNN + 이산 행동)와 구조가 비슷함.
- 위험: 원래 보상으로는 좋은 성능까지 가기 어려움 → 가능성 테스트 후 안 되면 MuJoCo Swimmer로 전환.
- 보상 구조 확인: 매 step −6~−7, 마지막 step에 놓친 게이트 벌점이 한꺼번에(게이트당 약 −500, 무작위 기준 −6,500 ~ −9,500). 점수의 절반 가까이가 지연 벌점.
- 수업에 없는 기법(reward shaping, GAE, n-step)은 확인 없이 쓰지 않기로 함.
- 알고리즘은 RL 라이브러리 없이 직접 구현 (수업 실습 코드 기반).
- 보상 재정의 사용 결정: reward shaping이라는 기법 이름은 강의에 없지만 07강 p.20 응용 표에 중간 보상 예시가 있고 과제가 "reward 정의"를 요구하므로 근거로 삼음. 원래 보상 결과도 함께 보고하고 평가는 원래 점수로.
- 커밋 작성자는 forwardprop(noreply 주소), AI 사용은 숨기지 않기로 해서 Claude 커밋에는 Co-Authored-By 줄을 넣음.
- 레포 About(설명·토픽)은 연결 권한으로 바꿀 수 없어 사용자가 직접 입력해야 함.

**다음 할 일**
- RAM에서 스키어 x좌표와 게이트 정보 주소 찾기 → 놓친 게이트 수 기록 래퍼
- 사용자: 로컬 컴퓨터에 레포 clone 후 Claude Code 실행, 발표 날짜 확인
