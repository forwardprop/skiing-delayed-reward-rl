"""원격 컴퓨터(Oracle 서버 등)용: 실험 대기열을 돌리면서 30분마다 결과를 GitHub에 중간 push.

    .venv/bin/python scripts/remote_runner.py experiments/<대기열>.txt -j 4 --label oracle

- Colab 노트북 4번 셀(notebooks/colab_run.ipynb)과 같은 방식을 파이썬 스크립트로 옮긴 것
- 대기열 실행은 scripts/run_queue.py 그대로 (끝난 실험 건너뜀, runs/PAUSE로 일시정지)
- push는 레포 옆의 **push 전용 clone**에서 함: 학습 중인 폴더는 CSV가 계속 써지고 있어서
  거기서 git pull을 하면 "변경 사항이 있어 rebase 불가" 오류가 날 수 있음
- 로컬·Colab과 **다른 대기열 파일**을 쓸 것 (같은 실험이면 결과 폴더가 겹침)
- SSH가 끊겨도 돌게 하려면 tmux 안에서 실행 (scripts/setup_server.sh 마지막 안내)
"""
import argparse
import os
import shutil
import subprocess
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PUSHDIR = os.path.join(os.path.dirname(ROOT), "push-clone")


def git(cwd, *args):
    return subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True)


def push_results(msg):
    """results/를 push 전용 clone에 복사해서 커밋·push한다."""
    if not os.path.exists(PUSHDIR):
        remote = git(ROOT, "remote", "get-url", "origin").stdout.strip()  # 토큰이 들어 있는 주소
        subprocess.run(["git", "clone", "-q", remote, PUSHDIR], check=True)
        git(PUSHDIR, "config", "user.name", "forwardprop")
        git(PUSHDIR, "config", "user.email", "313776354+forwardprop@users.noreply.github.com")
    git(PUSHDIR, "pull", "-q", "--rebase")
    shutil.copytree(os.path.join(ROOT, "results"), os.path.join(PUSHDIR, "results"), dirs_exist_ok=True)
    git(PUSHDIR, "add", "results/")
    if git(PUSHDIR, "diff", "--cached", "--quiet").returncode == 0:
        print("  (새 결과 없음)", flush=True)
        return
    git(PUSHDIR, "commit", "-q", "-m", msg)
    for _ in range(3):  # 다른 곳이 먼저 push했으면 rebase 후 재시도 (결과 폴더가 달라 충돌 없음)
        if git(PUSHDIR, "push", "-q").returncode == 0:
            print("  push 완료:", msg, flush=True)
            return
        git(PUSHDIR, "pull", "-q", "--rebase")
    print("  push 실패 — 다음 차례에 다시 시도", flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("queue_file")
    p.add_argument("-j", "--jobs", type=int, default=os.cpu_count())
    p.add_argument("--push-every", type=float, default=30, help="중간 push 간격(분)")
    p.add_argument("--label", default="remote", help="커밋 메시지에 붙일 이름 (예: oracle)")
    a = p.parse_args()

    os.makedirs(os.path.join(ROOT, "runs", "logs"), exist_ok=True)
    log_path = os.path.join(ROOT, "runs", "logs", f"queue_{a.label}.log")
    proc = subprocess.Popen([sys.executable, os.path.join(ROOT, "scripts", "run_queue.py"),
                             a.queue_file, "-j", str(a.jobs)],
                            cwd=ROOT, stdout=open(log_path, "w"), stderr=subprocess.STDOUT)
    last_push = time.time()
    while proc.poll() is None:
        time.sleep(60)
        with open(log_path) as f:
            lines = f.read().strip().splitlines()
        print(time.strftime("%H:%M"), lines[-1] if lines else "", flush=True)
        if time.time() - last_push > a.push_every * 60:
            push_results(f"{a.label}: partial results ({a.queue_file})")
            last_push = time.time()
    with open(log_path) as f:
        print(f.read(), flush=True)
    push_results(f"{a.label}: results ({a.queue_file})")


if __name__ == "__main__":
    main()
