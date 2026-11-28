#!/bin/bash
# 화면+CNN DQN을 Kaggle GPU 커널로 올린다 (로컬에서 실행, Claude Code가 사용).
#   kaggle/push.sh <대기열 파일>      예) kaggle/push.sh experiments/kaggle_1.txt
# 1) 코드(skiing_rl/, scripts/)를 비공개 데이터셋 <사용자>/skiing-rl-code로 올림 (새 버전)
# 2) kaggle/run_screen.py의 RUNS를 대기열 내용으로 바꿔 비공개 GPU 커널 <사용자>/skiing-screen-dqn으로 실행
# 진행 확인: kaggle kernels status <사용자>/skiing-screen-dqn
# 결과 받기: kaggle kernels output <사용자>/skiing-screen-dqn -p kaggle_out/
set -euo pipefail
cd "$(dirname "$0")/.."
QUEUE=$1
KAGGLE=~/.local/bin/kaggle   # Kaggle CLI 2.x (uv tool install --python 3.12 --with six kaggle), 토큰 ~/.kaggle/access_token
USER=$($KAGGLE config view | awk '/username/ {print $3}')
TMP=$(mktemp -d)

# 1) 코드 데이터셋
mkdir -p "$TMP/data"
cp -r skiing_rl scripts requirements.txt "$TMP/data/"
find "$TMP/data" -name __pycache__ -prune -exec rm -rf {} +
cat > "$TMP/data/dataset-metadata.json" <<JSON
{"title": "skiing-rl-code", "id": "$USER/skiing-rl-code", "licenses": [{"name": "MIT"}]}
JSON
if $KAGGLE datasets status "$USER/skiing-rl-code" >/dev/null 2>&1; then
  $KAGGLE datasets version -p "$TMP/data" -m "code $(git rev-parse --short HEAD)" -r zip -q
else
  $KAGGLE datasets create -p "$TMP/data" -r zip -q   # 기본 비공개
fi
until $KAGGLE datasets status "$USER/skiing-rl-code" 2>/dev/null | grep -q ready; do sleep 10; done

# 2) 커널
mkdir -p "$TMP/kernel"
python3 - "$QUEUE" "$TMP/kernel/run_screen.py" <<'PY'
import re, sys
runs = "\n".join(l.strip() for l in open(sys.argv[1]) if l.strip() and not l.startswith("#"))
src = open("kaggle/run_screen.py").read()
src = re.sub(r'RUNS = """.*?"""', 'RUNS = """\n' + runs + '\n"""', src, flags=re.S)
open(sys.argv[2], "w").write(src)
PY
cat > "$TMP/kernel/kernel-metadata.json" <<JSON
{"id": "$USER/skiing-screen-dqn", "title": "skiing-screen-dqn", "code_file": "run_screen.py",
 "language": "python", "kernel_type": "script", "is_private": true,
 "enable_gpu": true, "enable_internet": true,
 "dataset_sources": ["$USER/skiing-rl-code"], "competition_sources": [], "kernel_sources": []}
JSON
$KAGGLE kernels push -p "$TMP/kernel" --accelerator NvidiaTeslaT4   # T4 ×2
rm -rf "$TMP"
