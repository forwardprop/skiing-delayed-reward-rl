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
