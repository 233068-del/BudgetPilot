"""BudgetPilot local ledger, adapted from SpendWise v1.1 db.py."""
import sqlite3, calendar, os
from safeguards import pakistan_today
from datetime import date, timedelta
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict, TypeAdapter
from typing import Annotated, Literal

DATABASE_NAME = os.getenv("PILOT_DB","pilot.sqlite3")
from contextlib import contextmanager,closing
@contextmanager
def get_connection():
    if os.getenv('PILOT_CLOUD')=='1':
        from cloud_store import connect
        with connect() as db:yield db
        return
    with closing(sqlite3.connect(DATABASE_NAME)) as db, db:
        yield db

def create_database():
    if os.getenv('PILOT_CLOUD')=='1':
        from cloud_store import schema
        return schema()
    with get_connection() as connection:
        connection.executescript("""
        CREATE TABLE IF NOT EXISTS accounts(
          id INTEGER PRIMARY KEY AUTOINCREMENT, login TEXT UNIQUE, password TEXT,
          state TEXT NOT NULL, version INTEGER DEFAULT 0);
        CREATE TABLE IF NOT EXISTS activity(
          owner INTEGER, token TEXT, status TEXT, calls TEXT, version INTEGER,
          created TEXT DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY(owner,token));
        CREATE TABLE IF NOT EXISTS graph_requests(owner INTEGER,token TEXT,PRIMARY KEY(owner,token));
        """)

def fresh(demo=False):
    today=pakistan_today()
    m=str(today)[:7]
    s=dict(name="Amina" if demo else "Student",currency="PKR",theme="Light",voice=False,
           alerts=True,months={},expenses=[],next=1)
    if demo:
        s["months"][m]=dict(Allowance=25000,Food=6000,Transport=3500,Goal=4000,Saved=1000,Upcoming=2200)
        s["months"][m]={k:v*100 for k,v in s["months"][m].items()}
        for i,(name,n,cat) in enumerate([("Books",2100,"Study"),("Campus bus",1500,"Transport"),
                ("Groceries",3900,"Food"),("Lunch",1100,"Food"),("Coffee",350,"Food"),("Printing",200,"Study")]):
            apply(s,"add_expense",dict(name=name,amount=n,category=cat,date=str(today-timedelta(days=min(today.day-1,5-i)))))
        apply(s,"add_expense",dict(name="Last month",amount=9800,category="Other",date=str(today.replace(day=1)-timedelta(days=1))))
    s.pop("focus",None)
    return s

Category=Literal["Food","Transport","Study","Shopping","Rent","Health","Other"]
Money=Annotated[Decimal,Field(ge=0,max_digits=11,decimal_places=2)]
class Args(BaseModel):
    model_config=ConfigDict(extra="forbid")
class Expense(Args):
    name:str=Field(min_length=1,max_length=70,pattern=r"\S")
    amount:Money=Field(gt=0)
    category:Category
    date:str
class Delete(Args):
    id:int=Field(gt=0,strict=True)
class Edit(Expense,Delete): pass
class Budget(Args):
    item:Literal["Allowance","Food","Transport","Study","Shopping","Rent","Health","Other","Goal","Saved","Upcoming"]
    amount:Money
class Plan(Args):
    days:int=Field(ge=1,le=366,strict=True)
    extra_essentials:Money
    cash:Money|None=None
    savings:Money|None=None
    essentials:Money|None=None
class Purchase(Args):
    amount:Money=Field(gt=0)
class Cut(Args):
    category:Category
    percent:int=Field(gt=0,le=100,strict=True)
class GoalQuery(Args):
    target:Money|None=None
class Profile(Args):
    name:str=Field(min_length=1,max_length=40)
    theme:Literal["Light","Dark"]
    currency:Literal["PKR","USD","INR","GBP"]
    voice:bool
    alerts:bool
    threshold:int=Field(default=80,ge=50,le=100)

writes=dict(add_expense=Expense,update_expense=Edit,delete_expense=Delete,set_budget=Budget,save_plan=Plan)
reads=dict(get_balance=Args,get_expenses=Args,survival=Plan,what_if=Purchase,reduce_spending=Cut)
def cents(v): return int(v*100)
def money(n): return format(Decimal(n)/100,",.2f")

