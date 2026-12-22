import os,unittest,tempfile,uuid,sqlite3
from unittest.mock import patch
import app,ledger,agent
from safeguards import pakistan_today
from datetime import date

expense=dict(name="Tea",amount="2.05",category="Food",date=str(pakistan_today()))
class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        old=ledger.DATABASE_NAME
        self.addCleanup(setattr,ledger,"DATABASE_NAME",old)
        ledger.DATABASE_NAME=self.tmp.name+"/test.db"
        ledger.create_database()
        self.c=app.app.test_client()
        self.d=self.post("demo")
    def post(self,op,**kw):
        return self.c.post("/api",json={"op":op,"token":str(uuid.uuid4()),"version":0,**kw},headers={"X-Pilot":"1"}).get_json()
    def stage(self):
        return self.post("manual",tool="add_expense",args=expense)["token"]
    def test_balance(self):
        t=self.d["summary"]
        self.assertEqual([t["spent"],t["remaining"],t["balance"],t["free"],t["daily"]],[915000,1585000,1485000,965000,965000//t["days"]])
    def test_write(self):
        r=self.post("approve",token=self.stage())
        self.assertEqual(r["summary"]["balance"],1484795)
    def test_edit_delete(self):
        s=self.d["state"]
        ledger.apply(s,"update_expense",dict(expense,id=1))
        self.assertEqual(s["expenses"][0]["amount"],205)
        ledger.apply(s,"delete_expense",dict(id=1))
        self.assertEqual(len(s["expenses"]),6)
    def test_invalid(self):
        for args in [dict(amount=-1),dict(amount="1.001"),dict(date="bad"),dict(category="x")]:
            self.assertIn("error",self.post("manual",tool="add_expense",args={**expense,**args}))
    def test_reject(self):
        token=self.stage()
        self.post("reject",token=token)
        self.assertIn("error",self.post("approve",token=token))
        self.assertEqual(self.post("state")["state"],self.d["state"])
    def test_duplicate(self):
        token=self.stage()
        self.post("approve",token=token)
        self.assertIn("error",self.post("approve",token=token))
        self.assertEqual(self.post("state")["version"],1)
    def test_isolation(self):
        token=self.stage()
        self.post("demo")
        self.assertIn("error",self.post("approve",token=token))
    def test_what_if(self):
        r=self.post("manual",tool="what_if",args={"amount":2000})
        self.assertEqual(r["trace"][0]["result"]["after"],765000)
        self.assertEqual(self.post("state")["state"],self.d["state"])
    def test_cut(self):
        self.assertEqual(ledger.apply(self.d["state"],"reduce_spending",dict(category="Food",percent=20))["change"],107000)
    def test_survival(self):
        p=ledger.apply(self.d["state"],"survival",dict(cash=5000,days=12,extra_essentials=0))
        self.assertEqual((p["shortfall"],p["daily"]),(20000,0))
    def test_model_failure(self):
        with patch.dict(os.environ,GEMINI_API_KEY="bad"),patch("agent.genai.Client",side_effect=RuntimeError):
            self.assertIn("error",self.post("agent",prompt="test"))
    def test_missing(self):
        with patch.dict(os.environ,GEMINI_API_KEY=""):
            self.assertIn("error",self.post("agent",prompt="test"))
    def test_db_failure(self):
        with patch("app.get_connection",side_effect=sqlite3.OperationalError):
            self.assertIn("error",self.post("state"))
    def test_ambiguous(self):
        from types import SimpleNamespace as Obj
        result=Obj(function_calls=[Obj(name="clarify",args=dict(field="amount"))])
        with patch.dict(os.environ,GEMINI_API_KEY="test"),patch("agent.genai.Client") as c:
            c.return_value.__enter__.return_value.models.generate_content.return_value=result
            self.assertIn("amount",self.post("agent",prompt="add lunch")["error"])
            self.assertIn("error",self.post("agent",prompt=" ") )
    def test_multi(self):
        with patch("app.choose",return_value=[["add_expense",expense],["add_expense",dict(expense,name="Bus")],["get_balance",{}]]):
            r=self.post("agent",prompt="add 2.05 for tea and 2.05 for bus")
            self.assertEqual(r["status"],"pending")
            self.assertEqual(self.post("approve",token=r["token"])["summary"]["balance"],1484590)
    def test_atomic(self):
        with patch("app.choose",return_value=[["add_expense",expense],["delete_expense",{"id":9000}]]):
            self.assertIn("error",self.post("agent",prompt="add 2.05 for tea then delete ID 9000"))
            self.assertEqual(self.post("state")["state"],self.d["state"])

    def test_import(self):
        import import_spendwise,legacy_db
        path=self.tmp.name+"/legacy.db"
        with patch.object(legacy_db,"DATABASE_NAME",path):
            legacy_db.create_database()
            legacy_db.add_expense("Tea",2.05,"Food",str(pakistan_today()),"test")
            self.assertEqual(import_spendwise.convert(path)["expenses"][0]["amount"],205)

    def test_audio_session(self):
        response=app.app.test_client().post("/transcribe",data=b"test",content_type="audio/webm",headers={"X-Pilot":"1"})
        self.assertEqual(response.status_code,403)
    def test_audio_preview_only(self):
        with patch("agent.transcribe_audio",return_value="Add 250 for breakfast"):
            r=self.c.post("/transcribe",data=b"test",content_type="audio/webm",headers={"X-Pilot":"1"})
            self.assertEqual(r.json["text"],"Add 250 for breakfast")
            self.assertEqual(self.post("state")["state"],self.d["state"])
    def test_audio_error(self):
        with patch("agent.transcribe_audio",side_effect=RuntimeError):
            r=self.c.post("/transcribe",data=b"test",content_type="audio/webm",headers={"X-Pilot":"1"})
            self.assertEqual(r.status_code,502)
    def test_stale(self):
        first,second=self.stage(),self.stage()
        self.post("approve",token=first)
        self.assertIn("error",self.post("approve",token=second,version=1))
