"""Isolated automated tests only. All provider responses are fabricated test fixtures.
No access to user data, live markets, real tokens or real accounts.
"""
import unittest
from unittest.mock import patch
import sys, os, tempfile, json, sqlite3
from pathlib import Path
from datetime import datetime, timezone, timedelta
import httpx
from sqlalchemy import create_engine, select, func
from sqlalchemy.orm import Session
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"windows/app/backend"))
from app import models, matchtrader_service as svc, matchtrader_statement as stmt, matchtrader_risk as risk, database
from app.providers import credential_manager as creds
from app.providers.hosted_store import HostedStore
from app.migrations_runner import run_migrations,current_revision
from cryptography.fernet import Fernet

TOKEN="eyJfixture123.eyJfixture456.fixture789"
class Vault:
    def __init__(self):self.values={}
    def available(self):return True
    def get(self,k):return self.values.get(k)
    def set(self,k,v):self.values[k]=v
    def delete(self,k):self.values.pop(k,None)

def fixture(login="101", broker="Test broker",suffix="a", status=None, seen=None):
    now=int(datetime.now(timezone.utc).timestamp()*1000)-60_000
    trade={"uid":"partial-1","id":"position-1","symbol":"EURUSD","side":"BUY","volume":.1,"openTime":now-30_000,"closeTime":now,"openPrice":1.1,"closePrice":1.101,"currentPrice":1.101,"netProfit":8,"profit":10,"commission":-2,"swap":0,"slPrice":1.09,"tpPrice":1.11}
    response={
        "/v1/account":{"login":login,"currency":"USD","createTime":1700000000000,"accountType":"DEMO","leverage":100,"accessRight":"FULL"},
        "/v1/platform-details":{"platformUrl":f"https://{suffix}.example.test/","brokerName":broker},
        "/v1/account-summary":{"balance":5008,"equity":5010,"profit":2,"margin":20,"freeFunds":4990},
        "/v1/positions":{"positions":[trade]},
        "/v1/closed-positions":{"closedPositions":[trade]},
        "/v1/pending-orders":{"pendingOrders":[{"id":"pending-1","symbol":"EURUSD","side":"BUY","volume":.1}]},
        "/v1/symbols":{"symbols":[{"symbol":"EURUSD","quoteCurrency":"USD","type":"FOREX","contractSize":100000}]},
        "/v1/ledgers":{"ledgers":[{"id":"cash-1","type":"DEPOSIT","amount":5000,"timestamp":now}]},
    }
    def handle(r):
        assert r.method=="GET" and r.url.host=="trader-api.match-trader.com"
        assert r.headers["authorization"]=="Bearer "+TOKEN
        if seen is not None:seen.append(r.url.path)
        if status: return httpx.Response(status,headers={"Retry-After":"120"})
        return httpx.Response(200,json=response[r.url.path])
    return httpx.MockTransport(handle)

