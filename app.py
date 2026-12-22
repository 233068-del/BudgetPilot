import os,json,secrets,sqlite3,uuid
from safeguards import pakistan_today
from datetime import date
from flask import Flask,request,session,jsonify,send_file,Response
from werkzeug.security import generate_password_hash,check_password_hash
from plotly.offline import get_plotlyjs
from ledger import create_database,get_connection,summary,fresh,writes
import workflow,knowledge
from agent import choose,execute

app=Flask(__name__)
app.config.update(SECRET_KEY=secrets.token_hex(32),SESSION_COOKIE_SAMESITE="Strict",
                  MAX_CONTENT_LENGTH=1048576,TRUSTED_HOSTS=["localhost","127.0.0.1"])
app.add_url_rule("/library",view_func=knowledge.library,methods=["POST"])
@app.get("/")
def home(): return send_file("index.html")
@app.get("/charts.js")
def charts(): return Response(get_plotlyjs(),mimetype="application/javascript")

@app.post("/transcribe")
def transcribe():
    if not session.get("uid") or request.headers.get("X-Pilot")!="1":
        return "",403
    if request.mimetype!="audio/webm" or not request.content_length or request.content_length>1000000:
        return {"error":"Use a short WebM recording."},400
    from agent import transcribe_audio
    try:
        return jsonify(text=transcribe_audio(request.get_data()))
    except Exception:
        return {"error":"Could not transcribe. Check the Gemini key and network, or use Windows + H."},502

@app.post("/api")
def api():
    if request.headers.get("X-Pilot")!="1" or not request.is_json: return "",403
    if request.content_length and request.content_length>16384: return {"error":"Request too long"},413
    d=request.json
    try:
        op=d["op"]
        if op=="logout":
            invited=session.get("invited",False); session.clear(); session["invited"]=invited
            return {}
        with get_connection() as db:
            if op in ("login","register","demo"):
                demo=op=="demo"
                login="@"+uuid.uuid4().hex if demo else d["login"].strip().lower()
                if not demo and (not 2<=len(login)<=60 or login.startswith("@")): raise ValueError("Invalid login")
                if op=="login":
                    row=db.execute("SELECT id,password FROM accounts WHERE login=?",(login,)).fetchone()
                    if not row or not check_password_hash(row[1],d["password"]): raise ValueError("Check login and password")
                    uid=row[0]
                else:
                    if not demo and len(d["password"])<10: raise ValueError("Use at least ten characters")
                    uid=db.execute("INSERT INTO accounts(login,password,state) VALUES(?,?,?) RETURNING id",
                        (login,"" if demo else generate_password_hash(d["password"]),json.dumps(fresh(demo)))).fetchone()[0]
                invited=session.get("invited",False); session.clear(); session["invited"]=invited
                session.update(uid=uid,demo=demo)
                op="state"
            uid=session.get("uid")
            if not uid: return {"signed":False}
            row=db.execute("SELECT state,version FROM accounts WHERE id=?",(uid,)).fetchone()
            if not row: return {"signed":False}
            raw,v=row
            s=json.loads(raw)
            flow={}
            trace=[]
            status=""
            token=None
            if op!="state":
                if d["version"]!=v: raise ValueError("Data changed. Reload before retrying.")
                token=str(uuid.UUID(d["token"]))
                if op in ("approve","reject"):
                    row=db.execute("SELECT calls,created FROM activity WHERE owner=? AND token=? AND version=? AND status='pending' AND created>=datetime('now','-10 minutes')",(uid,token,v)).fetchone()
                    if not row: raise ValueError("Expired or already handled")
                    calls=json.loads(row[0])
                    status="rejected" if op=="reject" else "saved"
                    if db.execute("UPDATE activity SET status=? WHERE owner=? AND token=? AND status='pending'",(status,uid,token)).rowcount!=1: raise ValueError("Already handled")
                    if db.execute("SELECT 1 FROM graph_requests WHERE owner=? AND token=?",(uid,token)).fetchone():
                        flow=workflow.run(db,uid,token,v,s,choose,decision=op=="approve",expected=calls)
                        trace=flow.get("trace",[])
                    elif op=="approve": trace=execute(s,calls)
                else:
                    if op=="reset" and session["demo"]:
                        s=fresh(True)
                        calls=[["reset",{}]]
                        status="saved"
                    else:
                        if op=="agent":
                            if db.execute("SELECT 1 FROM activity WHERE owner=? AND token=?",(uid,token)).fetchone():raise ValueError("Duplicate request")
                            flow=workflow.run(db,uid,token,v,s,choose,d["prompt"])
                            calls=flow["calls"]
                            db.execute("INSERT INTO graph_requests VALUES(?,?)",(uid,token))
                        elif op=="manual": calls=[[d["tool"],d["args"]]]
                        else: raise ValueError("Unknown request")
                        trace=flow.get("trace",[]) if flow else execute(s,calls)
                        status="pending" if any(n in writes or n=="profile" for n,a in calls) else "checked"
                        if status=="pending": s=json.loads(raw)
                    db.execute("INSERT INTO activity(owner,token,status,calls,version) VALUES(?,?,?,?,?)",(uid,token,status,json.dumps(calls),v))
                if status=="saved" and flow:v+=1
                if status=="saved" and not flow:
                    if db.execute("UPDATE accounts SET state=?,version=version+1 WHERE id=? AND version=?",(json.dumps(s),uid,v)).rowcount!=1: raise ValueError("Reload and try again")
                    if json.loads(db.execute("SELECT state FROM accounts WHERE id=?",(uid,)).fetchone()[0])!=s: raise sqlite3.DatabaseError()
                    v+=1
            if op=="state":
                pending=db.execute("SELECT token,calls FROM activity WHERE owner=? AND version=? AND status='pending' AND created>=datetime('now','-10 minutes') ORDER BY rowid DESC LIMIT 1",(uid,v)).fetchone()
                if pending:
                    token=pending[0]
                    trace=execute(json.loads(raw),json.loads(pending[1]))
                    status="pending"
            return jsonify(signed=True,state=s,summary=summary(s),version=v,token=token,status=status,
                trace=trace,events=flow.get("events",[]),answer=flow.get("answer",""),sources=flow.get("evidence",[]),intent=flow.get("intent",""),demo=session["demo"],today=str(pakistan_today()),ai=bool(os.getenv("GEMINI_API_KEY")))
    except sqlite3.IntegrityError: return {"error":"Duplicate request or login already used"},409
    except sqlite3.Error: return {"error":"Storage unavailable. Check disk space and reload."},503
    except (ValueError,KeyError,TypeError,AttributeError,OverflowError) as exc:
        return {"error":str(exc) if type(exc)==ValueError else "Check the supplied fields, dates and amounts."},400

if __name__=="__main__":
    create_database()
    app.run(port=int(os.getenv("PILOT_PORT","5160")))




