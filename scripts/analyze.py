"""실험 결과 정리: seed를 묶어 결과 표(CSV)와 학습 곡선(PNG)을 만든다.

    .venv/bin/python scripts/analyze.py                      # results/ 바로 아래(2·3단계)만, 끝난 실험만
    .venv/bin/python scripts/analyze.py --dirs results/tune  # 튜닝 결과
    .venv/bin/python scripts/analyze.py --include-running    # 진행 중인 실험도 (중간 점검용, 발표용 아님)

출력 (--out, 기본 results/analysis/)
- table.csv: 설정(알고리즘·보상·γ·tag)마다 한 줄. seed 평균 ± 표준편차
- curve_g<γ>.png: γ마다 그림 1장, 보상(original / redistribute)마다 칸 1개, 알고리즘마다 선 1개

지표 (STUDY 8-7과 같은 정의)
- 후반 20% 점수: 학습 중 에피소드의 **마지막 20%** 평균 (원래 게임 점수, 학습 중 정책 그대로 → 탐색 포함)
- greedy 마지막: 마지막 평가(가장 확률 높은 행동만, 원래 점수) 1판
- 직진 넘음: 후반 20% 점수가 직진 정책(−9,013)보다 높은 seed 수
"""
import argparse
import csv
import glob
import json
import os
import re

import numpy as np
import matplotlib
matplotlib.use("Agg")  # 화면 없이 PNG만 저장
import matplotlib.pyplot as plt

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STRAIGHT = -9013    # 처음부터 끝까지 NOOP(직진)의 점수 — 정책 경사 계열이 자주 굳는 지역 최적
RANDOM = -15873     # 무작위 정책 10판 평균 (results/random_baseline.csv)
NAME_RE = re.compile(r"^(?P<algo>.+?)_(?P<reward>original|redistribute|add)_g(?P<gamma>[0-9.]+)_s(?P<seed>\d+)(?:_(?P<tag>.+))?$")
# 그림에서 알고리즘 순서·색 고정 (MC 계열 → TD 계열)
ALGO_ORDER = ["reinforce", "reinforce_baseline", "actor_critic", "a2c", "ppo", "dqn", "double_dqn"]


