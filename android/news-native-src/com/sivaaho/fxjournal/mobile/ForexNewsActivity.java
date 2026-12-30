package com.sivaaho.fxjournal.mobile;
import android.app.Activity;
import android.graphics.Insets;
import android.net.Uri;
import android.os.*;
import android.view.*;
import android.webkit.*;
import android.widget.*;
import java.io.ByteArrayInputStream;
import java.util.Collections;
import java.util.Locale;
/** Separate provider process. Never exposes the journal bridge. */
public class ForexNewsActivity extends Activity {
 private static boolean profileInitialized;
 private WebView web;private TextView status;private boolean failed;private String section;
 private int dp(int x){return Math.round(x*getResources().getDisplayMetrics().density);}
 private static boolean official(Uri u){String h=u.getHost();return "https".equals(u.getScheme())&&u.getUserInfo()==null&&(u.getPort()==-1||u.getPort()==443)&&("www.forexfactory.com".equals(h)||"forexfactory.com".equals(h)||"calendar.forexfactory.com".equals(h)||"news.forexfactory.com".equals(h));}
 private static boolean resource(Uri u){String h=u.getHost();if(h==null||!"https".equals(u.getScheme())||u.getUserInfo()!=null||(u.getPort()!=-1&&u.getPort()!=443))return false;h=h.toLowerCase(Locale.ROOT);return h.matches("[a-z0-9.-]+\\.[a-z]{2,63}")&&!h.matches(".*\\.(local|internal|localhost|lan|home|onion|invalid)$")&&!h.equals("appassets.androidplatform.net");}
 private void open(String value){section="news".equals(value)?"news":"calendar";failed=false;status.setText("Loading Forex Factory…");web.loadUrl("https://www.forexfactory.com/"+section);}
 private Button button(String title,int fg,Runnable action){Button b=new Button(this);b.setText(title);b.setAllCaps(false);b.setTextColor(fg);b.setTextSize(13);b.setMinWidth(0);b.setOnClickListener(v->action.run());return b;}
 @Override public void onCreate(Bundle b){super.onCreate(b);if(Build.VERSION.SDK_INT>=28&&!profileInitialized){WebView.setDataDirectorySuffix("fxjournal-news");profileInitialized=true;}boolean light="light".equals(getIntent().getStringExtra("theme"));int fg=light?0xff1e293b:0xffe9eff8;
 LinearLayout root=new LinearLayout(this);root.setOrientation(1);root.setBackgroundColor(light?0xffedf3fa:0xff121a2b);
 if(Build.VERSION.SDK_INT>=30){getWindow().setDecorFitsSystemWindows(false);root.setOnApplyWindowInsetsListener((v,i)->{Insets a=i.getInsetsIgnoringVisibility(WindowInsets.Type.systemBars()|WindowInsets.Type.displayCutout());v.setPadding(a.left,a.top,a.right,a.bottom);return i;});}
 LinearLayout bar=new LinearLayout(this);bar.addView(button("‹ Journal",fg,()->finish()));TextView title=new TextView(this);title.setText("Forex Factory");title.setTextColor(fg);title.setTextSize(18);title.setGravity(Gravity.CENTER);bar.addView(title,new LinearLayout.LayoutParams(0,dp(48),1));bar.addView(button("Reload",fg,()->open(section)));root.addView(bar);
 LinearLayout tabs=new LinearLayout(this);tabs.addView(button("Economic calendar",fg,()->open("calendar")),new LinearLayout.LayoutParams(0,dp(48),1));tabs.addView(button("Market news",fg,()->open("news")),new LinearLayout.LayoutParams(0,dp(48),1));root.addView(tabs);
 status=new TextView(this);status.setTextColor(fg);status.setTextSize(12);status.setPadding(dp(12),dp(5),dp(12),dp(5));root.addView(status);
 web=new WebView(this);WebSettings w=web.getSettings();w.setJavaScriptEnabled(true);w.setDomStorageEnabled(true);w.setAllowFileAccess(false);w.setAllowContentAccess(false);w.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);w.setSupportMultipleWindows(false);w.setJavaScriptCanOpenWindowsAutomatically(false);
 web.setWebChromeClient(new WebChromeClient(){@Override public void onPermissionRequest(PermissionRequest r){r.deny();}});
 web.setWebViewClient(new WebViewClient(){
 @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){if(!r.isForMainFrame())return !resource(r.getUrl());if(official(r.getUrl()))return false;failed=true;status.setText("External publisher blocked. Stay inside Forex Factory.");return true;}
 @Override public WebResourceResponse shouldInterceptRequest(WebView v,WebResourceRequest r){if((!r.isForMainFrame()||official(r.getUrl()))&&resource(r.getUrl()))return null;return new WebResourceResponse("text/plain","UTF-8",403,"Blocked",Collections.emptyMap(),new ByteArrayInputStream(new byte[0]));}
 @Override public void onPageStarted(WebView v,String u,android.graphics.Bitmap image){failed=false;status.setText("Loading Forex Factory…");}
 @Override public void onReceivedError(WebView v,WebResourceRequest r,WebResourceError e){if(r.isForMainFrame()){failed=true;status.setText("Unable to load Forex Factory. Check connection and Reload.");}}
 @Override public void onReceivedHttpError(WebView v,WebResourceRequest r,WebResourceResponse e){if(r.isForMainFrame()){failed=true;status.setText("Forex Factory HTTP "+e.getStatusCode()+". Try Reload.");}}
 @Override public void onPageFinished(WebView v,String u){if(!failed)status.setText("Official Forex Factory • verify release times and figures.");}
 });root.addView(web,new LinearLayout.LayoutParams(-1,0,1));setContentView(root);root.requestApplyInsets();open(b==null?getIntent().getStringExtra("section"):b.getString("section"));}
 @Override protected void onSaveInstanceState(Bundle b){b.putString("section",section);super.onSaveInstanceState(b);}
 @Override public void onBackPressed(){if(web!=null&&web.canGoBack())web.goBack();else finish();}
 @Override protected void onDestroy(){if(web!=null){web.stopLoading();web.destroy();web=null;}super.onDestroy();}
}
