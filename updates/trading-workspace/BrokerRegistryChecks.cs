// Run only in an isolated temporary directory. No broker networks or user data.
using System;
using System.IO;
using System.Collections.Generic;

internal static class BrokerRegistryChecks {
    static void Require(bool ok,string label){if(!ok)throw new Exception(label);}
    static Shell.BrokerProfile New(string name,string platform,string url){
        return new Shell.BrokerProfile{Id=Guid.NewGuid().ToString("N"),Name=name,Platform=platform,Url=url,ProfileKey=Guid.NewGuid().ToString("N")};
    }
    public static int Main(){
        string root=Path.Combine(Path.GetTempPath(),"fxj-registry-test-"+Guid.NewGuid().ToString("N"));
        try{
            Directory.CreateDirectory(root);
            File.WriteAllText(Path.Combine(root,"matchtrader-favorites.json"),"[\"https://another.example.com/\",\"https://example.com/?token=not-a-real-token\"]");
            var r=new Shell.BrokerRegistry(root,new Uri("https://match.example.com/"),new Uri("https://mt5.example.com/terminal"),false);
            Require(r.Error==null&&r.Items.Count==3,"Legacy import: three valid URLs only");
            Require(r.FindOrigin("matchtrader",new Uri("https://match.example.com/")).Count==1,"Legacy Match-Trader");
            var first=r.FindOrigin("matchtrader",new Uri("https://match.example.com/"))[0];
            Require(first.ProfileKey.Length==64,"Maintain legacy isolated profile key");
            var second=New("Account 2","matchtrader","https://match.example.com/");
            second.RestoreTab=true;r.Put(second);
            Require(first.ProfileKey!=second.ProfileKey,"Same origin, separate browser keys");
            var mt5=New("MT5 second","mt5","https://mt5.example.com/terminal");r.Put(mt5);
            Require(r.FindOrigin("mt5",new Uri(mt5.Url)).Count==2,"Multiple MT5 profiles");
            var reload=new Shell.BrokerRegistry(root,null,null,false);
            Require(reload.Error==null&&reload.Items.Count==5&&reload.Find(second.Id).RestoreTab,"Persistent tabs and profiles");
            var renamed=reload.Find(second.Id).Copy();renamed.Name="Renamed account";reload.Put(renamed);
            Require(reload.Find(second.Id).ProfileKey==second.ProfileKey,"Rename preserves identity");
            string path=Path.Combine(root,"universal-brokers.v1.json");
            string before=File.ReadAllText(path);
            var wrong=New("Unsafe URL","mt5","https://example.com/?token=test");
            try{reload.Put(wrong);throw new Exception("Invalid URL accepted");}catch(InvalidDataException){}
            var duplicate=New("Duplicate key","matchtrader","https://match.example.com/");duplicate.ProfileKey=second.ProfileKey;
            try{reload.Put(duplicate);throw new Exception("Duplicate key accepted");}catch(InvalidDataException){}
            Require(before==File.ReadAllText(path)&&reload.Items.Count==5,"Invalid writes preserve persisted data");
            reload.Remove(second.Id);Require(reload.Find(second.Id)==null&&reload.Find(first.Id)!=null,"Remove one profile only");
            var final=new Shell.BrokerRegistry(root,null,null,false);Require(final.Items.Count==4,"Removed profile stays removed");
            File.WriteAllText(path,"invalid-json");
            var corrupt=new Shell.BrokerRegistry(root,null,null,false);Require(corrupt.Error!=null,"Corrupt storage fails closed");
            try{corrupt.Put(New("New","mt5","https://mt5.example.com/"));throw new Exception("Corrupt file overwritten");}catch(IOException){}
            Require(File.ReadAllText(path)=="invalid-json","Corrupt file retained");
            Console.WriteLine("PASS: registry migration, isolated same-origin profiles, MT5 profiles, persistence, rename, invalid URL, duplicate key and removal.");
            return 0;
        }catch(Exception err){Console.Error.WriteLine("Registry check failed: "+err.Message);return 1;}
        finally{try{Directory.Delete(root,true);}catch{}}
    }
}
