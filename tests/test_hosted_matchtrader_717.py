"""Run against a temporary hosted-style FastAPI app; no external broker is called."""
import os, sys, tempfile, unittest
from pathlib import Path
from cryptography.fernet import Fernet
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"windows/app/backend"))
from fastapi.testclient import TestClient
from app import config, matchtrader_service as svc
from app.providers import credential_manager

class HostedTests(unittest.TestCase):
    def test_auth_and_origin(self):
        import app.main as main
        with tempfile.TemporaryDirectory() as d:
            key=Path(d)/"key";key.write_bytes(Fernet.generate_key())
            env={"SIVAAHO_DATA_DIR":d,"FXJ_CREDENTIAL_KEY_FILE":str(key),"FXJ_PUBLIC_ORIGIN":"https://journal.example.test","FXJ_ADMIN_USER":"fixture-admin","FXJ_ADMIN_PASSWORD":"Isolated-test-passphrase-717","FXJ_CLOUD_WORKER":"0"}
            old=credential_manager.store
            try:
                with patch.dict(os.environ,env),patch.object(config,"HOSTED",True),TestClient(main.app,base_url="https://journal.example.test") as c:
                    self.assertEqual(c.get("/api/matchtrader/status").status_code,401)
                    self.assertEqual(c.post("/api/matchtrader/test",json={"token":"bad","read_only":True}).status_code,401)
                    origin={"Origin":"https://journal.example.test"}
                    bad=c.post("/api/auth/login",json={"username":"fixture-admin","password":"wrong"},headers=origin)
                    self.assertEqual(bad.status_code,401)
                    r=c.post("/api/auth/login",json={"username":"fixture-admin","password":env["FXJ_ADMIN_PASSWORD"]},headers=origin)
                    self.assertEqual(r.status_code,200);self.assertIn("Secure",r.headers["set-cookie"])
                    self.assertEqual(c.get("/api/matchtrader/status").status_code,200)
                    self.assertEqual(c.get("/api/matchtrader/mode").json(),{"hosted":True,"can_manage":True})
                    self.assertEqual(c.post("/api/matchtrader/test",json={"token":"bad","read_only":True},headers={"Origin":"https://evil.example.test"}).status_code,403)
                    with patch.object(svc,"read",return_value={"identity":"fixture","login":"101","broker":"Test","summary":{"balance":1,"equity":1}}):
                        result=c.post("/api/matchtrader/test",json={"token":"fixture","read_only":True},headers=origin)
                        self.assertEqual(result.status_code,200);self.assertNotIn("identity",result.json())
                    self.assertEqual(c.post("/api/trades",json={},headers=origin).status_code,403)
            finally:credential_manager.set_store(old)
if __name__=="__main__":unittest.main()
