"""Invite-only classroom service with PostgreSQL persistence."""
import os,secrets,time,threading
from collections import deque
os.environ["PILOT_CLOUD"]="1"
from app import app,request,session,create_database,knowledge
from flask import redirect
from waitress import serve

required=["DEMO_PASS","SESSION_SECRET","DATABASE_URL","GEMINI_API_KEY"]
missing=[key for key in required if not os.getenv(key,"").strip()]
if missing:
    raise RuntimeError("Missing service variables: "+", ".join(missing))
password=os.environ["DEMO_PASS"]
if len(password)<12:raise RuntimeError("Use a longer DEMO_PASS")
hosts=["localhost","127.0.0.1","healthcheck.railway.app"]
for key in ("RENDER_EXTERNAL_HOSTNAME","RAILWAY_PUBLIC_DOMAIN","RAILWAY_PRIVATE_DOMAIN","PILOT_PUBLIC_HOST"):
    if os.getenv(key):hosts.append(os.environ[key].strip())
app.config.update(SECRET_KEY=os.environ["SESSION_SECRET"],SESSION_COOKIE_SECURE=True,
                  TRUSTED_HOSTS=hosts)
recent=deque()
lock=threading.Lock()

@app.get("/health")
def health():return "OK"

@app.before_request
def authorize():
    if request.path=="/health":return
    if request.path=="/" and not session.get("invited"):
        if request.method=="POST" and secrets.compare_digest(request.form.get("code","").encode(),password.encode()):
            session["invited"]=True
            return redirect("/")
        return """<!doctype html><meta name="viewport" content="width=device-width"><title>BudgetPilot</title>
        <body style="font:18px system-ui;background:#e7f6ee;color:#124439;padding:10vw">
        <h1>BudgetPilot</h1><form method=post><label>Classroom access code
        <input type=password required name=code></label> <button>Open demo</button></form></body>"""
    if not session.get("invited"):return {},403
    if request.method=="POST":
        with lock:
            now=time.monotonic()
            while recent and recent[0]<now-60:recent.popleft()
            if len(recent)>=45:return {"error":"Please wait a minute."},429
            recent.append(now)
@app.post("/")
def enter():return redirect("/")
@app.after_request
def headers(response):
    response.headers.update({"Cache-Control":"no-store","Referrer-Policy":"no-referrer","X-Frame-Options":"DENY","X-Robots-Tag":"noindex"})
    return response
if __name__=="__main__":
    print("Initializing PostgreSQL and LangGraph",flush=True)
    create_database()
    print("Indexing lessons",flush=True)
    knowledge.seed()
    print("Starting HTTP server on configured PORT",flush=True)
    serve(app,host="0.0.0.0",port=int(os.environ.get("PORT","10000")),threads=3,max_request_body_size=1100000)

