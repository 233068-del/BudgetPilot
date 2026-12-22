"""Local educational passages only. No account data enters the shared collection."""
import os,io,hashlib,re,threading
from datetime import datetime,timezone
from functools import lru_cache
from pathlib import Path
from flask import request,session
ROOT=Path(os.getenv("PILOT_INDEX",".knowledge"))
lock=threading.RLock()
NOTES={
"Emergency budgeting":"When money is short, protect meals, housing, medicines and travel to class first. List due dates before setting a daily cap. Pause optional subscriptions. If essential bills exceed cash, ask the university aid office about hardship support before the deadline.",
"50/30/20 budgeting rule":"The 50/30/20 rule divides take-home income into 50% for needs, 30% for wants and 20% for savings or debt repayment. For every 100 rupees this means 50, 30 and 20. Treat this split as a starting point. Adapt it if tuition and rent take a larger share.",
"Monthly allowance":"Plan your monthly allowance when it arrives. Reserve fixed bills and planned savings first. Divide the rest by the remaining days including today. Review the daily spending limit after each large purchase.",
"Saving strategies":"To save money this month, choose a target and deadline. Subtract savings already set aside. Divide the gap across remaining days. Look for one flexible expense you can reduce without missing classes or meals.",
"Needs versus wants":"A need protects health, housing or study. A want is a purchase you can delay. Travel to an exam can be a need while a taxi upgrade may be a want. Classify purchases by purpose.",
"Irregular income":"When freelance income varies, plan from money already received. Cover essentials through the next reliable payment. In a better month, reserve a buffer for a slow month.",
"Study costs":"For textbooks, tuition and exam fees, write down each deadline. Divide the cost by the number of allowances before it falls due. Ask the library about borrowing required books.",
"Reduce food spending":"Compare the cost of campus lunches with bringing food from home. Try replacing one takeaway meal each week and record the actual difference. Avoid cutting necessary nutrition.",
"Responsible spending":"Before buying headphones or other optional items, check cash after bills. Wait a day before impulse purchases. Review subscriptions weekly and cancel unused services.",
"Budget consistency":"For financial discipline, log purchases on the day they happen. Compare weekly totals and investigate unusual increases. Adjust one category at a time and check again next week."}
def digest(t):return hashlib.sha256(t.encode()).hexdigest()
@lru_cache
def client():
    import chromadb
    from chromadb.config import Settings
    return chromadb.PersistentClient(path=str(ROOT),settings=Settings(anonymized_telemetry=False))
@lru_cache
def encoder():
    from chromadb.utils.embedding_functions import ONNXMiniLM_L6_V2
    embed=ONNXMiniLM_L6_V2(preferred_providers=["CPUExecutionProvider"])
    embed.DOWNLOAD_PATH=ROOT.resolve()/"model"
    return embed
@lru_cache(maxsize=24)
def collection(uid):
    if os.getenv("PILOT_CLOUD")=="1":
        from cloud_store import Collection
        return Collection(uid)
    embed=encoder()
    return client().get_or_create_collection("student_"+str(uid),embedding_function=embed,metadata={"hnsw:space":"cosine"})
def index(uid,title,pages,force=False):
    h=digest("\n".join(pages))
    col=collection(uid)
    if not force and col.get(where={"hash":h},limit=1)["ids"]:return
    chunks=[]
    for page,text in enumerate(pages,1):
        words=text.split()
        for i in range(0,len(words),112):
            chunks.append((page,title+" | "+" ".join(words[i:i+144])))
            if i+144>=len(words):break
    if not chunks or len(chunks)>60:raise ValueError("Use a shorter text document")
    ids=[h+"-"+str(i) for i in range(len(chunks))]
    meta=[dict(title=title,topic=title,hash=h,document=h,chunk=i,page=p,
        source="Private upload" if uid else "BudgetPilot original lesson",url="",indexed=datetime.now(timezone.utc).isoformat()) for i,(p,t) in enumerate(chunks)]
    col.upsert(ids=ids,documents=[t for p,t in chunks],metadatas=meta)
