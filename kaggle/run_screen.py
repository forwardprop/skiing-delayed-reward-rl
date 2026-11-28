"""Kaggle GPU에서 화면+CNN DQN을 돌리는 커널 스크립트 (2026-11-28, STUDY 8-12).

로컬에서 Claude Code가 kaggle CLI로 올리고(`kaggle/push.sh`), 끝나면 결과를 내려받는다.
사용자가 Kaggle 화면을 열 필요 없음 — 커널은 Kaggle 서버에서 혼자 끝까지 돈다.

- 코드는 비공개 Kaggle 데이터셋(<사용자>/skiing-rl-code)으로 올린 이 레포의 skiing_rl/, scripts/
  (레포가 비공개라 GitHub 토큰을 Kaggle에 두지 않으려고 이렇게 함)
- 실험 설정은 아래 RUNS (train.py 인자 그대로). 여러 개를 동시에 돌림 (GPU 하나를 나눠 씀)
- 출력: /kaggle/working/results/<이름>/ (CSV), /kaggle/working/runs/<이름>/*.pt → 커널 출력으로 내려받음
"""
import glob
import os
import shutil
import subprocess
import sys
import time

# ---- 이번 실행에서 돌릴 것 (push.sh가 RUNS_FILE 내용으로 바꿔 넣음) ----
RUNS = """
--algo dqn --obs screen --lr 1e-4 --train-freq 1 --reward redistribute --gamma 0.999 --tag screen --seed 1 --total-steps 20000 --eval-interval 10000
""".strip().splitlines()
TIME_LIMIT_H = 11.0  # Kaggle 세션 한도(12시간) 전에 멈춰서 결과를 남김

WORK = "/kaggle/working"
CODE = os.path.join(WORK, "code")


def sh(cmd):
    print("$", cmd, flush=True)
    subprocess.run(cmd, shell=True, check=True)


def main():
    # 1) 환경 설치 (Kaggle 이미지에는 torch·numpy가 이미 있음. 버전은 requirements.txt와 같게)
    sh(f"{sys.executable} -m pip install -q gymnasium==1.4.0 ale-py==0.12.1")
    # 2) 코드 복사 (데이터셋은 읽기 전용이라 working으로)
    src = glob.glob("/kaggle/input/**/skiing_rl", recursive=True)
    assert src, "코드 데이터셋(skiing_rl)을 찾지 못함"
    root = os.path.dirname(src[0])
    shutil.copytree(root, CODE, dirs_exist_ok=True)
    sh("nvidia-smi --query-gpu=name,memory.total --format=csv; nproc; free -g | head -2")

    # 3) 실험을 동시에 시작. 로그는 파일로, 진행 상황은 10분마다 마지막 줄만 출력
    import torch
    n_gpu = max(1, torch.cuda.device_count())  # T4 ×2면 2 → 실험을 GPU에 번갈아 배정
    procs = []
    for i, line in enumerate(RUNS):
        env = dict(os.environ, CUDA_VISIBLE_DEVICES=str(i % n_gpu))
        log = open(os.path.join(WORK, f"train_{i}.log"), "w")
        cmd = [sys.executable, "scripts/train.py", *line.split(), "--threads", "1",
               "--out-dir", os.path.join(WORK, "results"), "--ckpt-dir", os.path.join(WORK, "runs")]
        procs.append((subprocess.Popen(cmd, cwd=CODE, env=env, stdout=log, stderr=subprocess.STDOUT), log.name))
    t0 = time.time()
    while any(p.poll() is None for p, _ in procs):
        time.sleep(60)
        el = (time.time() - t0) / 3600
        if int(el * 60) % 10 == 0:
            for p, name in procs:
                last = open(name).read().strip().splitlines()[-1:] or [""]
                print(f"[{el:5.2f} h] {os.path.basename(name)}: {last[0]}", flush=True)
        if el > TIME_LIMIT_H:
            print("시간 한도 → 중지 (last.pt·CSV는 평가 때마다 저장돼 있음)", flush=True)
            for p, _ in procs:
                p.terminate()
            break
    for p, name in procs:
        print(name, "exit", p.wait(), flush=True)
        print("".join(open(name).readlines()[-5:]), flush=True)
    shutil.rmtree(CODE)  # 출력에는 결과만 남김


if __name__ == "__main__":
    main()
