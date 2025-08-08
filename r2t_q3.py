import argparse, math, time, numpy as np, pandas as pd

def load_customer_sums(csv_path):
    df = pd.read_csv(csv_path, names=['rp_id','s_j'])
    df['s_j'] = pd.to_numeric(df['s_j'])
    return df

def compute_true_answer(df):
    return float(df['s_j'].sum())

def compute_Q_tau(df, tau):
    s = df['s_j'].values
    return float(np.minimum(s, tau).sum())

def r2t(df, GSQ, eps, beta=0.1, seed=None):
    if seed is not None:
        np.random.seed(seed)
    m = int(math.floor(math.log2(GSQ)))
    if m <= 0:
        raise ValueError("GSQ must be >= 2.")
    taus = [2**j for j in range(1, m+1)]  # tau grid

    q0 = 0.0
    best = q0
    penalty_coeff = (m * math.log(m / beta)) / eps

    for tau in taus:
        q_tau = compute_Q_tau(df, tau)
        scale = (m * tau) / eps
        noise = np.random.laplace(loc=0.0, scale=scale)
        penalty = penalty_coeff * tau
        score = q_tau + noise - penalty
        if score > best:
            best = score

    return best

def run_once(csv_path, GSQ, eps, beta=0.1, seed=None):
    df = load_customer_sums(csv_path)
    q_true = compute_true_answer(df)
    start = time.time()
    q_priv = r2t(df, GSQ, eps, beta=beta, seed=seed)
    end = time.time()
    rel_err = abs(q_priv - q_true) / max(1.0, abs(q_true))
    return {
        'q_true': q_true,
        'q_priv': q_priv,
        'rel_err': rel_err,
        'runtime_sec': end - start,
        'GSQ': GSQ,
        'eps': eps
    }

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--GSQ", type=float, default=1e6)
    ap.add_argument("--eps", type=float, default=0.8)
    ap.add_argument("--beta", type=float, default=0.1)
    ap.add_argument("--seed", type=int, default=None)
    args = ap.parse_args()

    res = run_once(args.csv, args.GSQ, args.eps, beta=args.beta, seed=args.seed)
    print(f"Q_true={res['q_true']:.4f}, Q_priv={res['q_priv']:.4f}, "
          f"rel_err={100*res['rel_err']:.3f}% (runtime={res['runtime_sec']:.3f}s)")