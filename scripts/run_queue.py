"""실험 대기열: 파일에 적힌 학습 명령을 동시에 N개씩 실행한다 (끝나면 다음 것을 바로 시작).

    .venv/bin/python scripts/run_queue.py experiments/tune.txt -j 4

- 파일 한 줄 = scripts/train.py에 넘길 인자 (# 뒤는 주석, 빈 줄 무시)
- 이미 results/<이름>/summary.json이 있는 실험은 건너뜀 → 중간에 꺼져도 다시 실행하면 이어서 함
  (도중에 끊긴 실험은 처음부터 다시 함)
- 오래 걸리는 것을 파일 앞쪽에 두면 4개가 비슷하게 끝나서 전체 시간이 짧아짐
- 각 실험의 출력은 runs/logs/<이름>.log
"""
import argparse
import os
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from train import parse_args, run_name  # noqa: E402


def main():
    p = argparse.ArgumentParser()
    p.add_argument("queue_file")
    p.add_argument("-j", "--jobs", type=int, default=4)
    q = p.parse_args()

    jobs = []
    for line in open(q.queue_file):
        line = line.split("#")[0].strip()
        if not line:
            continue
        argv = line.split()
        a = parse_args(argv)
        name = run_name(a)
        if os.path.exists(os.path.join(ROOT, a.out_dir, name, "summary.json")):
            print(f"skip (done): {name}", flush=True)
            continue
        jobs.append((name, argv))
    print(f"{len(jobs)} runs to do, {q.jobs} at a time", flush=True)

    os.makedirs(os.path.join(ROOT, "runs", "logs"), exist_ok=True)
    running, t0 = [], time.time()
    while jobs or running:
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