def read_csv(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def load_run(run_dir):
    """실험 폴더 하나 → 지표 dict. episodes.csv가 없거나 비었으면 None."""
    m = NAME_RE.match(os.path.basename(run_dir))
    ep_path = os.path.join(run_dir, "episodes.csv")
    if not m or not os.path.exists(ep_path):
        return None
    eps = read_csv(ep_path)
    if not eps:
        return None
    ev = read_csv(os.path.join(run_dir, "eval.csv")) if os.path.exists(os.path.join(run_dir, "eval.csv")) else []

    late = eps[int(len(eps) * 0.8):]  # 마지막 20% 에피소드
    col = lambda rows, k: np.array([float(r[k]) for r in rows if r.get(k) not in ("", None)])
    ent = col(late, "entropy")
    return {
        **m.groupdict(),
        "tag": m["tag"] or "",
        "done": os.path.exists(os.path.join(run_dir, "summary.json")),
        "steps": int(eps[-1]["step"]),
        "late20": col(late, "return").mean(),
        "late20_missed": col(late, "missed_gates").mean(),
        "late20_entropy": ent.mean() if len(ent) else np.nan,   # DQN은 엔트로피 없음
        "greedy_last": float(ev[-1]["return"]) if ev else np.nan,
        "greedy_best": max(float(r["return"]) for r in ev) if ev else np.nan,
        # 학습 곡선용: (에피소드가 끝난 step, 원래 점수)
        "curve": (col(eps, "step"), col(eps, "return")),
    }


def binned_curve(steps, returns, edges):
    """에피소드 점수를 step 구간별 평균으로 (seed마다 에피소드 끝나는 시점이 달라서 구간으로 맞춤)."""
    idx = np.digitize(steps, edges) - 1
    return np.array([returns[idx == i].mean() if np.any(idx == i) else np.nan for i in range(len(edges) - 1)])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--dirs", nargs="+", default=["results"], help="실험 폴더들이 들어 있는 폴더")
    p.add_argument("--include-running", action="store_true", help="summary.json 없는(진행 중) 실험도 포함")
    p.add_argument("--bin", type=int, default=50_000, help="학습 곡선 구간 크기(step)")
    p.add_argument("--out", default="results/analysis")
    a = p.parse_args()

    runs = []
    for d in a.dirs:
        for run_dir in sorted(glob.glob(os.path.join(ROOT, d, "*/"))):
            r = load_run(run_dir.rstrip("/"))
            if r and (r["done"] or a.include_running):
                runs.append(r)
    if not runs:
        raise SystemExit("정리할 실험이 없음 (진행 중인 것도 보려면 --include-running)")

    # 설정별로 seed 묶기
    groups = {}
    for r in runs:
        groups.setdefault((r["algo"], r["reward"], r["gamma"], r["tag"]), []).append(r)
    order = lambda k: (k[2], k[1], ALGO_ORDER.index(k[0]) if k[0] in ALGO_ORDER else 99, k[3])

    out_dir = os.path.join(ROOT, a.out)
    os.makedirs(out_dir, exist_ok=True)
    rows = []
    for key in sorted(groups, key=order):
        g = groups[key]
        late = np.array([r["late20"] for r in g])
        rows.append({
            "algo": key[0], "reward": key[1], "gamma": key[2], "tag": key[3],
            "seeds": " ".join(sorted((r["seed"] for r in g), key=int)),
            "n": len(g), "n_running": sum(not r["done"] for r in g),
            "late20_mean": round(late.mean()), "late20_std": round(late.std(ddof=1)) if len(g) > 1 else "",
            "late20_missed": round(np.mean([r["late20_missed"] for r in g]), 1),
            "late20_entropy": round(np.nanmean([r["late20_entropy"] for r in g]), 3)
                              if not all(np.isnan(r["late20_entropy"]) for r in g) else "",
            "greedy_last_mean": round(np.nanmean([r["greedy_last"] for r in g])),
            "greedy_best_mean": round(np.nanmean([r["greedy_best"] for r in g])),
            # 1점 여유: 직진에 굳은 실험도 평균이 소수점 오차로 −9,012.9가 될 수 있음
            "beat_straight": f"{int(np.sum(late > STRAIGHT + 1))}/{len(g)}",
        })
    with open(os.path.join(out_dir, "table.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)

    # 터미널에도 짧게
    print(f"{'설정':48s} {'n':>3s} {'후반20%':>16s} {'놓침':>5s} {'엔트로피':>7s} {'greedy':>8s} 직진넘음")
    for r in rows:
        name = "_".join(x for x in (r["algo"], r["reward"], "g" + r["gamma"], r["tag"]) if x)
        run = f"({r['n_running']} 진행중)" if r["n_running"] else ""
        print(f"{name:48s} {r['n']:3d} {r['late20_mean']:>8} ± {str(r['late20_std']):>5s} {r['late20_missed']:5} "
              f"{str(r['late20_entropy']):>7s} {r['greedy_last_mean']:>8} {r['beat_straight']:>5s} {run}")

    # 학습 곡선: γ마다 그림 1장, 보상마다 칸 1개 (tag 붙은 실험은 별첨이라 곡선에서 제외)
    for gamma in sorted({k[2] for k in groups}):
        keys = [k for k in groups if k[2] == gamma and not k[3]]
        rewards = [rw for rw in ("original", "redistribute", "add") if any(k[1] == rw for k in keys)]
        if not rewards:
            continue
        fig, axes = plt.subplots(1, len(rewards), figsize=(6.5 * len(rewards), 4.5), sharey=True, squeeze=False)
        for ax, rw in zip(axes[0], rewards):
            for key in sorted((k for k in keys if k[1] == rw), key=order):
                g = groups[key]
                max_step = max(r["steps"] for r in g)
                edges = np.arange(0, max_step + a.bin, a.bin)
                curves = np.array([binned_curve(*r["curve"], edges) for r in g])
                mean = np.nanmean(curves, axis=0)
                x = (edges[:-1] + a.bin / 2) / 1e6
                line, = ax.plot(x, mean, label=f"{key[0]} (n={len(g)})")
                if len(g) > 1:  # seed 간 표준편차 띠
                    std = np.nanstd(curves, axis=0)
                    ax.fill_between(x, mean - std, mean + std, color=line.get_color(), alpha=0.15)
            ax.axhline(STRAIGHT, color="gray", ls="--", lw=1, label="straight (-9,013)")
            ax.axhline(RANDOM, color="gray", ls=":", lw=1, label="random (-15,873)")
            ax.set_title(f"reward = {rw}, gamma = {gamma}")
            ax.set_xlabel("training steps (M)")
            ax.grid(alpha=0.3)
        axes[0][0].set_ylabel("episode score (original game score)")
        axes[0][-1].legend(fontsize=8, loc="lower right")
        fig.tight_layout()
        fig.savefig(os.path.join(out_dir, f"curve_g{gamma}.png"), dpi=110)
        plt.close(fig)
    print(f"→ {os.path.relpath(out_dir, ROOT)}/ (table.csv, curve_g*.png)")


if __name__ == "__main__":
    main()
