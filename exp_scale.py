import argparse, numpy as np, pandas as pd, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import time
from db_utils import get_conn
from r2t_q3 import run_once

SQL_REPORTING_Q3 = """
SET search_path TO {schema};

WITH base AS (
  SELECT
    c.c_custkey AS rp_id,
    (l.l_extendedprice * (1 - l.l_discount))::numeric AS psi
  FROM customer c
  JOIN orders o   ON c.c_custkey = o.o_custkey
  JOIN lineitem l ON l.l_orderkey = o.o_orderkey
  WHERE c.c_mktsegment = %s
    AND o.o_orderdate  < %s::date
    AND l.l_shipdate   > %s::date
)
SELECT rp_id, SUM(psi) AS s_j
FROM base
GROUP BY rp_id
ORDER BY rp_id;
"""

def extract_to_csv(dbname, schema, out_csv, mktsegment='BUILDING', date_s='1995-03-15'):
    conn = get_conn(dbname=dbname)
    try:
        with conn.cursor() as cur:
            cur.execute(SQL_REPORTING_Q3.format(schema=schema), (mktsegment, date_s, date_s))
            rows = cur.fetchall()
            df = pd.DataFrame(rows, columns=['rp_id','s_j'])
            df.to_csv(out_csv, index=False, header=False)
    finally:
        conn.close()

def exp_scale(dbname, schema_list, GSQ, eps, trials=30, out_png="scale_vs_error_runtime.png"):
    rows = []
    for schema in schema_list:
        csv_path = f"sja_q3_{schema}.csv"
        t0 = time.time()
        extract_to_csv(dbname, schema, csv_path)
        t1 = time.time()

        errs, times = [], []
        for _ in range(trials):
            res = run_once(csv_path, GSQ, eps, beta=0.1, seed=None)
            errs.append(res['rel_err'])
            times.append(res['runtime_sec'])
        rows.append({
            'schema': schema,
            'extract_time_sec': t1 - t0,
            'rel_err_mean': float(np.mean(errs)),
            'runtime_mean': float(np.mean(times))
        })
    df = pd.DataFrame(rows)
    print(df)

    # If your schema names encode SF like tpch_sf0p125 -> 0.125:
    def parse_sf(s):
        rest = s.replace('tpch_sf','')
        return float(rest.replace('p','.'))

    try:
        df['sf'] = df['schema'].apply(parse_sf)
        df.sort_values('sf', inplace=True)
        x = df['sf']
        x_label = 'Scale Factor (SF)'
        x_log = True
    except Exception:
        x = range(1, len(df)+1)
        x_label = 'Dataset index'
        x_log = False

    fig, ax1 = plt.subplots()
    ax1.set_xlabel(x_label)
    if x_log:
        ax1.set_xscale('log', base=2)
    ax1.set_ylabel('relative error')
    ax1.plot(x, df['rel_err_mean'], marker='o', color='tab:blue')
    ax1.grid(True, which='both', linestyle='--', alpha=0.4)

    ax2 = ax1.twinx()
    ax2.set_ylabel('runtime (s)')
    ax2.plot(x, df['runtime_mean'], marker='s', color='tab:orange', label='R2T compute')
    ax2.plot(x, df['extract_time_sec'], marker='^', color='tab:green', label='SQL extract')
    ax2.legend(loc='upper left')

    plt.title(f'R2T on Q3: Runtime and Error vs Data Size (ε={eps}, GS_Q={GSQ})')
    fig.tight_layout()
    plt.savefig(out_png, dpi=150)
    print(f"Saved {out_png}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dbname", default="tpch")
    ap.add_argument("--schemas", nargs='+', required=True, help="e.g., tpch_sf0p125 tpch_sf0p25 tpch_sf0p5 tpch_sf1 tpch_sf2")
    ap.add_argument("--GSQ", type=float, default=1e6)
    ap.add_argument("--eps", type=float, default=0.8)
    ap.add_argument("--trials", type=int, default=30)
    ap.add_argument("--out", default="scale_vs_error_runtime.png")
    args = ap.parse_args()

    exp_scale(args.dbname, args.schemas, GSQ=args.GSQ, eps=args.eps, trials=args.trials, out_png=args.out)