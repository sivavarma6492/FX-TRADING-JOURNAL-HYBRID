"""Isolated fixtures; no live accounts, scraping, orders or real user data."""
import sys, unittest
from pathlib import Path
from datetime import datetime, timezone, timedelta
from types import SimpleNamespace
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from pydantic import ValidationError
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"windows/app/backend"))
from app import models, provider_rules as p, account_service
from app.database import Base

class ProviderRuleTests(unittest.TestCase):
    def setUp(self):
        self.engine=create_engine("sqlite:///:memory:")
        Base.metadata.create_all(self.engine)
        self.db=Session(self.engine)
        self.a=models.Account(name="fixture FTM Nitro",broker="FTM",server="FTM-Demo",provider="local",platform="MT5",mt5_login=101,identity_key="mt5|ftm-demo|101",currency="USD",starting_balance=5000)
        self.b=models.Account(name="fixture Atlas",broker="Atlas Funded",server="Atlas-Demo",provider="local",platform="MT5",mt5_login=101,identity_key="mt5|atlas-demo|101",currency="USD",starting_balance=5000)
        self.db.add_all([self.a,self.b]);self.db.flush()
        self.profile=models.FundedAccountProfile(account_id=self.a.id,firm_name="FTM",profile_name="1 Step Nitro",account_type="Funded",rules_json='{"maximum_trading_days":9}')
        self.second=models.FundedAccountProfile(account_id=self.b.id,firm_name="Atlas Funded",profile_name="Access",account_type="Funded")
        self.db.add_all([self.profile,self.second]);self.db.commit()
        self.now=datetime(2026,12,20,15,tzinfo=timezone.utc)
        self.start=datetime(2026,12,17,15,tzinfo=timezone.utc)
    def tearDown(self): self.db.close();self.engine.dispose()
    def trade(self,account,at,net):
        self.db.add(models.Trade(account_id=account.id,symbol="XAUUSD",direction="BUY",entry_price=1,exit_price=2,lot_size=.1,entry_time=at-timedelta(minutes=5),exit_time=at,net_pl=net))
        self.db.commit()
    def payload(self,**kw):
        return p.Configure(plan=kw.pop("plan","ftm-nitro"),phase=kw.pop("phase","funded"),allocation=kw.pop("allocation",5000),since=self.start,confirmed=True,**kw)
    def test_profile_mapping_and_data_isolation(self):
        mon=p.monitor(self.db,self.profile,{})
        self.assertEqual(mon["suggested_plan"],"ftm-nitro");self.assertFalse(mon["active"])
        self.assertEqual(p.monitor(self.db,self.second,{})["suggested_plan"],"atlas-access")
        p.configure(self.db,self.a,self.profile,self.payload())
        self.trade(self.a,self.start+timedelta(hours=2),100)
        self.trade(self.a,self.start+timedelta(days=1,hours=2),-50)
        self.trade(self.b,self.start+timedelta(hours=2),9999)
        mon=p.monitor(self.db,self.profile,{"balance_source":"journal"})
        self.assertEqual(mon["analysis"]["cycle_profit"],50)
        self.assertEqual(mon["analysis"]["best_day_share"],200)
        self.assertEqual(mon["analysis"]["qualifying_days"],1)
        self.assertEqual(mon["analysis"]["daily_allowance"],200)
        self.assertEqual(mon["analysis"]["overall_allowance"],300)
        self.assertIsNone(mon["analysis"]["static_remaining"])
        self.assertIsNone(mon["analysis"]["daily_remaining"])
        self.assertEqual(mon["analysis"]["official_status"],"Not available")
        self.assertEqual(self.profile.rules_json,'{"maximum_trading_days":9}')
        self.assertFalse(p.monitor(self.db,self.second,{})["active"])
        self.a.server="Changed-server";self.db.commit()
        self.assertFalse(p.monitor(self.db,self.profile,{})["active"])
    def test_static_floor_recent_vs_saved(self):
        p.configure(self.db,self.a,self.profile,self.payload(plan="ftm-plus",phase="phase1"))
        s={"current_balance":4900,"current_equity":4700,"balance_status":"recent","balance_source":"mt5"}
        mon=p.monitor(self.db,self.profile,s)
        self.assertEqual(mon["analysis"]["static_floor"],4500)
        self.assertEqual(mon["analysis"]["static_remaining"],200)
        s["balance_status"]="saved"
        self.assertIsNone(p.monitor(self.db,self.profile,s)["analysis"]["static_remaining"])
    def test_validation_and_exception(self):
        with self.assertRaises(ValueError):p.configure(self.db,self.a,self.profile,self.payload(plan="atlas-access"))
        with self.assertRaises(ValueError):p.configure(self.db,self.a,self.profile,self.payload(allocation=300000))
        p.configure(self.db,self.a,self.profile,self.payload(allocation=300000,phase="phase1"))
        self.assertEqual(p.monitor(self.db,self.profile,{})["rules"]["daily_pct"],3)
        with self.assertRaises(ValidationError):p.Rules(daily_pct=float("nan"))
        self.assertIsNone(account_service.detect_firm("NotFTM","Other"))
    def test_custom_unknown_and_dst(self):
        custom=p.RuleFile(provider="Example Firm",program="Authorized example",phase="phase1",source_url="https://example.com/rules",source_date="2026-12-01",rules={"daily_pct":3,"daily_basis":"reset_balance","overall_pct":10,"drawdown":"static","reset_zone":"UTC"})
        p.configure(self.db,self.b,self.second,self.payload(plan="custom",phase="phase1",custom=custom))
        m=p.monitor(self.db,self.second,{})
        self.assertEqual(m["firm"],"Example Firm");self.assertIsNone(m["analysis"]["daily_allowance"]);self.assertEqual(m["analysis"]["static_floor"],4500)
        with self.assertRaises(ValidationError):
            p.RuleFile(**{**custom.model_dump(),"source_url":"https://example.com/rules?token=secret"})
        z=p.ZoneInfo("America/New_York")
        self.assertEqual(str(p.trading_day(datetime(2026,7,1,21,0,tzinfo=timezone.utc),z,17)),"2026-07-01")
        self.assertEqual(str(p.trading_day(datetime(2026,7,1,20,59,tzinfo=timezone.utc),z,17)),"2026-06-30")
        self.assertEqual(str(p.trading_day(datetime(2026,12,1,21,59,tzinfo=timezone.utc),z,17)),"2026-11-30")
    def test_catalog(self):
        self.assertEqual(len(set(v["firm"] for v in p.CATALOG.values())),6)
        self.assertGreaterEqual(len(p.CATALOG),14)
        self.assertEqual(p.CATALOG["atlas-access"]["phases"]["funded"]["drawdown"],"trailing_equity")
        self.assertEqual(p.CATALOG["alpha-pro8"]["phases"]["phase1"]["daily_basis"],"reset_balance")
if __name__=="__main__":unittest.main()
