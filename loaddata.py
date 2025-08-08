import argparse, os
from db_utils import get_conn, copy_tbl

def load_all(dbname, data_dir):
    conn = get_conn(dbname=dbname)
    try:
        copy_tbl(conn, "region",   os.path.join(data_dir, "region.tbl"))
        copy_tbl(conn, "nation",   os.path.join(data_dir, "nation.tbl"))
        copy_tbl(conn, "customer", os.path.join(data_dir, "customer.tbl"))
        copy_tbl(conn, "orders",   os.path.join(data_dir, "orders.tbl"))
        copy_tbl(conn, "lineitem", os.path.join(data_dir, "lineitem.tbl"))
        copy_tbl(conn, "part",     os.path.join(data_dir, "part.tbl"))
        copy_tbl(conn, "supplier", os.path.join(data_dir, "supplier.tbl"))
        copy_tbl(conn, "partsupp", os.path.join(data_dir, "partsupp.tbl"))
        print("Load complete.")
    finally:
        conn.close()

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--dbname", default="tpch")
    ap.add_argument("--data_dir", required=True)
    args = ap.parse_args()
    load_all(args.dbname, args.data_dir)