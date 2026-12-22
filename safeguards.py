"""Checks based only on the student's message, never on model-supplied context."""
import re
from decimal import Decimal
from collections import Counter
from datetime import datetime,timedelta,timezone

PKT=timezone(timedelta(hours=5),"PKT")
def pakistan_today(now=None):
    return (now or datetime.now(timezone.utc)).astimezone(PKT).date()

NUMBER=r"(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{1,2})?"
MISSING="Please repeat the request with an explicit amount in digits for each expense, for example: Add 250 for lunch."
def amounts(text):
    clean=re.sub(r"\b\d{1,4}[-/.:]\d{1,2}[-/]\d{1,4}\b|\b\d{1,2}:\d{2}\b|(?:\bid\s*[:#]?|#)\s*\d+"," ",text,flags=re.I)
    clean=re.sub(r"\b(?:rs\.?|pkr)\s*"," ",clean,flags=re.I)
    return Counter(Decimal(n.replace(",","")) for n in re.findall(
        rf"(?<![\w.#-])({NUMBER})(?!\w|[.,]\d|\s*(?:%|days?\b|weeks?\b|months?\b|people\b|items?\b))",clean,re.I))

def check_input(text):
    if re.match(r"^(?:budgetpilot[ ,]+)?(?:please )?(?:add|log|record|enter|i spent)\b",text,re.I) and not amounts(text):
        raise ValueError(MISSING)

def validate(text,calls,state):
    available=amounts(text)
    for name,a in calls:
        if name not in ("add_expense","update_expense","set_budget"):continue
        if "amount" not in a:raise ValueError(MISSING)
        value=Decimal(str(a["amount"]))
        if name=="update_expense" and any(e["id"]==a.get("id") and e["amount"]==value*100 for e in state["expenses"]):
            continue
        if available[value]<1:raise ValueError(MISSING)
        available[value]-=1
        if name=="add_expense" and not re.search(r"\d{1,4}[-/]\d|\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|ago|last|on|tomorrow|next)\b",text,re.I):
            offset=int(bool(re.search(r"\byesterday\b",text,re.I)))
            a["date"]=str(pakistan_today()-timedelta(days=offset))
    return calls

