#!/usr/bin/env bash
# 클라우드 리눅스 서버(Oracle 등, Ubuntu, x86 또는 ARM)에서 처음 한 번 실행:
#   패키지 설치 → 레포 받기 → 가상환경 → 짧은 동작 확인(속도 측정)
#
#   (레포가 비공개라 먼저 토큰으로 clone — git이 없으면: sudo apt-get install -y git)
#   git clone https://<토큰>@github.com/forwardprop/skiing-delayed-reward-rl.git ~/skiing-delayed-reward-rl
#   bash ~/skiing-delayed-reward-rl/scripts/setup_server.sh
#
# GitHub 토큰은 Colab에 넣은 것과 같은 것(이 레포만, Contents 읽기·쓰기)을 쓰면 됨.
# 토큰은 서버의 git 원격 주소에만 저장됨 (서버를 남과 같이 쓰지 말 것).
set -euo pipefail

REPO=forwardprop/skiing-delayed-reward-rl
DIR="$HOME/skiing-delayed-reward-rl"

echo "== 1. 시스템 패키지 (git, tmux, python venv)"
sudo apt-get update -qq
sudo apt-get install -y -qq git tmux python3-venv python3-pip > /dev/null

echo "== 2. 레포 받기"
if [ ! -d "$DIR" ]; then
    read -rsp "GitHub 토큰 붙여 넣기 (화면에 안 보임): " TOKEN; echo
    git clone -q "https://${TOKEN}@github.com/${REPO}.git" "$DIR"
fi
cd "$DIR"
git pull -q --rebase
git config user.name forwardprop                                    # 커밋 작성자 (실제 이메일 비공개)
git config user.email 313776354+forwardprop@users.noreply.github.com

echo "== 3. 가상환경 + 파이썬 패키지 (몇 분)"
python3 -m venv .venv
.venv/bin/pip install -q --upgrade pip
if [ "$(uname -m)" = "x86_64" ]; then
    # x86은 기본 torch가 GPU판(수 GB)이라 CPU판을 따로 받음. ARM은 기본 torch가 CPU판
    .venv/bin/pip install -q torch --index-url https://download.pytorch.org/whl/cpu
fi
.venv/bin/pip install -q -r requirements.txt

echo "== 4. 동작 확인: DQN 5,000 step (약 30초)"
echo "CPU 코어: $(nproc)개, 메모리: $(free -g | awk '/Mem/{print $2}')GB, 구조: $(uname -m)"
SMOKE=$(mktemp -d)
start=$(date +%s)
.venv/bin/python scripts/train.py --algo dqn --train-freq 1 --total-steps 5000 --learning-starts 1000 \
    --eval-interval 1000000 --out-dir "$SMOKE" --ckpt-dir "$SMOKE" > "$SMOKE/log.txt" 2>&1 \
    || { cat "$SMOKE/log.txt"; echo "실패"; exit 1; }
end=$(date +%s)
echo "DQN 5,000 step: $((end - start))초 (사용자 노트북 Ryzen 3 2300U는 약 20초)"
rm -rf "$SMOKE"

echo
echo "준비 끝. 실험 시작 (SSH를 끊어도 계속 돌도록 tmux 안에서):"
echo "  cd $DIR && tmux new -s rl '.venv/bin/python scripts/remote_runner.py experiments/<대기열>.txt -j $(nproc) --label oracle'"
echo "  (tmux에서 빠져나오기: Ctrl+b 누른 뒤 d / 다시 보기: tmux attach -t rl)"
