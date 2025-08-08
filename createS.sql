SET search_path TO public;

DROP TABLE IF EXISTS region CASCADE;
DROP TABLE IF EXISTS nation CASCADE;
DROP TABLE IF EXISTS customer CASCADE;
DROP TABLE IF EXISTS orders CASCADE;
DROP TABLE IF EXISTS lineitem CASCADE;
DROP TABLE IF EXISTS part CASCADE;
DROP TABLE IF EXISTS supplier CASCADE;
DROP TABLE IF EXISTS partsupp CASCADE;

CREATE TABLE region (
  r_regionkey INTEGER PRIMARY KEY,
  r_name      TEXT,
  r_comment   TEXT
);

CREATE TABLE nation (
  n_nationkey INTEGER PRIMARY KEY,
  n_name      TEXT,
  n_regionkey INTEGER REFERENCES region(r_regionkey),
  n_comment   TEXT
);

CREATE TABLE customer (
  c_custkey     INTEGER PRIMARY KEY,
  c_name        TEXT,
  c_address     TEXT,
  c_nationkey   INTEGER REFERENCES nation(n_nationkey),
  c_phone       TEXT,
  c_acctbal     NUMERIC,
  c_mktsegment  TEXT,
  c_comment     TEXT
);

CREATE TABLE orders (
  o_orderkey      INTEGER PRIMARY KEY,
  o_custkey       INTEGER REFERENCES customer(c_custkey),
  o_orderstatus   TEXT,
  o_totalprice    NUMERIC,
  o_orderdate     DATE,
  o_orderpriority TEXT,
  o_clerk         TEXT,
  o_shippriority  INTEGER,
  o_comment       TEXT
);

CREATE TABLE lineitem (
  l_orderkey      INTEGER REFERENCES orders(o_orderkey),
  l_partkey       INTEGER,
  l_suppkey       INTEGER,
  l_linenumber    INTEGER,
  l_quantity      NUMERIC,
  l_extendedprice NUMERIC,
  l_discount      NUMERIC,
  l_tax           NUMERIC,
  l_returnflag    TEXT,
  l_linestatus    TEXT,
  l_shipdate      DATE,
  l_commitdate    DATE,
  l_receiptdate   DATE,
  l_shipinstruct  TEXT,
  l_shipmode      TEXT,
  l_comment       TEXT
);

CREATE TABLE part (
  p_partkey     INTEGER PRIMARY KEY,
  p_name        TEXT,
  p_mfgr        TEXT,
  p_brand       TEXT,
  p_type        TEXT,
  p_size        INTEGER,
  p_container   TEXT,
  p_retailprice NUMERIC,
  p_comment     TEXT
);

CREATE TABLE supplier (
  s_suppkey     INTEGER PRIMARY KEY,
  s_name        TEXT,
  s_address     TEXT,
  s_nationkey   INTEGER REFERENCES nation(n_nationkey),
  s_phone       TEXT,
  s_acctbal     NUMERIC,
  s_comment     TEXT
);

CREATE TABLE partsupp (
  ps_partkey    INTEGER REFERENCES part(p_partkey),
  ps_suppkey    INTEGER REFERENCES supplier(s_suppkey),
  ps_availqty   INTEGER,
  ps_supplycost NUMERIC,
  ps_comment    TEXT
);

CREATE INDEX ON customer(c_mktsegment);
CREATE INDEX ON orders(o_custkey);
CREATE INDEX ON orders(o_orderdate);
CREATE INDEX ON lineitem(l_orderkey);
CREATE INDEX ON lineitem(l_shipdate);