"""One request per checkpoint thread. The Flask transaction owns the commit."""
import json,time,os,sqlite3,re
from copy import deepcopy
from typing import TypedDict
from langgraph.graph import StateGraph,START,END
from langgraph.types import Command,interrupt
from langgraph.checkpoint.sqlite import SqliteSaver
import ledger,knowledge
import safeguards
from agent import execute
from ledger import summary,money,writes

class State(TypedDict,total=False):
    uid:int
    objective:str
    messages:list
    intent:str
    calls:list
    evidence:list
    approved:bool
    events:list
    retries:int
    error:str
    answer:str
    trace:list
    focus:int
    target:int
    request_id:str

def run(db,uid,token,version,s,choose,prompt="",decision=None,expected=None):
    config={"configurable":{"thread_id":f"{uid}:{token}"},"recursion_limit":24}
    def normalize(x):
        if not isinstance(prompt,str) or not 0<len(prompt.strip())<=800:raise ValueError("Enter a short request")
        q=" ".join(prompt.split())
        return dict(objective=q,messages=[q])
    def plan(x):
        q=x["objective"]
        if q.lower().strip("!.") in ("hello","hi","help"):
            return dict(intent="help",calls=[])
        context=deepcopy(s)
        if re.search(r"\b(that|it|previous|last)\b",q,re.I) and re.search("change|edit|correct|delete",q,re.I):
            ref=s.get("focus")
            if s.get("focus_thread"):
                previous=graph.get_state({"configurable":{"thread_id":f"{uid}:{s['focus_thread']}"}})
                if previous.values.get("focus")!=ref:raise ValueError("Please provide the expense ID.")
            if not ref:raise ValueError("Which expense ID should I use?")
            q+=f" Refer only to expense ID {ref}."
        if re.search(r"^explain |^what is |^how does ",q,re.I) and not re.search(r"\b(my|mine)\b",q,re.I):
            return dict(intent="knowledge",calls=[])
        safeguards.check_input(x["objective"])
        calls=safeguards.validate(x["objective"],choose(q,context),s)
        if "ref" in locals() and any(n in ("update_expense","delete_expense") and a.get("id")!=ref for n,a in calls):
            raise ValueError("Please confirm the expense ID explicitly.")
        if not calls:raise ValueError("Please specify an expense or budgeting question.")
        if len(calls)>10:raise ValueError("Split this into smaller requests.")
        if any(n in writes for n,a in calls) and re.search(r"what if|can i afford|hypothetical|simulate",q,re.I):
            raise ValueError("Simulation blocked a real change. Try the What-if panel.")
        advice=any(n in ("knowledge","survival","save_plan") for n,a in calls) or bool(re.search("advice|strategy|suggest|help me save|analy[sz]e|recommend",q,re.I))
        actions=[[n,a] for n,a in calls if n!="knowledge"]
        if not actions and re.search(r"\bmy\b",q,re.I):actions=[["get_balance",{}]]
        if advice and any(n in writes for n,a in actions) and actions[-1][0]!="get_balance":actions.append(["get_balance",{}])
        target=next((a.get("target") for n,a in calls if n=="knowledge" and a.get("target") is not None),None)
        from ledger import GoalQuery,cents
        return dict(intent=("hybrid" if actions else "knowledge") if advice else "financial",calls=actions,
                    target=cents(GoalQuery(target=target).target) if target is not None else None)
    def preview(x):
        return dict(trace=execute(deepcopy(s),x["calls"]))
    def approve(x):
        return dict(approved=interrupt({"calls":x["calls"]}))
    def apply(x):
        if x["calls"]!=expected or not x.get("approved"):raise ValueError("Approval does not match")
        trace=execute(s,x["calls"])
        if trace!=x["trace"]:raise ValueError("Preview changed. Request a new preview.")
        if any(n=="add_expense" for n,a in x["calls"]) and s.get("focus"):s["focus_thread"]=token
        updated=db.execute("UPDATE accounts SET state=?,version=version+1 WHERE id=? AND version=?",(json.dumps(s),uid,version))
        if updated.rowcount!=1:raise ValueError("Reload before retrying")
        return dict(trace=trace,focus=s.get("focus"))
    def verify(x):
        raw=db.execute("SELECT state FROM accounts WHERE id=?",(uid,)).fetchone()[0]
        if json.loads(raw)!=s or summary(json.loads(raw))!=summary(s):raise sqlite3.DatabaseError()
        return {}
    def retrieve(x):
        try:
            query=x["objective"]
            if any(n in ("survival","save_plan") for n,a in x["calls"]):query="Emergency budgeting and monthly allowance "+query
            return dict(evidence=knowledge.search(uid,query))
        except Exception:return dict(evidence=[],error="Index unavailable. No guidance added.")
    def answer(x):
        if x.get("approved") is False:return dict(answer="Cancelled. No changes made.")
        if x["intent"]=="help":return dict(answer="Ask about a budget rule, record an expense or compare a purchase.")
        parts=[]
        if x["calls"]:
            t=summary(s)
            parts.append(f"{s['currency']} {money(t['balance'])} available. Daily limit {money(t['daily'])}.")
            if x["intent"]=="hybrid":
                if t["categories"]:
                    k=max(t["categories"],key=t["categories"].get)
                    parts.append(f"Largest category: {k} ({money(t['categories'][k])}). Review flexible purchases there first.")
                if x.get("target") is not None:
                    gap=max(0,x["target"]-t["budget"].get("Saved",0))
                    room=t["balance"]-t["budget"].get("Upcoming",0)-gap
                    parts.append(f"For this alternative monthly goal, set aside {money(gap)} more. Daily room {money(max(0,room)//t['days'])}. Shortfall {money(max(0,-room))}.")
        if x["intent"] in ("hybrid","knowledge"):
            docs=x.get("evidence",[])
            if x.get("error"):parts.append(x["error"])
            parts.append("From the library [1] "+docs[0]["text"].split(" | ",1)[-1][:650] if docs else "No relevant evidence found. Try another topic.")
        return dict(answer=" ".join(parts))
    def wrap(name,fn):
        def step(x):
            start=time.perf_counter()
            try:out=fn(x)
            except ValueError as e:
                if name=="Plan" and "Gemini unavailable" in str(e) and not x.get("retries"):
                    time.sleep(0.6)
                    out=dict(retries=1,error="Gemini unavailable")
                else:raise
            if name=="Plan" and "calls" in out:out["error"]=""
            out["events"]=x.get("events",[])+[dict(node=name,ms=round((time.perf_counter()-start)*1000,1))]
            return out
        return step
    g=StateGraph(State)
    for name,fn in [("Input",normalize),("Plan",plan),("Retry",lambda x:{}),("Tools",preview),("Approval",approve),
                    ("Execute",apply),("Verify",verify),("Retrieve",retrieve),("Respond",answer)]:
        g.add_node(name,wrap(name,fn))
    g.add_edge(START,"Input")
    g.add_edge("Input","Plan")
    g.add_conditional_edges("Plan",lambda x:"Retry" if x.get("error") else "Tools" if x["calls"] else "Retrieve" if x["intent"]=="knowledge" else "Respond")
    g.add_edge("Retry","Plan")
    g.add_conditional_edges("Tools",lambda x:"Approval" if any(n in writes for n,a in x["calls"]) else "Verify")
    g.add_conditional_edges("Approval",lambda x:"Execute" if x["approved"] else "Respond")
    g.add_edge("Execute","Verify")
    g.add_conditional_edges("Verify",lambda x:"Retrieve" if x["intent"]=="hybrid" else "Respond")
    g.add_edge("Retrieve","Respond")
    g.add_edge("Respond",END)
    if os.getenv("PILOT_CLOUD")=="1":
        from cloud_store import PostgresSaver,url
        saver=PostgresSaver.from_conn_string(url())
    else:saver=SqliteSaver.from_conn_string(ledger.DATABASE_NAME+".graph.sqlite3")
    with saver as cp:
        graph=g.compile(checkpointer=cp)
        state=graph.get_state(config)
        if decision is None:
            if state.values:raise ValueError("Duplicate request")
            payload=dict(uid=uid,request_id=token)
        else:
            if "Approval" not in state.next or state.values["calls"]!=expected:raise ValueError("Approval unavailable. Start again.")
            payload=Command(resume=decision)
        out=graph.invoke(payload,config)
        if out.pop("__interrupt__",None):out["events"].append(dict(node="Awaiting approval",ms=0))
        if decision is False:out["trace"]=[]
        return out