def summary(s):
    today=pakistan_today()
    month=str(today)[:7]
    days=calendar.monthrange(today.year,today.month)[1]-today.day+1
    b=s["months"].get(month,{})
    cats={}
    trend={}
    for e in s["expenses"]:
        m=e["date"][:7]
        trend[m]=trend.get(m,0)+e["amount"]
        if m==month:
            c=e["category"]
            cats[c]=cats.get(c,0)+e["amount"]
    spent=sum(cats.values())
    allowance=b.get("Allowance",0)
    saved=b.get("Saved",0)
    goal=b.get("Goal",0)
    left=allowance-spent
    cash=left-saved
    free=cash-b.get("Upcoming",0)-max(0,goal-saved)
    alerts=[]
    for k in ["Allowance",*cats]:
        n=spent if k=="Allowance" else cats[k]
        if k in b and n*100>=s.get("threshold",80)*b[k] and n:
            alerts.append(f"{k} · {money(n)} of {money(b[k])} used")
    if free<0: alerts.append("Shortfall after reserves · "+money(-free))
    if saved*(today.day+days-1)<goal*today.day: alerts.append("Savings behind monthly pace")
    prev=trend.get(str(today.replace(day=1)-timedelta(days=1))[:7],0)
    if prev and spent*100>prev*125:alerts.append("Spending exceeds last month by more than 25%")
    today_total=sum(e["amount"] for e in s["expenses"] if e["date"]==str(today))
    if today_total>max(0,free+today_total)//days:alerts.append("Today exceeded the starting daily allowance")
    if cash<b.get("Upcoming",0):alerts.append("Cash below upcoming bills")
    return dict(month=month,days=days,budget=b,categories=cats,trend=trend,change=spent-prev,
                spent=spent,remaining=left,balance=cash,free=free,daily=max(0,free)//days,alerts=alerts)

def apply(s,tool,args):
    model={**writes,**reads,"profile":Profile}.get(tool)
    if not model: raise ValueError("Unknown action")
    a=model.model_validate(args).model_dump()
    t=summary(s)
    b=t["budget"]
    if tool=="profile": s.update(a)
    elif tool=="set_budget":
        s["months"].setdefault(t["month"],{})[a["item"]]=cents(a["amount"])
    elif tool in ("add_expense","update_expense","delete_expense"):
        rows=s["expenses"]
        if "id" in a:
            old=next((e for e in rows if e["id"]==a["id"]),None)
            if not old: raise ValueError("Expense unavailable")
        if tool!="delete_expense":
            d=date.fromisoformat(a["date"])
            if str(d)!=a["date"] or d>pakistan_today(): raise ValueError("Choose a valid date through today")
            a["amount"]=cents(a["amount"])
        if tool=="add_expense":
            rows.append(dict(a,id=s["next"]))
            s.pop("focus_thread",None)
            s["focus"]=s["next"]
            s["next"]+=1
        elif tool=="update_expense": rows[rows.index(old)]=a
        else:
            rows.remove(old)
            if s.get("focus")==a["id"]:s.pop("focus",None)
    elif tool=="get_expenses": return s["expenses"][-50:]
    elif tool in ("what_if","reduce_spending"):
        delta=-cents(a["amount"]) if tool=="what_if" else t["categories"].get(a["category"],0)*a["percent"]//100
        after=t["free"]+delta
        return dict(before=t["free"],change=delta,after=after,daily=max(0,after)//t["days"],shortfall=max(0,-after))
    elif tool in ("survival","save_plan"):
        cash=t["balance"] if a["cash"] is None else cents(a["cash"])
        essential=(b.get("Upcoming",0) if a["essentials"] is None else cents(a["essentials"]))+cents(a["extra_essentials"])
        savings=max(0,b.get("Goal",0)-b.get("Saved",0)) if a["savings"] is None else cents(a["savings"])
        reserve=essential+savings
        pool=max(0,cash-reserve)
        limits={k:max(0,v-t["categories"].get(k,0)) for k,v in b.items() if k in Category.__args__}
        total=sum(limits.values())
        allocations={k:v*pool//max(total,pool,1) for k,v in limits.items()}
        plan=dict(essential=essential,savings=savings,pool=pool,remainder=pool%a["days"],cash=cash,reserved=reserve,shortfall=max(0,reserve-cash),daily=pool//a["days"],
                  days=a["days"],allocations=allocations,unassigned=pool-sum(allocations.values()))
        if tool=="save_plan": s["plan"]=dict(plan,created=str(pakistan_today()))
        return plan
    return summary(s)



