"""Postgres persistence for the cloud demo. No user input is interpolated into SQL."""
import os,sqlite3,json
from contextlib import contextmanager
import psycopg
from psycopg.types.json import Jsonb
from langgraph.checkpoint.postgres import PostgresSaver

def url():
    return os.environ["DATABASE_URL"]

def schema():
    with psycopg.connect(url()) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS accounts(
        id BIGSERIAL PRIMARY KEY, login TEXT UNIQUE,password TEXT,state TEXT NOT NULL,version INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS activity(rowid BIGSERIAL,owner BIGINT,token TEXT,status TEXT,calls TEXT,
        version INTEGER,created TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,PRIMARY KEY(owner,token));
        CREATE TABLE IF NOT EXISTS graph_requests(owner BIGINT,token TEXT,PRIMARY KEY(owner,token));
        CREATE TABLE IF NOT EXISTS lessons(owner BIGINT,chunk TEXT,meta JSONB,body TEXT,PRIMARY KEY(owner,chunk));""")
    with PostgresSaver.from_conn_string(url()) as cp: cp.setup()

class Ledger:
    def __init__(self,conn):self.conn=conn
    def execute(self,sql,params=()):
        sql=sql.replace("?","%s").replace("datetime('now','-10 minutes')","(clock_timestamp()-interval '10 minutes')")
        return self.conn.execute(sql,params)

@contextmanager
def connect():
    try:
        with psycopg.connect(url(),connect_timeout=10) as conn:
            yield Ledger(conn)
    except psycopg.IntegrityError as e:raise sqlite3.IntegrityError() from e
    except psycopg.Error as e:raise sqlite3.DatabaseError() from e

class Collection:
    """Full-text ranking keeps the free web worker independent of ONNX memory."""
    def __init__(self,owner):self.owner=owner
    def get(self,where=None,**kwargs):
        with psycopg.connect(url()) as db:
            rows=db.execute("SELECT chunk,meta,body FROM lessons WHERE owner=%s AND meta @> %s ORDER BY chunk",(self.owner,Jsonb(where or {}))).fetchall()
            return dict(ids=[r[0] for r in rows],metadatas=[r[1] for r in rows],documents=[r[2] for r in rows])
    def delete(self,ids):
        with psycopg.connect(url()) as db:
            db.execute("DELETE FROM lessons WHERE owner=%s AND chunk=ANY(%s)",(self.owner,ids))
    def upsert(self,ids,documents,metadatas):
        with psycopg.connect(url()) as db:
            with db.cursor() as cur:
                cur.executemany("""INSERT INTO lessons VALUES(%s,%s,%s,%s)
                ON CONFLICT(owner,chunk) DO UPDATE SET meta=excluded.meta,body=excluded.body""",
                [(self.owner,i,Jsonb(m),d) for i,d,m in zip(ids,documents,metadatas)])

def retrieve(uid,q,k):
    with psycopg.connect(url()) as db:
        rows=db.execute("""WITH terms AS (
          SELECT to_tsquery('english',string_agg(quote_literal(word),' | ')) AS query
          FROM unnest(tsvector_to_array(to_tsvector('english',%s))) word
          WHERE word NOT IN ('help','explain','tell','suggest','month','analyz','financi','budgetpilot'))
          SELECT meta,body,
          CASE WHEN lower(%s) LIKE lower(meta->>'title') || ' %%' AND owner=0 THEN 5 ELSE 0 END +
          ts_rank_cd(setweight(to_tsvector('english',meta->>'title'),'A') ||
          to_tsvector('english',body),query) AS score FROM lessons,terms
          WHERE owner IN (0,%s) AND to_tsvector('english',body) @@ query
          ORDER BY score DESC,chunk LIMIT %s""",(q,q,uid,k)).fetchall()
        return [dict(m,text=t,score=round(float(score),4)) for m,t,score in rows]

