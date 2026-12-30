package com.sivaaho.fxjournal.mobile;
import android.os.Bundle;
import android.content.Intent;
import android.view.*;
import android.webkit.*;
public class NewsEnabledActivity extends MainActivity {
 private WebView journal;private boolean refreshed;
 private static boolean trusted(String url){return url!=null&&url.startsWith("https://appassets.androidplatform.net/");}
 private static WebView find(View v){if(v instanceof WebView)return (WebView)v;if(v instanceof ViewGroup){ViewGroup g=(ViewGroup)v;for(int i=0;i<g.getChildCount();i++){WebView w=find(g.getChildAt(i));if(w!=null)return w;}}return null;}
 @Override public void onCreate(Bundle state){super.onCreate(state);journal=find(getWindow().getDecorView());if(journal==null)return;journal.addJavascriptInterface(new NewsBridge(),"JournalNews");
 journal.postDelayed(()->{if(journal!=null&&!isFinishing()&&trusted(journal.getUrl()))journal.evaluateJavascript("typeof JournalNews==='object' && typeof JournalNews.open==='function'",value->{if(!"true".equals(value)&&!refreshed&&journal!=null&&trusted(journal.getUrl())){refreshed=true;journal.reload();}});},1000);}
 public final class NewsBridge {
 @JavascriptInterface public void openMatchTerminal(String url,String theme){runOnUiThread(()->{if(journal==null||isFinishing()||!trusted(journal.getUrl()))return;if(android.os.Build.VERSION.SDK_INT<28){android.widget.Toast.makeText(NewsEnabledActivity.this,"Match-Trader viewer requires Android 9 or newer.",android.widget.Toast.LENGTH_LONG).show();return;}Intent i=new Intent(NewsEnabledActivity.this,MatchTerminalActivity.class);i.putExtra("url",url);i.putExtra("theme","light".equals(theme)?"light":"dark");startActivity(i);});}

 @JavascriptInterface public void open(String section,String theme){if(!"calendar".equals(section)&&!"news".equals(section))return;runOnUiThread(()->{if(journal==null||isFinishing()||!trusted(journal.getUrl()))return;if(android.os.Build.VERSION.SDK_INT<28){android.widget.Toast.makeText(NewsEnabledActivity.this,"News viewer requires Android 9 or newer.",android.widget.Toast.LENGTH_LONG).show();return;}Intent i=new Intent(NewsEnabledActivity.this,ForexNewsActivity.class);i.putExtra("section",section);i.putExtra("theme","light".equals(theme)?"light":"dark");startActivity(i);});}}
 @Override protected void onDestroy(){if(journal!=null){journal.removeJavascriptInterface("JournalNews");journal=null;}super.onDestroy();}
}
