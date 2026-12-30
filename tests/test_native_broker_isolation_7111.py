"""Universal manager regression guards; no GUI, live broker or Windows C# execution here."""
import hashlib
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]
SOURCE=ROOT/'windows/app/backend/native_shell/JournalHost.cs'
S=SOURCE.read_text()
sys.path.insert(0,str(ROOT/'windows/app/backend'))
import native_workspace as nw

class BrokerIsolationTests(unittest.TestCase):
    def test_platform_paths_and_unique_profiles(self):
        self.assertIn('key=="matchtrader"?"MatchTraderProviders":"MT5Providers",profileKey',S)
        self.assertIn('Id=NewId(),ProfileKey=NewId()',S)
        self.assertIn('profileTabs.TryGetValue(p.Id,out page)',S)
        self.assertIn('new BrokerPage(TabName(p),p.Platform,root,p.ProfileKey,uri)',S)
        self.assertIn('CoreWebView2Environment.CreateAsync(null,profilePath,null)',S)
    def test_multiple_same_origin_profiles_never_auto_select(self):
        self.assertIn('if(matches.Count>1){if(open)ShowManager',S)
        self.assertIn('if(matches.Count==1){if(open)await OpenProfile(matches[0]);return;}',S)
        self.assertIn('!keys.Add(p.Platform+"|"+p.ProfileKey)',S)
    def test_restore_without_opening_hidden_browsers(self):
        build=S.split('BrokerPage BuildProfileTab',1)[1].split('async Task OpenProfile',1)[0]
        self.assertIn('page.Configure(uri)',build)
        self.assertNotIn('EnsureOpened',build)
        self.assertIn('foreach(var entry in registry.Items)if(entry.RestoreTab)BuildProfileTab(entry);',S)
        self.assertIn('if(view!=null&&view.CoreWebView2!=null)return Task.FromResult(0);',S)
    def test_known_provider_route_and_no_automatic_redirect_replay(self):
        self.assertIn('if(SeparateProvider(next)){blocked=true;e.Cancel=true;',S)
        self.assertIn('RouteSeparate(e.Uri,e.IsUserInitiated&&!e.IsRedirected,id)',S)
        self.assertIn('if(SeparateProvider(PublicUri(e.Uri))){e.Handled=true;',S)
        self.assertIn('if(!userInitiated||u==null)return;',S)
    def test_import_and_safety(self):
        self.assertIn('universal-brokers.v1.json',S)
        self.assertIn('matchtrader-favorites.json',S)
        self.assertIn('if(Error!=null)throw new IOException',S)
        self.assertIn('File.Replace(tmp,file,null)',S)
        self.assertIn('p.Platform!="matchtrader"||p.ProfileKey!=Shell.ProfileKey',S)
        self.assertIn('if(original!=null&&OriginOf(new Uri(original.Url))!=OriginOf(u))p.ProfileKey=NewId();',S)
    def test_legacy_frontend_does_not_overwrite_another_profile(self):
        bridge=S.split('async void OnJournalMessage',1)[1].split('internal sealed class BrokerPage',1)[0]
        self.assertIn('await OpenByAddress(platform,u,false);return;',bridge)
        self.assertIn('await OpenByAddress(platform,SavedUri(raw),true);return;',bridge)
        self.assertNotIn('page.Configure(u)',bridge)
    def test_registry_ui_operations_and_no_remote_bridge(self):
        for v in ['Add broker','Edit / rename','Remove shortcut','Link journal account','Close tab','registry.Remove(p.Id)','WebView2']:
            self.assertIn(v,S)
        self.assertIn('web.Settings.IsWebMessageEnabled=false',S)
        self.assertIn('web.Settings.IsPasswordAutosaveEnabled=false',S)
    def test_changed_shell_source_invalidates_cached_host(self):
        with tempfile.TemporaryDirectory() as d:
            state=Path(d)
            folder,_=nw.paths(state);folder.mkdir()
            for name in ('JournalHost.exe','Microsoft.Web.WebView2.Core.dll','Microsoft.Web.WebView2.WinForms.dll','WebView2Loader.dll'):
                (folder/name).touch()
            (folder/'host-source.sha256').write_text('old-source')
            self.assertFalse(nw.ready(state))
            nw.mark_current(folder)
            self.assertTrue(nw.ready(state))
            self.assertEqual((folder/'host-source.sha256').read_text(),hashlib.sha256(SOURCE.read_bytes()).hexdigest())

if __name__=='__main__': unittest.main()
