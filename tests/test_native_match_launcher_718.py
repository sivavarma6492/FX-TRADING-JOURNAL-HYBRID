"""Unit tests: no live broker, no host installation or credentials."""
import sys, tempfile, unittest, json
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"windows/app/backend"))
import native_workspace as nw
class LauncherTests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.state=Path(self.tmp.name);nw._STATUS.update(state="idle",message="")
 def tearDown(self):
  self.tmp.cleanup();nw._STATUS.update(state="idle",message="")
 def enable(self,payload):
  class ImmediateThread:
   def __init__(self,target,daemon):self.target=target
   def start(self):self.target()
  with patch.object(nw.sys,"platform","win32"),patch.object(nw,"ready",return_value=True),patch.object(nw.threading,"Thread",ImmediateThread),patch.object(nw,"launch",return_value=True) as launch:
   nw.enable(self.state,payload,"http://127.0.1.1:40001/launch/abc")
   return launch.call_args
 def test_no_url_match(self):
  args=self.enable({"purpose":"matchtrader","consent":True,"urls":{}})
  self.assertEqual(args.kwargs["start_view"],"matchtrader")
  self.assertTrue(nw.settings(self.state)["enabled"])
  self.assertEqual(nw.settings(self.state)["urls"],{"mt5":"","matchtrader":""})
 def test_existing_settings_preserved(self):
  nw.save(self.state,nw.normalize({"urls":{"mt5":"https://mt5.example.com/","matchtrader":"https://broker.example.com/trade"},"enabled":True,"preferences":{"sivaaho.appearance":"{\"theme\":\"clean\"}"}}))
  self.enable({"purpose":"matchtrader","urls":{},"preferences":{}})
  self.assertEqual(nw.settings(self.state)["urls"]["mt5"],"https://mt5.example.com/")
  self.assertEqual(nw.settings(self.state)["urls"]["matchtrader"],"https://broker.example.com/trade")
  self.assertIn("clean",nw.settings(self.state)["preferences"]["sivaaho.appearance"])
 def test_news_stays(self):
  self.assertEqual(self.enable({"purpose":"news","urls":{}}).kwargs["start_view"],"forex")
 def test_mt5_requires_url(self):
  with self.assertRaises(ValueError):self.enable({"urls":{}})
 def test_invalid_link(self):
  for url in ["http://example.com","https://localhost/","https://127.0.0.1/","https://broker.example.com/?token=abc","https://broker.example.com/#token","https://user@broker.example.com/"]:
   with self.assertRaises(ValueError):self.enable({"purpose":"matchtrader","urls":{"matchtrader":url}})
 def test_account_launch_link(self):
  self.enable({"purpose":"matchtrader","urls":{"matchtrader":"https://broker.example.com/app/trade"}})
  self.assertEqual(nw.settings(self.state)["urls"]["matchtrader"],"https://broker.example.com/app/trade")
if __name__=="__main__":unittest.main()
