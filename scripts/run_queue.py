"""실험 대기열: 파일에 적힌 학습 명령을 동시에 N개씩 실행한다 (끝나면 다음 것을 바로 시작).

    .venv/bin/python scripts/run_queue.py experiments/tune.txt -j 4

- 파일 한 줄 = scripts/train.py에 넘길 인자 (# 뒤는 주석, 빈 줄 무시)
- 이미 results/<이름>/summary.json이 있는 실험은 건너뜀 → 중간에 꺼져도 다시 실행하면 이어서 함
  (도중에 끊긴 실험은 처음부터 다시 함). 단 저장된 config.json의 설정이 다르면 멈춤
  (이름에는 algo·보상·γ·seed·tag만 들어가서, lr 등이 다른 실험이 같은 이름을 가질 수 있음 → tag로 구분할 것)
- 대기열 안에 같은 이름이 두 번 나오면 멈춤 (동시에 실행되면 파일이 섞임)
- 오래 걸리는 것을 파일 앞쪽에 두면 4개가 비슷하게 끝나서 전체 시간이 짧아짐
- 각 실험의 출력은 runs/logs/<이름>.log
- **일시정지**: `touch runs/PAUSE` → 새 실험은 시작하지 않고, 진행 중인 실험만 끝낸 뒤 대기열이 끝남.
  다시 하려면 `rm runs/PAUSE` 후 같은 명령을 다시 실행 (끝난 실험은 건너뜀)
"""
import argparse
import json
import os
import shlex
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from train import PAUSE_FILE, parse_args, run_name  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    p.add_argument("queue_file")
    p.add_argument("-j", "--jobs", type=int, default=4)
    p.add_argument("--ckpt-dir", default=None,
                   help="모든 실험의 체크포인트 위치를 바꿈 (Colab에서 구글 드라이브에 저장할 때)")
    q = p.parse_args()

    jobs, seen = [], set()
    for line in open(q.queue_file):
        argv = shlex.split(line, comments=True)
        if not argv:
            continue
        if q.ckpt_dir:
            argv += ["--ckpt-dir", q.ckpt_dir]
        a = parse_args(argv)
        name = run_name(a)
        if name in seen:
            raise SystemExit(f"대기열에 같은 이름이 두 번: {name} (--tag로 구분할 것)")
        seen.add(name)
        out = os.path.join(ROOT, a.out_dir, name)
        if os.path.exists(os.path.join(out, "summary.json")):
            with open(os.path.join(out, "config.json")) as f:
                saved = json.load(f)
            # 학습이 시작될 때 채워지는 기본값(num_envs, rollout)은 None과 실제 값이 다를 수 있어 비교에서 제외,
            # 체크포인트 위치(ckpt_dir)는 결과와 무관하므로 제외.
            # 옛 config에 없는 항목(나중에 추가한 옵션, 예: ent_coef)은 그 옵션이 생기기 전 = 기본값으로 돌았으므로
            # saved.get(k, v)로 '같음' 처리 → 새 옵션의 기본값은 항상 옛 동작과 같게 둘 것
            diff = {k: (saved.get(k), v) for k, v in vars(a).items()
                    if k not in ("num_envs", "rollout", "ckpt_dir") and saved.get(k, v) != v}
            if diff:
                raise SystemExit(f"{name}: 이미 끝난 같은 이름의 실험과 설정이 다름 {diff} (--tag로 구분할 것)")
            print(f"skip (done): {name}", flush=True)
            continue
        jobs.append((name, argv))
    print(f"{len(jobs)} runs to do, {q.jobs} at a time", flush=True)

    os.makedirs(os.path.join(ROOT, "runs", "logs"), exist_ok=True)
    running, t0 = [], time.time()
    while jobs or running:
        if jobs and os.path.exists(PAUSE_FILE):
            print(f"[{(time.time() - t0) / 60:6.1f} min] paused: {len(jobs)} runs left "
                  f"(rm runs/PAUSE, then rerun this command)", flush=True)
            jobs = []
        while jobs and len(running) < q.jobs:
            name, argv = jobs.pop(0)
            log = open(os.path.join(ROOT, "runs", "logs", f"{name}.log"), "w")
            proc = subprocess.Popen([sys.executable, os.path.join(ROOT, "scripts", "train.py")] + argv,
                                    cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
            running.append((name, proc, log))
            print(f"[{(time.time() - t0) / 60:6.1f} min] start {name}", flush=True)
        time.sleep(10)
        for item in running[:]:
            name, proc, log = item
            if proc.poll() is not None:
                log.close()
                running.remove(item)
                status = "done" if proc.returncode == 0 else f"FAILED (code {proc.returncode})"
                print(f"[{(time.time() - t0) / 60:6.1f} min] {status} {name}", flush=True)
    print(f"queue finished in {(time.time() - t0) / 60:.0f} min", flush=True)


if __name__ == "__main__":
    main()
