"""Regression guards for native host source: no claim of Windows runtime execution."""
import unittest
from pathlib import Path
S=(Path(__file__).resolve().parents[1]/"windows/app/backend/native_shell/JournalHost.cs").read_text()
class NativeSourceGuards(unittest.TestCase):
    def test_layout_has_reserved_rows(self):
        for value in ("layout.Controls.Add(top,0,0)", "layout.Controls.Add(choices,0,1)", "layout.Controls.Add(body,0,2)", "layout.Controls.Add(status,0,3)", "new RowStyle(SizeType.Percent,100)"):
            self.assertIn(value,S)
        self.assertNotIn("choices.BringToFront()",S)
    def test_callbacks_do_not_show_modal_ui(self):
        nav=S.split("web.NavigationStarting+=delegate(object sender",1)[1].split("web.NewWindowRequested",1)[0]
        self.assertNotIn("MessageBox.Show",nav)
        self.assertIn("e.Cancel=true",nav)
        self.assertIn("RequestOriginApproval",nav)
        self.assertNotIn("web.Navigate",nav)
        self.assertIn("await Task.Yield();if(closing)return;",S)
    def test_popup_is_same_environment_and_has_no_bridge(self):
        popup=S.split("void BeginPopup(",1)[1].split("async Task Initialize",1)[0]
        for value in ("e.GetDeferral()", "Post(async delegate", "popup.Show(FindForm())", "child.EnsureCoreWebView2Async(environment)", "e.NewWindow=child.CoreWebView2", "deferral.Complete()"):
            self.assertIn(value,popup)
        self.assertNotIn("ShowDialog(",popup)
        self.assertNotIn("web.Navigate(",popup)
        self.assertIn("web.Settings.IsWebMessageEnabled=false",S)
        self.assertIn("web.Settings.AreHostObjectsAllowed=false",S)
    def test_close_and_recovery_do_not_close_journal(self):
        close=S.split("web.WindowCloseRequested+=delegate",1)[1].split("web.SourceChanged",1)[0]
        self.assertIn("if(popup==null)",close)
        self.assertIn("popup.Close()",close)
        self.assertNotIn("FindForm().Close()",close)
        self.assertIn("recoveryRequired=true",S)
        self.assertIn("RemoveView();recoveryRequired=false",S)
    def test_no_secret_logging_and_explicit_approval(self):
        diag=S.split("internal static void Log",1)[1].split("[STAThread]",1)[0]
        self.assertNotIn("error.Message",diag)
        self.assertNotIn("error.ToString()",diag)
        self.assertIn("approvedOrigins.Contains(Origin(next))",S)
        self.assertIn("No native action from malformed messages",S)
        self.assertIn("Retry sign-in or the original link (no request was replayed)",S)
if __name__=="__main__":unittest.main()
