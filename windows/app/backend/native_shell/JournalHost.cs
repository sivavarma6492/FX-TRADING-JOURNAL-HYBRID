// Native Windows host. The two trading pages are top-level WebView2 controls, NOT iframes.
// The journal is a different control and profile. Only its trusted origin has a message bridge.
using System;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using System.Drawing;
using System.Collections.Generic;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Threading;
using System.Threading.Tasks;
using System.Web.Script.Serialization;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

internal static class Program {
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] static extern IntPtr FindWindow(string cls,string title);
    [DllImport("user32.dll")] static extern bool ShowWindow(IntPtr hwnd,int cmd);
    [DllImport("user32.dll")] static extern bool SetForegroundWindow(IntPtr hwnd);
    [DllImport("user32.dll")] static extern bool SetProcessDPIAware();
    internal const string Title="SAAHO - FX Trading Journal";
    internal static readonly JavaScriptSerializer Json=new JavaScriptSerializer { MaxJsonLength=8500000 };
    // Keep diagnostics deliberately free of URLs, cookies, credentials and exception messages.
    internal static void Log(string stage,Exception error=null) {
        try {
            string dir=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"FXJournalWeb");
            Directory.CreateDirectory(dir);
            string file=Path.Combine(dir,"native-host.log");
            if(File.Exists(file)&&new FileInfo(file).Length>512000)File.WriteAllText(file,"");
            File.AppendAllText(file,DateTime.UtcNow.ToString("o")+" "+stage+
                (error==null?"":" "+error.GetType().Name+" HRESULT="+error.HResult.ToString("X8"))+Environment.NewLine);
        } catch {}
    }
    [STAThread] static void Main(string[] args) {
        if(args.Length!=1)return;
        LaunchConfig config=null;
        try { config=Json.Deserialize<LaunchConfig>(File.ReadAllText(args[0])); } catch { return; }
        finally { try { File.Delete(args[0]); } catch {} }
        if(config==null || !Shell.ValidJournal(config.launch_url))return;
        bool first;
        using(var mutex=new Mutex(true,@"Local\FXJournalNative711",out first)){
            if(!first){IntPtr h=FindWindow(null,Title);if(h!=IntPtr.Zero){ShowWindow(h,9);SetForegroundWindow(h);}return;}
            SetProcessDPIAware();
            Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);
            Application.SetUnhandledExceptionMode(UnhandledExceptionMode.CatchException);
            Application.ThreadException+=delegate(object sender,ThreadExceptionEventArgs e){Log("ui-exception",e.Exception);};
            AppDomain.CurrentDomain.UnhandledException+=delegate(object sender,UnhandledExceptionEventArgs e){Log("fatal-exception",e.ExceptionObject as Exception);};
            Log("host-start");
            try{Application.Run(new Shell(config));}catch(Exception e){Log("host-exit",e);}
            Log("host-stop");
        }
    }
}
internal sealed class LaunchConfig {
    public string launch_url {get;set;}
    public string platform {get;set;}
    public string start_view {get;set;}
    public Dictionary<string,string> urls {get;set;}
    public Dictionary<string,string> preferences {get;set;}
}
internal sealed class Shell : Form {
    internal const string MatchHome="https://match-trader.com/brokers/";
    internal const string MatchDemo="https://demo.match-trader.com/app/trade";
    internal const string FtmSite="https://platform.fundedtradermarkets.com/";
    internal const string FundingPipsSite="https://mtr-platform.fundingpips.com/";
    static string OriginOf(Uri u){return u.GetLeftPart(UriPartial.Authority);}
    static string ProfileKey(Uri u){
        using(var sha=SHA256.Create())return BitConverter.ToString(sha.ComputeHash(Encoding.UTF8.GetBytes(OriginOf(u)))).Replace("-","").ToLowerInvariant();
    }
    static string ProviderName(Uri u){
        string origin=OriginOf(u);
        if(origin==OriginOf(new Uri(FtmSite)))return "FTM";
        if(origin==OriginOf(new Uri(FundingPipsSite)))return "FundingPips";
        if(origin==OriginOf(new Uri(MatchDemo)))return "Match-Trader demo";
        return u.Host.Length>80?u.Host.Substring(0,80):u.Host;
    }
    readonly LaunchConfig cfg;
    readonly string journalOrigin, root;
    readonly TabControl tabs=new TabControl();
    readonly TabPage journal=new TabPage("Journal");
    readonly Dictionary<string,BrokerPage> brokers=new Dictionary<string,BrokerPage>();
    readonly TabPage manager=new TabPage("Brokers");
    readonly ListView profileList=new ListView{Dock=DockStyle.Fill,View=View.Details,FullRowSelect=true,MultiSelect=false,HideSelection=false};
    readonly ComboBox platformFilter=new ComboBox{DropDownStyle=ComboBoxStyle.DropDownList,Width=155};
    readonly TextBox profileSearch=new TextBox{Width=220};
    readonly Label managerStatus=new Label{Dock=DockStyle.Fill,AutoEllipsis=true,TextAlign=ContentAlignment.MiddleLeft};
    readonly Dictionary<string,BrokerPage> profileTabs=new Dictionary<string,BrokerPage>(StringComparer.Ordinal);
    BrokerRegistry registry;
    Uri savedMatchAddress,savedMt5Address;

