import argparse, pandas as pd
from db_utils import get_conn

SQL_REPORTING_Q3 = """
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

def run_reporting(dbname, mktsegment='BUILDING', date_s='1995-03-13', out_csv='sja_q3_customer_sums.csv'):
    conn = get_conn(dbname=dbname)
    try:
        with conn.cursor() as cur:
            cur.execute(SQL_REPORTING_Q3, (mktsegment, date_s, date_s))
            rows = cur.fetchall()
            df = pd.DataFrame(rows, columns=['rp_id','s_j'])
            df.to_csv(out_csv, index=False, header=False)
            print(f"Wrote {out_csv} with {len(df)} rows")
    finally:
        conn.close()

if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--dbname", default="tpch")
    ap.add_argument("--mktsegment", default="BUILDING")
    ap.add_argument("--date", default="1995-03-13")
    ap.add_argument("--out", default="sja_q3_customer_sums.csv")
    args = ap.parse_args()
    run_reporting(args.dbname, args.mktsegment, args.date, args.out)