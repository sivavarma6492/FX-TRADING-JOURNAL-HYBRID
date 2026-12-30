package com.sivaaho.fxjournal.mobile;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Intent;
import android.graphics.Insets;
import android.net.Uri;
import android.os.*;
import android.view.*;
import android.webkit.*;
import android.widget.*;
import java.util.*;
import java.io.ByteArrayInputStream;
import org.json.JSONArray;

/** Official provider web pages, separate process/profile; no journal JS interface. */
public class MatchTerminalActivity extends Activity {
 private static final String HOME="https://match-trader.com/brokers/";
 private static final String DEMO="https://demo.match-trader.com/app/trade";
 private static final String FTM="https://platform.fundedtradermarkets.com/";
 private static boolean initialized;
 private WebView web;private TextView status,address;private Spinner picker;private boolean failed;
 private final ArrayList<String> favorites=new ArrayList<>();
 private final Set<String> approved=Collections.synchronizedSet(new HashSet<String>());
 private int fg;
 private int dp(int x){return Math.round(x*getResources().getDisplayMetrics().density);}
 private static String origin(Uri u){return "https://"+u.getHost().toLowerCase(Locale.ROOT);}
 private static boolean publicHttps(Uri u){
  if(u==null)return false;String host=u.getHost();
  if(host==null||!"https".equals(u.getScheme())||u.getUserInfo()!=null||(u.getPort()!=-1&&u.getPort()!=443))return false;
  host=host.toLowerCase(Locale.ROOT);
  return host.matches("(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\\.)+[a-z]{2,63}")&&!host.matches(".*\\.(local|internal|localhost|lan|home|onion|invalid)$")&&!host.equals("appassets.androidplatform.net");
 }
 private static String safe(String raw){
  if(raw==null||raw.length()>1024||!raw.matches("https://[a-zA-Z0-9.-]+(/[a-zA-Z0-9/._~+\\-]*)?"))return null;Uri u=Uri.parse(raw);return publicHttps(u)?raw:null;
 }
 private Button button(String label,Runnable action){Button b=new Button(this);b.setText(label);b.setAllCaps(false);b.setTextSize(12);b.setTextColor(fg);b.setMinWidth(0);b.setOnClickListener(v->action.run());return b;}
 private void add(LinearLayout bar,String label,Runnable action){bar.addView(button(label,action),new LinearLayout.LayoutParams(0,dp(45),1));}
 private void go(String url){if(safe(url)==null)return;approved.add(origin(Uri.parse(url)));failed=false;web.loadUrl(url);}
 private void refresh(){ArrayList<String> names=new ArrayList<>(Arrays.asList("Choose broker","Match-Trader demo only","FTM sign in"));names.addAll(favorites);ArrayAdapter<String> a=new ArrayAdapter<>(this,android.R.layout.simple_spinner_dropdown_item,names);picker.setAdapter(a);}
 private void persist(){getSharedPreferences("match-shortcuts",0).edit().putString("domains",new JSONArray(favorites).toString()).apply();refresh();}
 private void pin(){String raw=web.getUrl();if(raw==null||!publicHttps(Uri.parse(raw)))return;String url=origin(Uri.parse(raw))+"/";new AlertDialog.Builder(this).setTitle("Save broker shortcut?").setMessage(url+"\nOnly save a domain you verified with your broker.").setNegativeButton("Cancel",null).setPositiveButton("Save",(d,w)->{favorites.remove(url);favorites.add(0,url);if(favorites.size()>30)favorites.remove(30);persist();picker.setSelection(3);}).show();}
 private boolean permit(WebResourceRequest r){Uri u=r.getUrl();if(!publicHttps(u))return false;if(!r.isForMainFrame())return true;return approved.contains(origin(u));}
 @Override public void onCreate(Bundle b){super.onCreate(b);if(!initialized){WebView.setDataDirectorySuffix("fxjournal-matchterminal");initialized=true;}fg="light".equals(getIntent().getStringExtra("theme"))?0xff1e293b:0xffe9eff8;
  try{JSONArray j=new JSONArray(getSharedPreferences("match-shortcuts",0).getString("domains","[]"));for(int i=0;i<j.length()&&i<30;i++){String u=safe(j.getString(i));if(u!=null&&!favorites.contains(u))favorites.add(u);}}catch(Exception ignored){}
  LinearLayout root=new LinearLayout(this);root.setOrientation(1);root.setBackgroundColor(fg==0xff1e293b?0xffedf3fa:0xff121a2b);
  if(Build.VERSION.SDK_INT>=30){getWindow().setDecorFitsSystemWindows(false);root.setOnApplyWindowInsetsListener((v,i)->{Insets a=i.getInsetsIgnoringVisibility(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());v.setPadding(a.left,a.top,a.right,a.bottom);return i;});}
  LinearLayout bar=new LinearLayout(this);add(bar,"‹ Journal",()->finish());add(bar,"Back",()->{if(web.canGoBack())web.goBack();});add(bar,"Forward",()->{if(web.canGoForward())web.goForward();});add(bar,"Reload",()->web.reload());add(bar,"Brokers",()->go(HOME));root.addView(bar);
  LinearLayout choose=new LinearLayout(this);picker=new Spinner(this);choose.addView(picker,new LinearLayout.LayoutParams(0,dp(45),1));choose.addView(button("Open",()->{int i=picker.getSelectedItemPosition();go(i==0?HOME:i==1?DEMO:i==2?FTM:i>=3&&i-3<favorites.size()?favorites.get(i-3):HOME); }));choose.addView(button("Save",()->pin()));choose.addView(button("Remove",()->{int i=picker.getSelectedItemPosition()-3;if(i>=0&&i<favorites.size()){favorites.remove(i);persist();}}));root.addView(choose);refresh();
  address=new TextView(this);address.setTextColor(fg);address.setTextSize(12);address.setPadding(dp(10),dp(5),dp(10),0);root.addView(address);
  status=new TextView(this);status.setTextColor(fg);status.setTextSize(12);status.setPadding(dp(10),dp(5),dp(10),dp(5));root.addView(status);
  web=new WebView(this);WebSettings w=web.getSettings();w.setJavaScriptEnabled(true);w.setDomStorageEnabled(true);w.setAllowFileAccess(false);w.setAllowContentAccess(false);w.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);w.setSupportMultipleWindows(false);w.setJavaScriptCanOpenWindowsAutomatically(false);w.setSaveFormData(false);
  CookieManager.getInstance().setAcceptCookie(true);
  web.setWebChromeClient(new WebChromeClient(){@Override public void onPermissionRequest(PermissionRequest r){r.deny();}});
  web.setWebViewClient(new WebViewClient(){
   @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){Uri u=r.getUrl();if(!publicHttps(u)){status.setText("Blocked non-public or insecure address.");return true;}if(!r.isForMainFrame()||approved.contains(origin(u)))return false;
    new AlertDialog.Builder(MatchTerminalActivity.this).setTitle("Open provider domain?").setMessage(origin(u)+"\nContinue only if you recognize this broker or its official login provider.").setNegativeButton("Cancel",(d,i)->status.setText("Navigation cancelled.")).setPositiveButton("Continue",(d,i)->{approved.add(origin(u));v.loadUrl(u.toString());}).show();return true;
   }
   @Override public WebResourceResponse shouldInterceptRequest(WebView v,WebResourceRequest r){if(permit(r))return null;return new WebResourceResponse("text/plain","UTF-8",403,"Blocked",Collections.emptyMap(),new ByteArrayInputStream(new byte[0]));}
   @Override public void onPageStarted(WebView v,String u,android.graphics.Bitmap image){failed=false;Uri uri=Uri.parse(u);address.setText(publicHttps(uri)?origin(uri):"Blocked address");status.setText("Loading official page…");}
   @Override public void onReceivedError(WebView v,WebResourceRequest r,WebResourceError e){if(r.isForMainFrame()){failed=true;status.setText("Page could not load. Check your connection or use the broker’s official app.");}}
   @Override public void onReceivedHttpError(WebView v,WebResourceRequest r,WebResourceResponse e){if(r.isForMainFrame()){failed=true;status.setText("Provider returned HTTP "+e.getStatusCode()+". Try Reload.");}}
   @Override public void onPageFinished(WebView v,String u){if(!failed)status.setText("Official provider page • check the account before trading.");CookieManager.getInstance().flush();}
  });
  root.addView(web,new LinearLayout.LayoutParams(-1,0,1));setContentView(root);root.requestApplyInsets();
  String initial=safe(getIntent().getStringExtra("url"));go(initial!=null?initial:favorites.isEmpty()?HOME:favorites.get(0));
 }
 @Override public void onBackPressed(){if(web!=null&&web.canGoBack())web.goBack();else finish();}
 @Override protected void onDestroy(){if(web!=null){CookieManager.getInstance().flush();web.stopLoading();web.destroy();web=null;}super.onDestroy();}
}
