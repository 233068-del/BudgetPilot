import os,secrets,time,collections,threading
os.environ["PILOT_DB"]="presentation.sqlite3"
os.environ["PILOT_INDEX"]=".presentation"
from app import app,session,request,create_database
from waitress import serve
from pathlib import Path
os.environ.setdefault("PILOT_PORT","5159")
invite=secrets.token_urlsafe(24)
Path(".invitation").write_text(invite)
app.config.update(TRUSTED_HOSTS=[".trycloudflare.com",".app.lhr.life","127.0.0.1"],SESSION_COOKIE_SECURE=True)
hits=collections.deque()
lock=threading.Lock()
@app.before_request
def guard():
    if request.method=="GET" and request.path=="/":
        if secrets.compare_digest(request.args.get("join","").encode(),invite.encode()):
            session["invited"]=True
            return "",302,{"Location":"/"}
    if not session.get("invited"):return "Open your BudgetPilot invitation link.",403
    if request.method=="POST":
        with lock:
            now=time.monotonic()
            while hits and hits[0]<now-60:hits.popleft()
            if len(hits)>=45:return {"error":"Please wait one minute."},429
            hits.append(now)
@app.after_request
def secure(response):
    response.headers.update({"Referrer-Policy":"no-referrer","Cache-Control":"no-store","X-Frame-Options":"DENY","X-Robots-Tag":"noindex"})
    return response
create_database()
import knowledge; knowledge.seed()
serve(app,host="127.0.0.1",port=5159,max_request_body_size=1100000)


