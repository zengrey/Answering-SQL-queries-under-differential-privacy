import argparse, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from r2t_q3 import run_once

def exp_gsq(csv_path, eps, gsq_list, trials=60, beta=0.1, seed=123, out_png="gsq_vs_error_runtime.png"):
    rng = np.random.default_rng(seed)
    rows = []
    for GSQ in gsq_list:
        errs, times = [], []
        for _ in range(trials):
            s = int(rng.integers(0, 2**31-1))
            res = run_once(csv_path, GSQ, eps, beta=beta, seed=s)
            errs.append(res['rel_err'])
            times.append(res['runtime_sec'])
        rows.append({
            'GSQ': GSQ,
            'rel_err_mean': float(np.mean(errs)),
            'rel_err_std': float(np.std(errs)),
            'runtime_mean': float(np.mean(times))
        })
    df = pd.DataFrame(rows)
    print(df)

    fig, ax1 = plt.subplots()
    ax1.set_xlabel('GS_Q')
    ax1.set_xscale('log', base=10)
    ax1.set_ylabel('relative error')
    ax1.plot(df['GSQ'], df['rel_err_mean'], marker='o', color='tab:blue')
    ax1.grid(True, which='both', linestyle='--', alpha=0.4)

    ax2 = ax1.twinx()
    ax2.set_ylabel('runtime (s)')
    ax2.plot(df['GSQ'], df['runtime_mean'], marker='s', color='tab:orange')

    plt.title(f'R2T on Q3: Runtime and Error vs GS_Q (ε={eps})')
    fig.tight_layout()
    plt.savefig(out_png, dpi=150)
    print(f"Saved {out_png}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--eps", type=float, default=0.8)
    ap.add_argument("--beta", type=float, default=0.1)
    ap.add_argument("--trials", type=int, default=60)
    ap.add_argument("--out", default="gsq_vs_error_runtime.png")
    args = ap.parse_args()

    gsq_list = [1e4, 1e5, 1e6, 1e7]
    exp_gsq(args.csv, args.eps, gsq_list, trials=args.trials, beta=args.beta, out_png=args.out)