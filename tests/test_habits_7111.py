"""Real SQLite and FastAPI request tests; no trading data or broker credentials."""
import os, sqlite3, sys, tempfile, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"windows/app/backend"))
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.routers import habits
from app import config

class HabitsTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.old=os.environ.get("SIVAAHO_DATA_DIR")
        os.environ["SIVAAHO_DATA_DIR"]=self.temp.name
        self.path=config.db_path()
        with sqlite3.connect(self.path) as con:
            con.executescript("""CREATE TABLE app_settings(key VARCHAR(80) PRIMARY KEY,value TEXT NOT NULL,updated_at DATETIME NOT NULL);
              CREATE TABLE trades(id INTEGER PRIMARY KEY,net_pl REAL);
              INSERT INTO trades VALUES(1,32.05);
              INSERT INTO app_settings VALUES('ui.brand','original',CURRENT_TIMESTAMP);""")
        api=FastAPI();api.include_router(habits.router)
        self.client=TestClient(api)
    def tearDown(self):
        self.client.close()
        if self.old is None:os.environ.pop("SIVAAHO_DATA_DIR",None)
        else:os.environ["SIVAAHO_DATA_DIR"]=self.old
        self.temp.cleanup()
    def put(self,day,items,notes=""):
        return self.client.put("/api/habits/"+day,json={"items":items,"notes":notes})
    def test_persistence_streak_history_and_existing_records(self):
        first="2026-12-28";second="2026-12-29";third="2026-12-30"
        r=self.client.get("/api/habits/"+first).json()
        self.assertFalse(r["saved"]);self.assertEqual(r["history"],[])
        items=[{"label":"Follow plan","done":True},{"label":"Read journal","done":True}]
        self.assertEqual(self.put(first,items,"Review").status_code,200)
        new=self.client.get("/api/habits/"+second).json()
        self.assertFalse(new["saved"]);self.assertEqual(new["entry"]["items"],[{"label":i["label"],"done":False} for i in items])
        r=self.put(second,items).json()
        self.assertEqual(r["streak"],2);self.assertEqual(len(r["history"]),2)
        items[1]["done"]=False
        r=self.put(second,items,"Updated").json()
        self.assertEqual(r["streak"],0);self.assertEqual(r["history"][-1]["complete"],1)
        self.assertEqual(self.client.get("/api/habits/"+second).json()["entry"]["notes"],"Updated")
        self.assertFalse(self.client.get("/api/habits/"+third).json()["saved"])
        with sqlite3.connect(self.path) as con:
            self.assertEqual(con.execute("SELECT * FROM trades").fetchall(),[(1,32.05)])
            self.assertEqual(con.execute("SELECT value FROM app_settings WHERE key='ui.brand'").fetchone()[0],"original")
            self.assertEqual(con.execute("SELECT COUNT(*) FROM app_settings WHERE key LIKE 'habits.day.%'").fetchone()[0],2)
    def test_bad_dates_and_payloads(self):
        self.assertEqual(self.client.get("/api/habits/2026-02-31").status_code,422)
        self.assertEqual(self.put("2026-12-29",[]).status_code,422)
        self.assertEqual(self.put("2026-12-29",[{"label":" ","done":True}]).status_code,422)
        self.assertEqual(self.put("2026-12-29",[{"label":"A","done":"false"}]).status_code,422)
        self.assertEqual(self.put("2026-12-29",[{"label":"x","done":False},{"label":"X","done":True}]).status_code,422)
if __name__=="__main__":unittest.main(verbosity=2)
