"""Isolated fixtures only: summary and optional-data failures, with no real trading account."""
from test_matchtrader_717 import MatchTests, TOKEN, fixture
from app import matchtrader_service as svc, models, snapshot_service
from sqlalchemy import select, func
from unittest.mock import patch
import httpx

class PartialTests(MatchTests):
    def partial(self, path, code=403, payload=None, seen=None):
        base=fixture()
        def respond(req):
            if seen is not None: seen.append(req.url.path)
            if req.url.path==path:
                return httpx.Response(code,json=payload if payload is not None else {},headers={"Retry-After":"120"})
            return base.handle_request(req)
        return svc.read(TOKEN,30,transport=httpx.MockTransport(respond))
    def test_summary_saved_when_history_denied(self):
        data=self.partial("/v1/closed-positions")
        self.assertIsNone(data["closed"])
        self.assertIn("history",data["section_errors"])
        with patch.object(svc,"read",return_value=data): self.assertEqual(svc.connect(self.db,TOKEN,30),0)
        a=self.db.scalar(select(models.Account))
        self.assertIsNone(a.sync_checkpoint)
        self.assertEqual(snapshot_service.for_account(self.db,a)["balance"],5008)
        self.assertEqual(snapshot_service.for_account(self.db,a)["equity"],5010)
        self.assertTrue(snapshot_service.for_account(self.db,a)["history_incomplete"])
        self.assertEqual(svc.apply(self.db,a,self.read()),1)
        self.assertEqual(svc.apply(self.db,a,self.read()),0)
        self.assertEqual(snapshot_service.for_account(self.db,a)["balance"],5008)
        self.assertFalse(snapshot_service.for_account(self.db,a)["history_incomplete"])
    def test_denied_positions_are_unknown_and_history_preserved(self):
        a,n,data=self.connect()
        checkpoint=a.sync_checkpoint
        later=self.partial("/v1/positions")
        self.assertIsNone(later["positions"])
        self.assertEqual(svc.apply(self.db,a,later),0)
        self.assertIsNone(svc.meta(a)["positions"])
        self.assertEqual(self.db.scalar(select(func.count()).select_from(models.Trade)),1)
        self.assertGreaterEqual(svc.utc(a.sync_checkpoint),svc.utc(checkpoint))
    def test_optional_rate_limit_stops_further_calls(self):
        seen=[]
        data=self.partial("/v1/positions",429,seen=seen)
        self.assertEqual(seen[-1],"/v1/positions")
        self.assertEqual(data["retry_after"],120)
        self.assertEqual(data["summary"]["balance"],5008)
        self.assertIsNone(data["closed"])
    def test_nullable_platform_url(self):
        d=self.partial("/v1/platform-details",200,{"brokerName":"Test broker","platformUrl":None})
        self.assertEqual(d["server"],"")
        with patch.object(svc,"read",return_value=d): self.assertEqual(svc.connect(self.db,TOKEN,30),1)
        a=self.db.scalar(select(models.Account))
        self.assertEqual(a.broker,"Test broker")
        self.assertEqual(snapshot_service.for_account(self.db,a)["balance"],5008)
    def test_nullable_optional_summary(self):
        d=self.partial("/v1/account-summary",200,{"balance":5008,"equity":5010,"profit":None})
        self.assertIsNone(d["summary"]["profit"])
        self.assertIsNone(d["summary"]["freeFunds"])
        with patch.object(svc,"read",return_value=d): svc.connect(self.db,TOKEN,30)
        a=self.db.scalar(select(models.Account))
        self.assertIsNone(snapshot_service.for_account(self.db,a)["available_margin"])
