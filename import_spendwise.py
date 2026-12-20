"""Copy a trusted, local v1 SpendWise database to a NEW BudgetPilot account."""
import sys,getpass,json
from pathlib import Path
from werkzeug.security import generate_password_hash
import legacy_db,ledger

def convert(path):
    legacy_db.DATABASE_NAME=str(Path(path).resolve(strict=True))
    state=ledger.fresh()
    for row in reversed(legacy_db.get_expenses()):
        category=row["category"]
        if category not in ledger.Category.__args__: category="Other"
        ledger.apply(state,"add_expense",dict(name=row["name"],category=category,
            amount=str(row["amount"]),date=row["date"]))
        state["expenses"][-1]["description"]=row["description"]
    return state

if __name__=="__main__":
    state=convert(sys.argv[1])
    login=input("New login: ").strip().lower()
    password=getpass.getpass("New password: ")
    if not 2<=len(login)<=60 or login.startswith("@") or len(password)<10: sys.exit("Invalid login or short password")
    ledger.create_database()
    with ledger.get_connection() as db:
        db.execute("INSERT INTO accounts(login,password,state) VALUES(?,?,?)",
            (login,generate_password_hash(password),json.dumps(state)))
    print("Imported",len(state["expenses"]),"expenses. Set currency and budgets in the application.")

