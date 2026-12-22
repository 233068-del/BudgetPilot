"""Offline labeled retrieval and optional live end-to-end checks."""
import time,sys,tempfile,uuid,statistics
import knowledge
queries=["How to budget in an emergency","Explain the 50/30/20 rule","Plan a monthly allowance","Help me save 3000 this month","How do needs differ from wants","How to handle irregular earnings","How to pay tuition fees","Spend less on lunches","How to stop impulse buying","Review weekly spending habits","Money is short. What should I pay first?","Split income 50 30 20","Daily allowance management","Savings strategy","Essential vs optional purchases"]
labels=list(range(10))+list(range(5))
if __name__=="__main__":
    knowledge.ROOT=knowledge.ROOT/"benchmark-only"
    knowledge.seed()
    times=[];hits=[];first=[]
    for q,i in zip(queries,labels):
        start=time.perf_counter()
        r=knowledge.search(0,q)
        times.append(time.perf_counter()-start)
        labels_found=[x["title"] for x in r]
        title=list(knowledge.NOTES)[i]
        hits.append(title in labels_found)
        first.append(title in labels_found[:1])
        if not first[-1]:print("miss",q,labels_found)
    print("top1, recall@4, precision@4, median ms",sum(first)/15,sum(hits)/15,sum(hits)/60,statistics.median(times)*1000,flush=True)
    if "--live" in sys.argv:
        import app,ledger
        with tempfile.TemporaryDirectory() as tmp:
            ledger.DATABASE_NAME=tmp+"/fiction.sqlite3"
            c=app.app.test_client()
            ledger.create_database()
            def post(op,v=0,**kw):
                data=c.post("/api",json={"op":op,"version":v,"token":str(uuid.uuid4()),**kw},headers={"X-Pilot":"1"}).get_json()
                if not data or "error" in data:raise ValueError(data)
                return data
            post("demo")
            v=0
            for q in ["Explain the 50/30/20 rule","Analyze my spending and suggest a strategy to save 3000 this month","Add 500 for lunch","Actually change that to 550","Add 600 lunch and 300 transport then show balance","What if I spend 2000 on headphones?","I have 7000 for 18 days with total essentials 2500 transport and savings 1000, make a survival plan"]:
                start=time.perf_counter()
                try:
                    d=post("agent",v,prompt=q)
                    if d["status"]=="pending":
                        d=post("approve",v,token=d["token"])
                        v=d["version"]
                    print(q,d["intent"],[(t["tool"],t["args"]) for t in d["trace"]],d["summary"]["balance"],[a["title"] for a in d["sources"]],round(time.perf_counter()-start,2),flush=True)
                except Exception as e:print(str(e)[:140])