class MatchTests(unittest.TestCase):
    def setUp(self):
        self.engine=create_engine("sqlite:///:memory:");database.Base.metadata.create_all(self.engine)
        self.db=Session(self.engine,expire_on_commit=False,autoflush=False);self.old=creds.store;creds.set_store(Vault())
    def tearDown(self):
        self.db.close();self.engine.dispose();creds.set_store(self.old)
    def read(self,**kw):return svc.read(TOKEN,30,transport=fixture(**kw))
    def connect(self,**kw):
        data=self.read(**kw)
        with patch.object(svc,"read",return_value=data): count=svc.connect(self.db,TOKEN,30)
        account=self.db.scalar(select(models.Account).where(models.Account.identity_key==data["identity"]))
        return account,count,data
    def test_test_only_without_history(self):
        seen=[]
        d=svc.read(TOKEN,30,test_only=True,transport=fixture(seen=seen))
        self.assertEqual(d["login"],"101")
        self.assertEqual(len(seen),3)
        self.assertEqual(self.db.scalar(select(func.count()).select_from(models.Account)),0)
        self.assertFalse(creds.store.values)
    def test_duplicate_and_two_brokers_same_login(self):
        a,n,data=self.connect();self.assertEqual(n,1)
        self.assertEqual(svc.apply(self.db,a,data),0)
        b,n,_=self.connect(broker="Other",suffix="b")
        self.assertNotEqual(a.id,b.id);self.assertEqual(n,1)
        self.assertEqual(self.db.scalar(select(func.count()).select_from(models.Trade)),2)
        self.assertEqual(self.db.scalar(select(func.count()).select_from(models.ProviderLedger)),2)
        self.assertEqual(a.provider,"matchtrader")
        self.assertNotIn(TOKEN,a.provider_meta)
    def test_reconnect_identity_and_disconnect(self):
        a,_,_=self.connect()
        with patch.object(svc,"read",return_value=self.read(broker="wrong",suffix="b")):
            with self.assertRaises(svc.Error):svc.connect(self.db,TOKEN,30,account_id=a.id)
        self.assertEqual(len(creds.store.values),1)
        svc.disconnect(self.db,a.id)
        self.assertFalse(creds.store.values)
        self.assertEqual(self.db.scalar(select(func.count()).select_from(models.Trade)),1)
        with self.assertRaises(svc.Error):svc.sync(self.db,a.id)
    def test_expired_and_permission(self):
        for status,code in ((401,"auth"),(403,"permission"),(429,"temporary"),(503,"temporary")):
            with self.assertRaises(svc.Error) as ctx:svc.read(TOKEN,30,transport=fixture(status=status))
            self.assertEqual(ctx.exception.code,code)
            if status==429:self.assertEqual(ctx.exception.retry_after,120)
    def test_retry_and_checkpoint(self):
        a,_,data=self.connect();old=a.sync_checkpoint
        with patch.object(svc,"read",side_effect=svc.Error("Offline","temporary",200)):
            with self.assertRaises(svc.Error):svc.sync(self.db,a.id)
        self.assertEqual(a.connection_status,"retrying");self.assertEqual(a.sync_checkpoint,old)
        self.assertGreater(svc.meta(a)["retry_at"],datetime.now(timezone.utc).timestamp()+190)
        m=svc.meta(a);m["retry_at"]=0;a.provider_meta=json.dumps(m);self.db.commit()
        with patch.object(svc,"read",return_value=data):svc.sync(self.db,a.id)
        self.assertEqual(a.connection_status,"connected")
        with patch.object(svc,"read",side_effect=svc.Error("Expired","auth")):
            with self.assertRaises(svc.Error):svc.sync(self.db,a.id)
        self.assertEqual(a.connection_status,"auth_required")
    def test_risk_unknown_and_threshold(self):
        a,_,data=self.connect()
        self.db.add(models.AppSetting(key=f"risk.{a.id}.max_open_positions",value="1"))
        self.db.commit();svc.apply(self.db,a,data)
        r=risk.report(self.db,a)
        self.assertTrue(r["fresh"]);self.assertAlmostEqual(r["risk_amount"],100,places=2)
        self.assertEqual(self.db.scalar(select(func.count()).select_from(models.Notification)),1)
        svc.apply(self.db,a,data)
        self.assertEqual(self.db.scalar(select(func.count()).select_from(models.Notification)),1)
        data["symbols"]=None; svc.apply(self.db,a,data)
        self.assertIsNone(risk.report(self.db,a)["risk_amount"])
    def test_statement_preview_duplicate_andConflict(self):
        body={"name":"Statement account","broker":"Test statement","login":"101","currency":"USD","starting_balance":5000,"confirm":True,"csv":",".join(stmt.REQUIRED)+"\nID-1,EURUSD,BUY,0.1,1.1,1.101,2026-12-20T10:00:00Z,2026-12-20T10:10:00Z,8,-2,0\n"}
        self.assertEqual(stmt.run(self.db,body,True)["imported"],1)
        self.assertEqual(self.db.scalar(select(func.count()).select_from(models.Account)),0)
        self.assertEqual(stmt.run(self.db,body)["imported"],1)
        self.assertEqual(stmt.run(self.db,body)["duplicate"],1)
        with self.assertRaises(svc.Error):stmt.run(self.db,{**body,"csv":body["csv"].replace(",8,-2,",",9,-2,")})
        self.assertEqual(self.db.scalar(select(func.count()).select_from(models.Trade)),1)
        self.assertEqual(self.db.scalar(select(models.Account)).connection_status,"statement_only")
    def test_migration_preserves_legacy_trade(self):
        from app.migrations_runner import _config
        from alembic import command
        with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,{"SIVAAHO_DATA_DIR":d}):
            command.upgrade(_config(),"0010")
            path=Path(d)/"sivaaho.db"
            with sqlite3.connect(path) as c:
                c.execute("INSERT INTO accounts (name,broker,platform,account_type,currency,starting_balance,is_active,created_at,server,auto_created,balance_calibrated,provider,connection_status,sync_failures,archived) VALUES ('migration fixture','Test','MT5','Demo','USD',5000,1,'2026-01-01','','0','0','manual','unknown',0,0)")
                aid=c.execute("SELECT id FROM accounts WHERE name='migration fixture'").fetchone()[0]
                c.execute("INSERT INTO trades (account_id,source,symbol,direction,entry_price,lot_size,entry_time,commission,swap,created_at,updated_at) VALUES (?,'manual','EURUSD','BUY',1.1,0.1,'2026-01-01',0,0,'2026-01-01','2026-01-01')",(aid,))
            run_migrations()
            self.assertEqual(current_revision(),"0011")
            with sqlite3.connect(path) as c:self.assertEqual(c.execute("SELECT count(*) FROM trades WHERE account_id=?",(aid,)).fetchone()[0],1)
            command.downgrade(_config(),"0010")
            with sqlite3.connect(path) as c:self.assertEqual(c.execute("SELECT count(*) FROM trades WHERE account_id=?",(aid,)).fetchone()[0],1)
    def test_host_vault_encrypted_and_deletion(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/"key";path.write_bytes(Fernet.generate_key())
            with patch.dict(os.environ,{"SIVAAHO_DATA_DIR":d,"FXJ_CREDENTIAL_KEY_FILE":str(path)}):
                v=HostedStore();v.set("fixture",TOKEN)
                self.assertNotIn(TOKEN.encode(),v.path("fixture").read_bytes());self.assertEqual(v.get("fixture"),TOKEN)
                self.assertEqual(HostedStore().get("fixture"),TOKEN)
                v.delete("fixture");self.assertIsNone(v.get("fixture"))
if __name__=="__main__":unittest.main()
