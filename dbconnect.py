import psycopg2, os

def get_conn(dbname="tpch", user=None, password=None, host="localhost", port=5432):
    user = user or os.environ.get("PGUSER", "postgres")
    password = password or os.environ.get("PGPASSWORD", "")
    return psycopg2.connect(dbname=dbname, user="rey", password="123", host=host, port=port)

def copy_tbl(conn, table, path, delimiter='|'):
    with conn.cursor() as cur, open(path, 'r', newline='') as f:
        cur.copy_expert(f"COPY {table} FROM STDIN WITH (FORMAT csv, DELIMITER '{delimiter}')", f)
    conn.commit()