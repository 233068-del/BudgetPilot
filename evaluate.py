"""Optional live evaluation. Sends fictional data to Gemini."""
import agent,ledger
cases=[
("Add 250 for breakfast","add_expense"),
("Add 600 for lunch and 300 for transport then show balance","add_expense add_expense get_balance"),
("How much remains?","get_balance"),
("List my expenses","get_expenses"),
("Create a Food budget of 3000","set_budget"),
("Set allowance to 12000","set_budget"),
("Set savings goal to 2000","set_budget"),
("What if I spend 2000 on headphones?","what_if"),
("Reduce food spending by 20 percent hypothetically","reduce_spending"),
("I have 5000 for 12 days, no extra essentials. Make a survival plan","survival"),
("Show alerts","get_balance"),
("Add lunch","clarify"),
("Delete expense ID 1","delete_expense"),
("Set upcoming commitments to 1200","set_budget"),
("I spent 1500 shopping yesterday, record it","add_expense")]
if __name__=="__main__":
    for prompt,want in cases:
        s=ledger.fresh(True)
        try:
            calls=agent.choose(prompt,s)
            agent.execute(s,calls)
            got=" ".join(n for n,a in calls)
        except ValueError as e:
            got="clarify" if str(e).startswith("Please repeat") else "failed"
        print("PASS" if got in (want,want+" get_balance") else "CHECK",prompt,got,flush=True)