@lru_cache(maxsize=1)
def seed():
    with lock:
        for title,t in NOTES.items():index(0,title,[t])
def expand_query(q):
    # Link common student vocabulary to concepts in the library.
    concepts=[
        (r"\b(?:essential|necessary|necessities|needs?)\b.*\b(?:optional|discretionary|wants?)\b|\boptional\b.*\bessential\b","needs versus wants"),
        (r"\b50\D+30\D+20\b","50/30/20 budgeting rule"),
        (r"\b(?:weekly|daily)\b.*\b(?:habits?|routine|tracking|discipline)\b|\b(?:track|monitor|review)\b.*\bweekly\b","budget consistency"),
        (r"\b(?:money is short|short on cash|pay first|urgent bills|running out of money|(?:cash|funds|money|income) (?:is |are )?(?:low|tight|short|insufficient)|prioriti[sz]e (?:bills|rent|essentials)|cannot afford (?:food|rent)|cash shortage)\b","emergency budgeting")]
    for pattern,topic in concepts:
        if re.search(pattern,q,re.I):return topic+" "+q
    return q

def search(uid,q):
    q=expand_query(q)
    seed()
    k=max(1,min(8,int(os.getenv("PILOT_K","4"))))
    if os.getenv("PILOT_CLOUD")=="1":
        from cloud_store import retrieve
        return retrieve(uid,q,k)
    out=[]
    for owner in ([0,uid] if uid else [0]):
        col=collection(owner)
        if not col.count():continue
        r=col.query(query_texts=[q],n_results=min(k,col.count()))
        for m,t,d in zip(r["metadatas"][0],r["documents"][0],r["distances"][0]):
            if 1-d>=float(os.getenv("PILOT_SIM","0.35")):
                out.append(dict(m,text=t,score=round(1-d,4)))
    return sorted(out,key=lambda x:-x["score"])[:k]
def listing(uid):
    result={}
    for owner in [0,uid]:
        for m in collection(owner).get(include=["metadatas"])["metadatas"]:
            key=str(owner)+m["hash"]
            result.setdefault(key,dict(m,count=0,private=bool(owner)))["count"]+=1
    return list(result.values())
def library():
    uid=session.get("uid")
    if not uid or request.headers.get("X-Pilot")!="1":return {},403
    try:
        with lock:
            seed()
            f=request.files.get("file")
            if f:
                name=Path(f.filename).name[:100]
                raw=f.read()
                if len(raw)>750000:raise ValueError()
                if name.lower().endswith(".pdf") and raw.startswith(b"%PDF"):
                    from pypdf import PdfReader
                    pdf=PdfReader(io.BytesIO(raw))
                    if len(pdf.pages)>30:raise ValueError()
                    pages=[p.extract_text() or "" for p in pdf.pages]
                elif name.lower().endswith((".txt",".md")) and b"\0" not in raw:pages=[raw.decode("utf-8-sig")]
                else:raise ValueError()
                index(uid,name,pages)
            if request.form.get("id"):
                col=collection(uid)
                data=col.get(where={"hash":request.form["id"]})
                if not data["ids"]:raise ValueError()
                if request.form.get("action")=="remove":col.delete(ids=data["ids"])
                else:
                    for m in data["metadatas"]:m["indexed"]=datetime.now(timezone.utc).isoformat()
                    col.upsert(ids=data["ids"],documents=data["documents"],metadatas=data["metadatas"])
            q=request.form.get("query","")[:500]
            return dict(engine="PostgreSQL full-text" if os.getenv("PILOT_CLOUD")=="1" else "ChromaDB · MiniLM L6 v2",docs=listing(uid),hits=search(uid,q) if q else [])
    except Exception:return {"error":"Index unavailable or invalid document. Use text PDF, TXT or MD under 750 KB."},400
if __name__=="__main__":seed();print(collection(0).count())