    static string PlatformName(string platform){return platform=="mt5"?"MetaTrader 5":"Match-Trader";}
    static string TabName(BrokerProfile entry){return entry.Name+" · "+(entry.Platform=="mt5"?"MT5":"Match");}
    static bool PlatformValid(string platform){return platform=="mt5"||platform=="matchtrader";}
    static string NewId(){return Guid.NewGuid().ToString("N");}
    static string NormalName(string value){
        if(value==null)return null;value=value.Trim();
        if(value.Length==0||value.Length>80)return null;
        foreach(char c in value)if(Char.IsControl(c))return null;
        return value;
    }
    public sealed class BrokerProfile {
        public string Id {get;set;}
        public string Name {get;set;}
        public string Platform {get;set;}
        public string Url {get;set;}
        public string ProfileKey {get;set;}
        public bool RestoreTab {get;set;}
        public BrokerProfile Copy(){return (BrokerProfile)MemberwiseClone();}
    }
    // Only public terminal metadata is persisted here. Credentials remain in the
    // provider's isolated WebView2 storage and never cross the journal bridge.
    internal sealed class BrokerRegistry {
        readonly string file;
        public List<BrokerProfile> Items {get;private set;}
        public string Error {get;private set;}
        public BrokerRegistry(string root,Uri oldMatch,Uri oldMt5,bool logFailures=true){
            file=Path.Combine(root,"universal-brokers.v1.json");Items=new List<BrokerProfile>();
            try{
                if(File.Exists(file)){
                    if(new FileInfo(file).Length>4*1024*1024)throw new IOException("Registry too large");
                    var parsed=Program.Json.Deserialize<List<BrokerProfile>>(File.ReadAllText(file));
                    Validate(parsed);Items=parsed;
                }else{
                    var imports=new List<BrokerProfile>();
                    if(oldMatch!=null)Import(imports,"matchtrader",oldMatch);
                    if(oldMt5!=null)Import(imports,"mt5",oldMt5);
                    string favorites=Path.Combine(root,"matchtrader-favorites.json");
                    if(File.Exists(favorites)){
                        if(new FileInfo(favorites).Length>1024*1024)throw new IOException("Legacy shortcuts too large");
                        foreach(var item in Program.Json.Deserialize<List<string>>(File.ReadAllText(favorites))){
                            var u=SavedUri(item);if(u!=null)Import(imports,"matchtrader",u);
                        }
                    }
                    Commit(imports);
                }
            }catch(Exception err){Error="Saved broker list could not be loaded. Existing files are retained. Restore or repair the list before editing.";if(logFailures)Program.Log("broker-registry-load",err);}
        }
        static void Validate(List<BrokerProfile> items){
            if(items==null)throw new InvalidDataException("Broker list missing");
            var ids=new HashSet<string>(StringComparer.Ordinal);
            var keys=new HashSet<string>(StringComparer.Ordinal);
            foreach(var p in items){
                if(p==null||!PlatformValid(p.Platform)||NormalName(p.Name)!=p.Name||p.Name==null||
                   SavedUri(p.Url)==null||!System.Text.RegularExpressions.Regex.IsMatch(p.Id??"",@"^[0-9a-f]{32}$")||
                   !System.Text.RegularExpressions.Regex.IsMatch(p.ProfileKey??"",@"^(?:[0-9a-f]{32}|[0-9a-f]{64})$")||
                   (p.ProfileKey.Length==64&&(p.Platform!="matchtrader"||p.ProfileKey!=Shell.ProfileKey(new Uri(p.Url))))||
                   !ids.Add(p.Id)||!keys.Add(p.Platform+"|"+p.ProfileKey))
                    throw new InvalidDataException("Invalid broker profile");
            }
        }
        static void Import(List<BrokerProfile> entries,string platform,Uri u){
            if(platform=="matchtrader"&&OriginOf(u)==OriginOf(new Uri(MatchHome)))return;
            foreach(var p in entries)if(p.Platform==platform&&OriginOf(new Uri(p.Url))==OriginOf(u))return;
            // Retain already isolated Match-Trader profiles from the preceding fix.
            // The old shared MT5 profile is deliberately not copied.
            entries.Add(new BrokerProfile{Id=NewId(),Name=ProviderName(u),Platform=platform,Url=u.AbsoluteUri,
                ProfileKey=platform=="matchtrader"?Shell.ProfileKey(u):NewId(),RestoreTab=false});
        }
        public void Commit(List<BrokerProfile> entries){
            if(Error!=null)throw new IOException("Registry requires repair.");
            Validate(entries);
            string json=Program.Json.Serialize(entries);
            if(Encoding.UTF8.GetByteCount(json)>4*1024*1024)throw new IOException("Broker registry is too large.");
            Directory.CreateDirectory(Path.GetDirectoryName(file));
            string tmp=file+"."+NewId()+".tmp";
            try{
                File.WriteAllText(tmp,json,new UTF8Encoding(false));
                if(File.Exists(file))File.Replace(tmp,file,null);else File.Move(tmp,file);
                Items=entries;
            }finally{if(File.Exists(tmp))File.Delete(tmp);}
        }
        public BrokerProfile Find(string id){foreach(var p in Items)if(p.Id==id)return p;return null;}
        public List<BrokerProfile> FindOrigin(string platform,Uri u){
            var found=new List<BrokerProfile>();
            foreach(var p in Items)if(p.Platform==platform&&OriginOf(new Uri(p.Url))==OriginOf(u))found.Add(p);
            return found;
        }
        public void Put(BrokerProfile entry){
            var next=new List<BrokerProfile>(Items);int i=next.FindIndex(p=>p.Id==entry.Id);
            if(i<0)next.Add(entry);else next[i]=entry;Commit(next);
        }
        public void Remove(string id){var next=new List<BrokerProfile>(Items);next.RemoveAll(p=>p.Id==id);Commit(next);}
    }
    void BuildManager(){
        manager.BackColor=Color.FromArgb(241,245,249);
        var layout=new TableLayoutPanel{Dock=DockStyle.Fill,ColumnCount=1,RowCount=5,Padding=new Padding(22)};
        layout.ColumnStyles.Add(new ColumnStyle(SizeType.Percent,100));
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute,82));
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute,50));
        layout.RowStyles.Add(new RowStyle(SizeType.Percent,100));
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute,54));
        layout.RowStyles.Add(new RowStyle(SizeType.Absolute,48));
        var heading=new Panel{Dock=DockStyle.Fill,BackColor=Color.FromArgb(24,39,61),Padding=new Padding(16,7,16,7)};
        var title=new Label{Text="Universal Broker Manager",Font=new Font("Segoe UI",19,FontStyle.Bold),ForeColor=Color.White,Dock=DockStyle.Top,Height=38};
        var subtitle=new Label{Text="Save a verified Match-Trader or MT5 terminal once. Each profile keeps its own sign-in session.",ForeColor=Color.FromArgb(218,231,244),Dock=DockStyle.Fill};
        heading.Controls.Add(subtitle);heading.Controls.Add(title);
        var filters=new FlowLayoutPanel{Dock=DockStyle.Fill,WrapContents=false,Padding=new Padding(0,8,0,0)};
        platformFilter.Items.AddRange(new object[]{"All platforms","Match-Trader","MetaTrader 5"});platformFilter.SelectedIndex=0;
        filters.Controls.Add(new Label{Text="Platform",AutoSize=true,Margin=new Padding(0,6,8,0)});
        filters.Controls.Add(platformFilter);filters.Controls.Add(new Label{Text="Search",AutoSize=true,Margin=new Padding(18,6,8,0)});filters.Controls.Add(profileSearch);
        var add=ManagerButton("＋ Add broker",145,Color.FromArgb(100,78,194));filters.Controls.Add(add);
        profileList.BorderStyle=BorderStyle.FixedSingle;profileList.BackColor=Color.White;
        profileList.Columns.Add("Profile / account label",230);profileList.Columns.Add("Platform",135);profileList.Columns.Add("Saved terminal address",395);profileList.Columns.Add("Window",120);
        var actions=new FlowLayoutPanel{Dock=DockStyle.Fill,AutoScroll=true,WrapContents=false,Padding=new Padding(0,9,0,0)};
        var launch=ManagerButton("Open terminal",135,Color.FromArgb(23,119,108));
        var edit=ManagerButton("Edit / rename",125);var close=ManagerButton("Close tab",105);var remove=ManagerButton("Remove shortcut",145);var link=ManagerButton("Link journal account",160);
        var directory=ManagerButton("Match-Trader directory",175);var mt5Help=ManagerButton("MT5 web access help",170);
        actions.Controls.AddRange(new Control[]{launch,edit,close,remove,link,directory,mt5Help});
        layout.Controls.Add(heading,0,0);layout.Controls.Add(filters,0,1);layout.Controls.Add(profileList,0,2);layout.Controls.Add(actions,0,3);layout.Controls.Add(managerStatus,0,4);manager.Controls.Add(layout);
        platformFilter.SelectedIndexChanged+=delegate{RefreshManager();};profileSearch.TextChanged+=delegate{RefreshManager();};
        add.Click+=delegate{EditProfile(null);};edit.Click+=delegate{var p=SelectedProfile();if(p!=null)EditProfile(p);};
        launch.Click+=async delegate{var p=SelectedProfile();if(p!=null)await OpenProfile(p);};
        profileList.DoubleClick+=async delegate{var p=SelectedProfile();if(p!=null)await OpenProfile(p);};
        close.Click+=delegate{var p=SelectedProfile();if(p!=null)CloseProfile(p);};
        remove.Click+=delegate{var p=SelectedProfile();if(p!=null)RemoveProfile(p);};
        link.Click+=async delegate{var p=SelectedProfile();if(p!=null)await LinkJournal(p.Platform);};
        directory.Click+=async delegate{await OpenByAddress("matchtrader",new Uri(MatchHome),true);};
        mt5Help.Click+=delegate{External("https://www.metatrader5.com/en/trading-platform/web-trading/how-to-connect");};
        profileList.SelectedIndexChanged+=delegate{
            var p=SelectedProfile();launch.Enabled=link.Enabled=edit.Enabled=remove.Enabled=p!=null;
            close.Enabled=p!=null&&profileTabs.ContainsKey(p.Id);
        };
        launch.Enabled=edit.Enabled=close.Enabled=remove.Enabled=link.Enabled=false;
        if(registry.Error!=null)add.Enabled=false;
        RefreshManager();
    }
    Button ManagerButton(string title,int width,Color? color=null){
        return new Button{Text=title,Width=width,Height=34,FlatStyle=FlatStyle.Flat,
            BackColor=color??Color.FromArgb(226,232,240),ForeColor=color.HasValue?Color.White:Color.FromArgb(27,43,62),Margin=new Padding(5,0,0,0)};
    }
    BrokerProfile SelectedProfile(){return profileList.SelectedItems.Count==1?registry.Find(profileList.SelectedItems[0].Tag as string):null;}
    void RefreshManager(string message=null){
        if(registry==null||profileList.IsDisposed)return;
        string selected=profileList.SelectedItems.Count==1?profileList.SelectedItems[0].Tag as string:null;
        string filter=platformFilter.SelectedIndex==1?"matchtrader":platformFilter.SelectedIndex==2?"mt5":null;
        string search=profileSearch.Text.Trim();
        profileList.BeginUpdate();
        try{
            profileList.Items.Clear();
            foreach(var p in registry.Items){
                if(filter!=null&&p.Platform!=filter)continue;
                if(search.Length>0&&(p.Name+" "+p.Url).IndexOf(search,StringComparison.OrdinalIgnoreCase)<0)continue;
                var row=new ListViewItem(p.Name){Tag=p.Id};
                row.SubItems.Add(PlatformName(p.Platform));row.SubItems.Add(p.Url);
                row.SubItems.Add(profileTabs.ContainsKey(p.Id)?"Open tab":"Saved");
                profileList.Items.Add(row);if(p.Id==selected)row.Selected=true;
            }
        }finally{profileList.EndUpdate();}
        managerStatus.Text=registry.Error??message??(registry.Items.Count+" saved profile(s). Open the official provider to verify the account. Journal synchronization is separate.");
    }
    void ShowManager(string platform=null,string message=null){
        if(closing)return;
        platformFilter.SelectedIndex=platform=="matchtrader"?1:platform=="mt5"?2:0;
        profileSearch.Clear();tabs.SelectedTab=manager;RefreshManager(message);
    }
    void EditProfile(BrokerProfile original){
        if(registry.Error!=null)return;
        using(var dialog=new Form{Text=original==null?"Add broker / trading profile":"Edit saved broker",StartPosition=FormStartPosition.CenterParent,
            Size=new Size(650,390),MinimumSize=new Size(560,370),FormBorderStyle=FormBorderStyle.FixedDialog,MaximizeBox=false,MinimizeBox=false}){
            var form=new TableLayoutPanel{Dock=DockStyle.Fill,ColumnCount=2,RowCount=7,Padding=new Padding(20)};
            form.ColumnStyles.Add(new ColumnStyle(SizeType.Absolute,142));form.ColumnStyles.Add(new ColumnStyle(SizeType.Percent,100));
            for(int i=0;i<3;i++)form.RowStyles.Add(new RowStyle(SizeType.Absolute,43));
            form.RowStyles.Add(new RowStyle(SizeType.Absolute,61));form.RowStyles.Add(new RowStyle(SizeType.Absolute,47));form.RowStyles.Add(new RowStyle(SizeType.Percent,100));form.RowStyles.Add(new RowStyle(SizeType.Absolute,42));
            var name=new TextBox{Dock=DockStyle.Fill,MaxLength=80,Text=original==null?"":original.Name};
            var platform=new ComboBox{Dock=DockStyle.Fill,DropDownStyle=ComboBoxStyle.DropDownList};
            platform.Items.AddRange(new object[]{"Match-Trader","MetaTrader 5"});
            platform.SelectedIndex=original!=null?(original.Platform=="mt5"?1:0):(platformFilter.SelectedIndex==2?1:0);platform.Enabled=original==null;
            var url=new TextBox{Dock=DockStyle.Fill,MaxLength=1024,Text=original==null?"":original.Url};
            form.Controls.Add(new Label{Text="Account label",Dock=DockStyle.Fill,TextAlign=ContentAlignment.MiddleLeft},0,0);form.Controls.Add(name,1,0);
            form.Controls.Add(new Label{Text="Platform",Dock=DockStyle.Fill,TextAlign=ContentAlignment.MiddleLeft},0,1);form.Controls.Add(platform,1,1);
            form.Controls.Add(new Label{Text="Official web URL",Dock=DockStyle.Fill,TextAlign=ContentAlignment.MiddleLeft},0,2);form.Controls.Add(url,1,2);
            var tip=new Label{Dock=DockStyle.Fill,Text="Use the exact public HTTPS web terminal from your firm's dashboard or welcome email. You can make multiple profiles for the same firm or terminal URL. Each gets independent login storage.",ForeColor=Color.FromArgb(60,74,95)};
            form.Controls.Add(tip,0,3);form.SetColumnSpan(tip,2);
            var verified=new CheckBox{Text="I verified this public URL with my provider. No password, token or account secret is included.",AutoSize=false,Dock=DockStyle.Fill};
            form.Controls.Add(verified,0,4);form.SetColumnSpan(verified,2);
            var error=new Label{Dock=DockStyle.Fill,ForeColor=Color.Firebrick};form.Controls.Add(error,0,5);form.SetColumnSpan(error,2);
            var footer=new FlowLayoutPanel{Dock=DockStyle.Fill,FlowDirection=FlowDirection.RightToLeft};
            var save=ManagerButton("Save profile",138,Color.FromArgb(100,78,194));var cancel=ManagerButton("Cancel",100);cancel.DialogResult=DialogResult.Cancel;footer.Controls.Add(save);footer.Controls.Add(cancel);form.Controls.Add(footer,0,6);form.SetColumnSpan(footer,2);
            dialog.Controls.Add(form);dialog.CancelButton=cancel;
            save.Click+=delegate{
                var u=SavedUri(url.Text.Trim());string label=NormalName(name.Text);
                if(label==null||u==null||url.Text.Length>1024||!verified.Checked){error.Text="Enter a label, verified public HTTPS URL, and check the confirmation.";return;}
                if(original!=null&&original.Url!=u.AbsoluteUri&&profileTabs.ContainsKey(original.Id)){error.Text="Close this profile's tab before editing its address.";return;}
                try{
                    var p=original==null?new BrokerProfile{Id=NewId(),ProfileKey=NewId(),Platform=platform.SelectedIndex==1?"mt5":"matchtrader"}:original.Copy();
                    if(original!=null&&OriginOf(new Uri(original.Url))!=OriginOf(u))p.ProfileKey=NewId();
                    p.Name=label;p.Url=u.AbsoluteUri;registry.Put(p);
                    BrokerPage page;if(profileTabs.TryGetValue(p.Id,out page))page.Text=TabName(p);
                    dialog.DialogResult=DialogResult.OK;platformFilter.SelectedIndex=p.Platform=="mt5"?2:1;
                    profileSearch.Clear();RefreshManager("Profile saved. Open it and sign in on the official provider page.");
                    foreach(ListViewItem row in profileList.Items)if((string)row.Tag==p.Id){row.Selected=true;row.EnsureVisible();break;}
                }catch(Exception err){Program.Log("broker-save",err);error.Text="Could not safely save the profile. Existing profiles are unchanged.";}
            };
            dialog.ShowDialog(this);
        }
    }
    bool IsKnownProvider(Uri uri){
        string origin=OriginOf(uri);
        if(origin==OriginOf(new Uri(FtmSite))||origin==OriginOf(new Uri(FundingPipsSite))||origin==OriginOf(new Uri(MatchDemo))||origin==OriginOf(new Uri(MatchHome)))return true;
        foreach(var p in registry.Items)if(OriginOf(new Uri(p.Url))==origin)return true;
        return false;
    }
    void WireTradingPage(BrokerPage page,string platform){
        page.MatchRequested+=async delegate(Uri uri){await OpenByAddress(platform,uri,true);};
        page.OtherMatchProvider=IsKnownProvider;
        page.ManagerRequested+=delegate{ShowManager(platform);};
        page.ConnectRequested+=async delegate{await LinkJournal(platform);};
    }
    async Task LinkJournal(string platform){
        try{
            tabs.SelectedTab=journal;
            if(journalView!=null&&journalView.CoreWebView2!=null){
                Uri u;if(Uri.TryCreate(journalView.CoreWebView2.Source,UriKind.Absolute,out u)&&OriginOf(u)==journalOrigin)
                    await journalView.CoreWebView2.ExecuteScriptAsync(platform=="mt5"?"location.hash='/mt5'":"location.hash='/matchtrader'");
            }
        }catch(Exception err){Program.Log("broker-link",err);}
    }
    BrokerPage BuildProfileTab(BrokerProfile p){
        BrokerPage page;if(profileTabs.TryGetValue(p.Id,out page))return page;
        var uri=SavedUri(p.Url);if(uri==null)throw new InvalidDataException("Invalid profile address");
        page=new BrokerPage(TabName(p),p.Platform,root,p.ProfileKey,uri);
        WireTradingPage(page,p.Platform);
        page.Configure(uri);profileTabs.Add(p.Id,page);tabs.TabPages.Add(page);
        return page;
    }
    async Task OpenProfile(BrokerProfile entry){
        if(closing||entry==null)return;
        try{
            var p=registry.Find(entry.Id);if(p==null)return;
            // Persist the tab preference, but do not reload a previously opened view.
            if(!p.RestoreTab){p=p.Copy();p.RestoreTab=true;registry.Put(p);}
            var page=BuildProfileTab(p);
            tabs.SelectedTab=page;await page.EnsureOpened();RefreshManager();
        }catch(Exception err){Program.Log("broker-open",err);ShowManager(entry.Platform,"Could not open this terminal. Existing tabs remain available.");}
    }
    void DropProfileTab(string id){
        BrokerPage page;if(!profileTabs.TryGetValue(id,out page))return;
        profileTabs.Remove(id);if(tabs.SelectedTab==page)tabs.SelectedTab=manager;
        tabs.TabPages.Remove(page);page.CloseTerminal();page.Dispose();
    }
    void CloseProfile(BrokerProfile p){
        try{var changed=p.Copy();changed.RestoreTab=false;registry.Put(changed);DropProfileTab(p.Id);RefreshManager("Tab closed. Your saved profile and sign-in storage are retained.");}
        catch(Exception err){Program.Log("broker-close",err);RefreshManager("Could not update saved tab state.");}
    }
    void RemoveProfile(BrokerProfile p){
        if(MessageBox.Show(this,"Remove '"+p.Name+"' from saved profiles?\nThis closes its tab but does not delete journal history or browser sign-in files. Sign out with the provider first if you want to end its session.","Remove shortcut",MessageBoxButtons.YesNo,MessageBoxIcon.Question)!=DialogResult.Yes)return;
        try{registry.Remove(p.Id);DropProfileTab(p.Id);RefreshManager("Shortcut removed. Journal records were not modified.");}
        catch(Exception err){Program.Log("broker-remove",err);RefreshManager("Could not remove the saved profile.");}
    }
    async Task OpenByAddress(string platform,Uri u,bool open){
        if(closing||u==null||!PlatformValid(platform))return;
        u=SavedUri(u.AbsoluteUri);if(u==null)return;
        try{
            if(platform=="matchtrader"&&OriginOf(u)==OriginOf(new Uri(MatchHome))){
                if(open){var directory=brokers["matchtrader"];tabs.SelectedTab=directory;await directory.EnsureOpened();}
                return;
            }
            if(registry.Error!=null){ShowManager(platform,registry.Error);return;}
            var matches=registry.FindOrigin(platform,u);
            if(matches.Count>1){if(open)ShowManager(platform,"Multiple profiles use this provider. Select the exact account label; no account was automatically chosen.");return;}
            if(matches.Count==1){if(open)await OpenProfile(matches[0]);return;}
            if(MessageBox.Show(this,"Save a "+PlatformName(platform)+" profile for:\n"+OriginOf(u)+"\nOnly continue if this is the exact public terminal address supplied by your provider.","Verify provider",MessageBoxButtons.YesNo,MessageBoxIcon.Question)!=DialogResult.Yes)return;
            var p=new BrokerProfile{Id=NewId(),ProfileKey=NewId(),Name=ProviderName(u),Platform=platform,Url=u.AbsoluteUri};
            registry.Put(p);RefreshManager();if(open)await OpenProfile(p);
        }catch(Exception err){Program.Log("broker-route",err);ShowManager(platform,"Could not save or open this terminal.");}
    }

    WebView2 journalView;
    readonly BrokerPage forex;
    bool closing;
    public static bool ValidJournal(string raw){
        Uri u;return Uri.TryCreate(raw,UriKind.Absolute,out u)&&u.Scheme=="http"&&u.Host=="127.0.1.1"&&u.Port>0&&System.Text.RegularExpressions.Regex.IsMatch(u.AbsolutePath,@"^/launch/[a-f0-9]+$")&&u.UserInfo==""&&u.Query==""&&u.Fragment=="";
    }
    public static Uri PublicUri(string raw){
        Uri u;if(!Uri.TryCreate(raw,UriKind.Absolute,out u)||u.Scheme!="https"||u.HostNameType!=UriHostNameType.Dns||u.Port!=443||u.UserInfo!=""||!System.Text.RegularExpressions.Regex.IsMatch(u.Host,@"^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$",System.Text.RegularExpressions.RegexOptions.IgnoreCase)||u.Host=="appassets.androidplatform.net"||System.Text.RegularExpressions.Regex.IsMatch(u.Host,@"\.(localhost|local|internal|lan|home|onion)$",System.Text.RegularExpressions.RegexOptions.IgnoreCase))return null;
        return u;
    }
    static Uri SavedUri(string raw){var u=PublicUri(raw);return u!=null&&raw.Length<=1024&&u.Query==""&&u.Fragment==""&&System.Text.RegularExpressions.Regex.IsMatch(raw,@"^https://[a-zA-Z0-9.-]+(/[a-zA-Z0-9/._~+\-]*)?$")?u:null;}
    static void External(string url){if(PublicUri(url)!=null)try{Process.Start(new ProcessStartInfo(url){UseShellExecute=true});}catch{MessageBox.Show("Could not open the official address in your browser.");}}
    public Shell(LaunchConfig c){
        cfg=c; journalOrigin=new Uri(c.launch_url).GetLeftPart(UriPartial.Authority);
        root=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"FXJournalWeb");
        Text=Program.Title;MinimumSize=new Size(850,560);Size=new Size(1440,920);WindowState=FormWindowState.Maximized;
        Font=new Font("Segoe UI",10);
        tabs.Dock=DockStyle.Fill;tabs.Padding=new Point(22,8);tabs.TabPages.Add(journal);Controls.Add(tabs);
        string matchAddress="",mt5Address="";
        if(cfg.urls!=null){cfg.urls.TryGetValue("matchtrader",out matchAddress);cfg.urls.TryGetValue("mt5",out mt5Address);}
        savedMatchAddress=SavedUri(matchAddress);savedMt5Address=SavedUri(mt5Address);
        registry=new BrokerRegistry(root,savedMatchAddress,savedMt5Address);
        tabs.TabPages.Add(manager);BuildManager();
        // MT5 hub remains visible even before a profile is configured.
        brokers["mt5"]=new BrokerPage("MetaTrader 5","mt5",root);
        var directory=new Uri(MatchHome);
        brokers["matchtrader"]=new BrokerPage("Match-Trader","matchtrader",root,ProfileKey(directory),directory);
        foreach(var item in brokers){tabs.TabPages.Add(item.Value);WireTradingPage(item.Value,item.Key);}
        brokers["matchtrader"].Configure(directory);
        forex=new BrokerPage("Forex Factory","forex",root);tabs.TabPages.Add(forex);forex.Configure(new Uri("https://www.forexfactory.com/calendar"));
        // Restore tab labels lazily. No hidden browser or remote login is started.
        foreach(var entry in registry.Items)if(entry.RestoreTab)BuildProfileTab(entry);
        RefreshManager();
        tabs.SelectedIndexChanged+=async delegate{
            if(closing)return;
            var page=tabs.SelectedTab as BrokerPage;if(page!=null){try{await page.EnsureOpened();}catch(Exception err){Program.Log("tab-open",err);}}
            if(tabs.SelectedTab==manager)RefreshManager();
        };
        Shown+=async delegate{
            await StartJournal();if(closing)return;
            if(cfg.start_view=="forex")tabs.SelectedTab=forex;
            else if(cfg.start_view=="matchtrader")await OpenByAddress("matchtrader",savedMatchAddress??new Uri(MatchHome),true);
            else if(cfg.start_view=="mt5")ShowManager("mt5");
        };
        FormClosing+=delegate {closing=true;};
    }
    async Task StartJournal(){
        try{
            CoreWebView2Environment env=await CoreWebView2Environment.CreateAsync(null,Path.Combine(root,"NativeJournalProfile"),null);
            if(closing)return;
            journalView=new WebView2{Dock=DockStyle.Fill};journal.Controls.Add(journalView);
            await journalView.EnsureCoreWebView2Async(env);
            var web=journalView.CoreWebView2;
            web.Settings.AreHostObjectsAllowed=false;web.Settings.IsWebMessageEnabled=true;
            web.Settings.AreDevToolsEnabled=false;
            web.NavigationStarting+=delegate(object o,CoreWebView2NavigationStartingEventArgs e){
                Uri u;if(!Uri.TryCreate(e.Uri,UriKind.Absolute,out u)||u.GetLeftPart(UriPartial.Authority)!=journalOrigin){e.Cancel=true;if(e.IsUserInitiated)External(e.Uri);}
            };
            web.NewWindowRequested+=delegate(object o,CoreWebView2NewWindowRequestedEventArgs e){e.Handled=true;if(e.IsUserInitiated)External(e.Uri);};
            web.WebMessageReceived+=OnJournalMessage;
            // Only journal origin, top-level. No injection into any trading page or third-party frame.
            string seed=Program.Json.Serialize(cfg.preferences??new Dictionary<string,string>());
            string marker=Program.Json.Serialize("fxj.native.seed."+Guid.NewGuid().ToString("N"));
            string allowed=Program.Json.Serialize(journalOrigin);
            string script="if(window===window.top && location.origin==="+allowed+") { Object.defineProperty(window,'__fxjNativeShell',{value:true}); Object.defineProperty(window,'__fxjNativeForex',{value:true}); try { const marker="+marker+"; if(!sessionStorage.getItem(marker)){const prefs="+seed+"; for(const k of Object.keys(prefs)){if(localStorage.getItem(k)===null || k==='fxj.official-terminals.v1')localStorage.setItem(k,prefs[k]);} sessionStorage.setItem(marker,'1');} }catch(e){} }";
            await web.AddScriptToExecuteOnDocumentCreatedAsync(script);
            web.NavigationCompleted+=delegate(object o,CoreWebView2NavigationCompletedEventArgs e){
                if(!e.IsSuccess&&!closing)journal.Text="Journal (reload if unavailable)";
            };
            web.Navigate(cfg.launch_url);
        }catch(Exception err){
            Program.Log("journal-init",err);
            string flag=Path.Combine(root,"native-disabled");
            try{File.WriteAllText(flag,"WebView2 initialization failed");}catch{}
            MessageBox.Show("The native journal could not start. Install or repair the Microsoft Edge WebView2 Runtime, then reopen FX Journal from the desktop shortcut. The previous journal browser mode is still available.","SAAHO",MessageBoxButtons.OK,MessageBoxIcon.Warning);
            Close();
        }
    }
    async void OnJournalMessage(object sender,CoreWebView2WebMessageReceivedEventArgs e){
        if(closing)return;
        Uri source;if(!Uri.TryCreate(e.Source,UriKind.Absolute,out source)||source.GetLeftPart(UriPartial.Authority)!=journalOrigin)return;
        try {
            var command=Program.Json.Deserialize<Dictionary<string,string>>(e.WebMessageAsJson);
            // Return from the journal WebView callback before native navigation or confirmation.
            await Task.Yield();if(closing)return;
            string action,platform,raw;
            if(!command.TryGetValue("action",out action))return;
            if(action=="open-forex"){string section;if(!command.TryGetValue("section",out section)||(section!="calendar"&&section!="news"))return;forex.Configure(new Uri("https://www.forexfactory.com/"+section));tabs.SelectedTab=forex;await forex.EnsureOpened();return;}
            if(!command.TryGetValue("platform",out platform)||!brokers.ContainsKey(platform))return;
            if(action=="show-brokers"){ShowManager(platform);return;}
            command.TryGetValue("url",out raw);
            // Journal's old single-URL interface remains supported, but cannot
            // overwrite or select the wrong profile when an origin has several.
            if(action=="open-match"&&platform=="matchtrader"){await OpenByAddress(platform,savedMatchAddress??new Uri(MatchHome),true);return;}
            if(action=="configure"){
                var u=SavedUri(raw);if(u==null)return;
                if(platform=="mt5")savedMt5Address=u;else savedMatchAddress=u;
                await OpenByAddress(platform,u,false);return;
            }
            if(action=="open"){await OpenByAddress(platform,SavedUri(raw),true);return;}
            if(action=="forget"){
                if(platform=="mt5")savedMt5Address=null;else savedMatchAddress=null;
                RefreshManager("Legacy launch address forgotten. Saved broker profiles are unchanged.");return;
            }
        }catch{/* No native action from malformed messages. */}
    }
    internal sealed class BrokerPage : TabPage {
        readonly string platform,root,profilePath;
        readonly Uri providerHome;
        public event Action<Uri> MatchRequested;
        public event EventHandler ManagerRequested;
        public Func<Uri,bool> OtherMatchProvider;
        readonly Panel body=new Panel{Dock=DockStyle.Fill};
        readonly Label address=new Label{AutoEllipsis=true,Dock=DockStyle.Fill,TextAlign=ContentAlignment.MiddleLeft,ForeColor=Color.FromArgb(25,65,85)};
        readonly Label status=new Label{Dock=DockStyle.Bottom,Height=30,TextAlign=ContentAlignment.MiddleLeft,AutoEllipsis=true};
        readonly Button reload=new Button{Text="Reload",Width=85,Dock=DockStyle.Right};
        readonly Button open=new Button{Text="Open official site",Width=150,Dock=DockStyle.Right};
        readonly Button back=new Button{Text="Back",Width=65,Dock=DockStyle.Right};
        readonly Button forward=new Button{Text="Forward",Width=75,Dock=DockStyle.Right};
        readonly Button home=new Button{Text="Brokers",Width=85,Dock=DockStyle.Right};

        public event EventHandler ConnectRequested;
        readonly HashSet<string> approvedOrigins=new HashSet<string>();
        readonly HashSet<string> pendingOrigins=new HashSet<string>();
        readonly List<Form> popups=new List<Form>();
        bool recoveryRequired;
        CoreWebView2Environment brokerEnvironment;
        // Fixed layout rows reserve space; no toolbar ever overlaps the native browser HWND.
        readonly TableLayoutPanel layout=new TableLayoutPanel {
            Dock=DockStyle.Fill,ColumnCount=1,RowCount=4,Margin=new Padding(0),Padding=new Padding(0)
        };
        string Origin(Uri u){return u.GetLeftPart(UriPartial.Authority);}
        void Go(Uri u){if(u!=null&&MatchRequested!=null)MatchRequested(u);}
        bool TradingPlatform{get{return PlatformValid(platform);}}
        bool IsDirectory{get{return platform=="matchtrader"&&providerHome!=null&&Origin(providerHome)==Origin(new Uri(MatchHome));}}
        bool SeparateProvider(Uri next){
            if(!TradingPlatform||providerHome==null||next==null||Origin(next)==Origin(providerHome))return false;
            return IsDirectory||(OtherMatchProvider!=null&&OtherMatchProvider(next));
        }
        void RouteSeparate(string raw,bool userInitiated,int id){
            var u=SavedUri(raw);
            status.Text="Different provider. Use Broker Manager to open its own saved profile.";
            // Only the explicit directory can start a new Match-Trader profile
            // from a user-initiated public link. Never replay a redirect or POST.
            if(!userInitiated||u==null)return;
            Post(delegate{if(id!=generation)return;if(IsDirectory)Go(u);else if(ManagerRequested!=null)ManagerRequested(this,EventArgs.Empty);});
        }
        bool ApproveOrigin(Uri next){
            if(next==null)return false;
            string origin=Origin(next);
            if(approvedOrigins.Contains(origin))return true;
            if(MessageBox.Show(FindForm(),"Open this sign-in domain in "+PlatformName(platform)+"?\n"+origin+"\nOnly continue if you recognize the broker or its official sign-in provider.","Confirm provider",MessageBoxButtons.YesNo,MessageBoxIcon.Question)!=DialogResult.Yes)return false;
            approvedOrigins.Add(origin);return true;
        }
        bool Post(Action action,Action cancelled=null){
            if(IsDisposed||Disposing||!IsHandleCreated)return false;
            try{
                BeginInvoke((Action)delegate{
                    if(IsDisposed||Disposing){if(cancelled!=null)cancelled();return;}
                    try{action();}catch(Exception err){Report("posted-action",err);}
                });
                return true;
            }
            catch(InvalidOperationException){return false;}
        }
        void Report(string stage,Exception error){
            Program.Log(platform+"-"+stage,error);
            if(!IsDisposed&&!Disposing)status.Text="Terminal action failed. Reload or use Official site; your journal remains open.";
        }
        void RequestOriginApproval(Uri next, int id){
            if(next==null||!pendingOrigins.Add(Origin(next)))return;
            string origin=Origin(next);
            // Do not run MessageBox/ShowDialog inside NavigationStarting. Cancel first,
            // ask later, and do not automatically replay POSTs or OAuth callbacks.
            if(!Post(delegate{
                try {
                    if(id!=generation)return;
                    if(ApproveOrigin(next))status.Text="Provider approved. Retry sign-in or the original link (no request was replayed).";
                    else status.Text="Provider not approved. Use Official site if needed.";
                }finally{pendingOrigins.Remove(origin);}
            }))pendingOrigins.Remove(origin);
        }
        void ClosePopups(){
            foreach(var popup in popups.ToArray())try{if(!popup.IsDisposed)popup.Close();}catch(Exception err){Program.Log("popup-close",err);}
            popups.Clear();
        }
        void RemoveView(){
            ClosePopups();
            var old=view;view=null;brokerEnvironment=null;
            if(old!=null){body.Controls.Remove(old);old.Dispose();}
        }
        async Task ReloadTerminal(){
            try{
                if(recoveryRequired){
                    generation++;opening=null;RemoveView();recoveryRequired=false;
                    await EnsureOpened();return;
                }
                if(view!=null&&view.CoreWebView2!=null)view.CoreWebView2.Reload();else await EnsureOpened();
            }catch(Exception err){recoveryRequired=true;Report("reload",err);}
        }
        WebView2 view; Uri configured; Task opening; int generation;
        public BrokerPage(string name,string key,string basePath,string profileKey=null,Uri homeUri=null):base(name){
            platform=key;root=basePath;providerHome=homeUri;
            profilePath=profileKey==null?Path.Combine(root,"BrokerProfiles",platform):
                Path.Combine(root,"BrokerProfiles",key=="matchtrader"?"MatchTraderProviders":"MT5Providers",profileKey);
            var top=new Panel{Dock=DockStyle.Top,Height=42,Padding=new Padding(8),BackColor=Color.FromArgb(239,244,247)};
            top.Controls.Add(address);if(platform!="forex")top.Controls.Add(open);top.Controls.Add(reload);top.Controls.Add(forward);top.Controls.Add(back);
            if(platform=="forex"){
                var cal=new Button{Text="Calendar",Width=105,Dock=DockStyle.Right};
                var news=new Button{Text="Market news",Width=115,Dock=DockStyle.Right};
                top.Controls.Add(news);top.Controls.Add(cal);
                cal.Click+=async delegate{Configure(new Uri("https://www.forexfactory.com/calendar"));await EnsureOpened();};
                news.Click+=async delegate{Configure(new Uri("https://www.forexfactory.com/news"));await EnsureOpened();};
            }
            var label=new Label{Dock=DockStyle.Fill,Text=platform=="mt5"&&homeUri==null?"Use Broker Manager to add or open any verified MT5 web terminal. Desktop MT5 synchronization remains in the Journal.":"Open the verified public provider terminal.",TextAlign=ContentAlignment.MiddleCenter};
            body.Controls.Add(label);
            layout.ColumnStyles.Add(new ColumnStyle(SizeType.Percent,100));
            layout.RowStyles.Add(new RowStyle(SizeType.Absolute,42));
            layout.RowStyles.Add(new RowStyle(SizeType.Absolute,TradingPlatform?52:0));
            layout.RowStyles.Add(new RowStyle(SizeType.Percent,100));
            layout.RowStyles.Add(new RowStyle(SizeType.Absolute,30));
            top.Dock=DockStyle.Fill;top.Margin=new Padding(0);
            body.Margin=new Padding(0);status.Dock=DockStyle.Fill;status.Margin=new Padding(0);
            layout.Controls.Add(top,0,0);layout.Controls.Add(body,0,2);layout.Controls.Add(status,0,3);
            Controls.Add(layout);
            open.Click+=delegate{if(configured!=null)External(configured.AbsoluteUri);};
            forward.Click+=delegate{try{if(!recoveryRequired&&view!=null&&view.CanGoForward)view.GoForward();}catch(Exception err){Report("forward",err);}};
            if(TradingPlatform){
                var choices=new Panel{Dock=DockStyle.Top,Height=52,Padding=new Padding(10,8,10,8),BackColor=Color.FromArgb(25,36,55)};
                var manage=new Button{Text="Broker Manager",Width=170,Dock=DockStyle.Left,FlatStyle=FlatStyle.Flat,BackColor=Color.FromArgb(25,125,116),ForeColor=Color.White};
                var connect=new Button{Text="Link account / balances",Width=210,Dock=DockStyle.Right,FlatStyle=FlatStyle.Flat,BackColor=Color.FromArgb(106,82,202),ForeColor=Color.White};
                choices.Controls.Add(connect);
                if(platform=="matchtrader"){
                    var other=new Button{Text="Broker directory",Width=145,Dock=DockStyle.Left,FlatStyle=FlatStyle.Flat,BackColor=Color.FromArgb(46,60,84),ForeColor=Color.White};
                    var quick=new Button{Text="Quick links ▾",Width=130,Dock=DockStyle.Left,FlatStyle=FlatStyle.Flat,BackColor=Color.FromArgb(46,60,84),ForeColor=Color.White};
                    choices.Controls.Add(quick);choices.Controls.Add(other);
                    other.Click+=delegate{Go(new Uri(MatchHome));};
                    quick.Click+=delegate{
                        var menu=new ContextMenuStrip();
                        menu.Items.Add("FTM",null,delegate{Go(new Uri(FtmSite));});
                        menu.Items.Add("FundingPips",null,delegate{Go(new Uri(FundingPipsSite));});
                        menu.Items.Add("Match-Trader demo",null,delegate{Go(new Uri(MatchDemo));});
                        menu.Closed+=delegate{menu.Dispose();};menu.Show(quick,new Point(0,quick.Height));
                    };
                }
                choices.Controls.Add(manage);
                choices.Dock=DockStyle.Fill;choices.Margin=new Padding(0);layout.Controls.Add(choices,0,1);
                manage.Click+=delegate{if(ManagerRequested!=null)ManagerRequested(this,EventArgs.Empty);};
                connect.Click+=delegate{if(ConnectRequested!=null)ConnectRequested(this,EventArgs.Empty);};
                address.Font=new Font("Segoe UI",9);open.Text="Official site";open.Width=105;reload.Text="Reload";back.Text="‹ Back";forward.Text="Next ›";
            }
            reload.Click+=async delegate{await ReloadTerminal();};
            back.Click+=delegate{try{if(!recoveryRequired&&view!=null&&view.CanGoBack)view.GoBack();}catch(Exception err){Report("back",err);}};
            Disposed+=delegate{ClosePopups();};
            Configure(null);
        }
        public void Configure(Uri u){
            if(TradingPlatform&&u!=null&&providerHome!=null&&Origin(u)!=Origin(providerHome)){
                status.Text="Open another provider in its own terminal tab.";return;
            }
            if(Object.Equals(u,configured)&&address.Text.Length>0)return;
            configured=u;generation++;opening=null;recoveryRequired=false;approvedOrigins.Clear();pendingOrigins.Clear();if(u!=null)approvedOrigins.Add(Origin(u));
            RemoveView();
            address.Text=u==null?"No verified terminal URL":"Official terminal: "+u.GetLeftPart(UriPartial.Authority);
            status.Text=u==null?"Set the URL in the Journal tab.":"Saved. This tab stays open while using the Journal.";
            open.Enabled=reload.Enabled=u!=null;
        }
        public void CloseTerminal(){generation++;opening=null;RemoveView();}
        public Task EnsureOpened(){
            if(configured==null)return Task.FromResult(0);
            if(view!=null&&view.CoreWebView2!=null)return Task.FromResult(0);
            if(opening==null)opening=Initialize(generation,configured);
            return opening;
        }
        void Restrict(CoreWebView2 web){
            web.Settings.AreHostObjectsAllowed=false;web.Settings.IsWebMessageEnabled=false;web.Settings.AreDevToolsEnabled=false;
            web.Settings.IsPasswordAutosaveEnabled=false;web.Settings.IsGeneralAutofillEnabled=false;
            web.PermissionRequested+=delegate(object sender,CoreWebView2PermissionRequestedEventArgs e){e.State=CoreWebView2PermissionState.Deny;};
        }
        static bool Blank(string raw){return String.Equals(raw,"about:blank",StringComparison.OrdinalIgnoreCase);}
        void WireBroker(CoreWebView2 web,Uri initial,int id,Form popup,Label popupAddress){
            Restrict(web);
            bool blocked=false;
            web.NavigationStarting+=delegate(object sender,CoreWebView2NavigationStartingEventArgs e){
                try{
                    blocked=false;
                    if(id!=generation||IsDisposed){e.Cancel=true;return;}
                    if(popup!=null&&Blank(e.Uri))return;
                    Uri next=PublicUri(e.Uri);
                    if(SeparateProvider(next)){blocked=true;e.Cancel=true;RouteSeparate(e.Uri,e.IsUserInitiated&&!e.IsRedirected,id);return;}
                    bool allowed=next!=null&&(TradingPlatform?approvedOrigins.Contains(Origin(next)):Origin(next)==Origin(initial));
                    if(!allowed){
                        blocked=true;e.Cancel=true;
                        status.Text=platform=="forex"?"External publisher blocked. Stay inside Forex Factory.":"Unapproved provider navigation stopped. Retry sign-in after verifying the domain.";
                        if(TradingPlatform&&next!=null)RequestOriginApproval(next,id);
                    }
                }catch(Exception err){e.Cancel=true;Report("navigation",err);}
            };
            web.NewWindowRequested+=delegate(object sender,CoreWebView2NewWindowRequestedEventArgs e){
                try{
                    // Handle authentication popups as real child browser windows. Never
                    // navigate the opener to the popup URL or close the parent journal.
                    if(TradingPlatform){
                        if(SeparateProvider(PublicUri(e.Uri))){e.Handled=true;RouteSeparate(e.Uri,e.IsUserInitiated,id);return;}
                        BeginPopup(e,initial,id);
                    }else{
                        e.Handled=true;
                        var target=PublicUri(e.Uri);
                        if(e.IsUserInitiated&&target!=null&&Origin(target)==Origin(initial))
                            Post(delegate{if(id==generation)web.Navigate(target.AbsoluteUri);});
                        else status.Text="External window blocked.";
                    }
                }catch(Exception err){e.Handled=true;Report("new-window",err);}
            };
            web.WindowCloseRequested+=delegate{
                if(popup==null){Post(delegate{if(id==generation)status.Text="Provider requested to close a window. Your terminal and journal remain open.";});}
                else Post(delegate{if(!popup.IsDisposed)popup.Close();});
            };
            web.SourceChanged+=delegate{
                try{
                    if(id!=generation||IsDisposed)return;
                    var current=PublicUri(web.Source);
                    string shown=current==null?"Official terminal":Origin(current);
                    if(popupAddress!=null&&!popupAddress.IsDisposed)popupAddress.Text=shown;
                    else if(popup==null)address.Text=shown;
                }catch(Exception err){Report("source-changed",err);}
            };
            web.NavigationCompleted+=delegate(object sender,CoreWebView2NavigationCompletedEventArgs e){
                if(id!=generation||IsDisposed||blocked)return;
                if(popup==null)status.Text=e.IsSuccess?(platform=="forex"?"Official Forex Factory • verify release times and figures.":"Official provider page. Verify your account and orders."):"Provider page could not load. Reload or open official site.";
                else if(!e.IsSuccess&&!popupAddress.IsDisposed)popupAddress.Text="Sign-in page did not load. Close this popup and retry.";
            };
            web.ProcessFailed+=delegate(object sender,CoreWebView2ProcessFailedEventArgs e){
                // Do not dispose or recreate WebView2 within its failure callback.
                var kind=e.ProcessFailedKind;
                Program.Log(platform+"-webview-process-"+kind.ToString());
                Post(delegate{
                    if(id!=generation)return;
                    if(popup!=null&&!popup.IsDisposed)popup.Close();
                    if(popup==null||kind==CoreWebView2ProcessFailedKind.BrowserProcessExited)recoveryRequired=true;
                    status.Text="Terminal process failed. Click Reload to restore the official page; the journal is still open.";
                });
            };
        }
        void BeginPopup(CoreWebView2NewWindowRequestedEventArgs e,Uri initial,int id){
            e.Handled=true;
            Uri target=PublicUri(e.Uri);
            if((target==null&&!Blank(e.Uri))||popups.Count>=4||id!=generation)return;
            // Capture primitive values before returning from the WebView2 event.
            bool userInitiated=e.IsUserInitiated;

            var deferral=e.GetDeferral();
            // Posting leaves the WebView2 callback before any modal confirmation or initialization.
            bool posted=Post(async delegate{
                Form popup=null;
                bool attached=false;
                try{
                    if(id!=generation||brokerEnvironment==null||IsDisposed||popups.Count>=4)return;
                    if(!userInitiated&&MessageBox.Show(FindForm(),PlatformName(platform)+" requested an additional sign-in window. Open it only if you started a provider sign-in.","Provider sign-in",MessageBoxButtons.YesNo,MessageBoxIcon.Question)!=DialogResult.Yes)return;
                    if(target!=null&&!ApproveOrigin(target))return;
                    popup=new Form{Text=PlatformName(platform)+" • provider sign-in",Size=new Size(1050,760),
                        MinimumSize=new Size(480,420),StartPosition=FormStartPosition.CenterParent,ShowInTaskbar=false};
                    var domain=new Label{Dock=DockStyle.Fill,Text=target==null?"Provider sign-in":Origin(target),AutoEllipsis=true,TextAlign=ContentAlignment.MiddleLeft,Padding=new Padding(8,0,8,0)};
                    var content=new TableLayoutPanel{Dock=DockStyle.Fill,ColumnCount=1,RowCount=2};
                    content.ColumnStyles.Add(new ColumnStyle(SizeType.Percent,100));
                    content.RowStyles.Add(new RowStyle(SizeType.Absolute,34));
                    content.RowStyles.Add(new RowStyle(SizeType.Percent,100));
                    var child=new WebView2{Dock=DockStyle.Fill,Margin=new Padding(0)};
                    content.Controls.Add(domain,0,0);content.Controls.Add(child,0,1);popup.Controls.Add(content);
                    popups.Add(popup);
                    popup.FormClosed+=delegate{popups.Remove(popup);};
                    var environment=brokerEnvironment;
                    popup.Show(FindForm()); // modeless, same profile/environment, no journal bridge
                    await child.EnsureCoreWebView2Async(environment);
                    if(id!=generation||popup.IsDisposed||IsDisposed)return;
                    WireBroker(child.CoreWebView2,initial,id,popup,domain);
                    e.NewWindow=child.CoreWebView2;
                    attached=true;
                    Program.Log(platform+"-popup-attached");
                }catch(Exception err){Report("popup",err);}
                finally{
                    try{deferral.Complete();}catch(Exception err){Program.Log("popup-deferral",err);}
                    if(!attached&&popup!=null&&!popup.IsDisposed)popup.Close();
                }
            },delegate{try{deferral.Complete();}catch(Exception err){Program.Log("popup-deferral-cancel",err);}});
            if(!posted)deferral.Complete();
        }
        async Task Initialize(int id,Uri initial){
            WebView2 candidate=null;
            try {
                status.Text="Opening the official terminal...";
                CoreWebView2Environment env=await CoreWebView2Environment.CreateAsync(null,profilePath,null);
                if(id!=generation||IsDisposed)return;
                candidate=new WebView2{Dock=DockStyle.Fill,Margin=new Padding(0)};
                body.Controls.Add(candidate);candidate.BringToFront();view=candidate;
                await candidate.EnsureCoreWebView2Async(env);
                if(id!=generation||IsDisposed){if(!candidate.IsDisposed)candidate.Dispose();return;}
                brokerEnvironment=env;
                WireBroker(candidate.CoreWebView2,initial,id,null,null);
                candidate.CoreWebView2.Navigate(initial.AbsoluteUri);
            }catch(Exception err){
                Program.Log(platform+"-initialize",err);
                if(id==generation&&!IsDisposed){status.Text="Native view unavailable. Check WebView2 Runtime, then Reload.";if(candidate!=null){body.Controls.Remove(candidate);candidate.Dispose();}view=null;brokerEnvironment=null;}
            }finally{if(id==generation)opening=null;}
        }
    }
}
