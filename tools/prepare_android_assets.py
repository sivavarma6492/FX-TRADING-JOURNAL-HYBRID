"""Refresh Android embedded React assets from the locally built paired frontend.
Native bytecode is deliberately not replaced. Exact default release assets are preserved.
"""
import argparse, base64, hashlib, re, shutil, subprocess, tempfile
from pathlib import Path
parser=argparse.ArgumentParser(__doc__)
parser.add_argument('--publish',action='store_true',help='Replace the checked-in Android asset payload with the verified latest build')
args=parser.parse_args()
root=Path(__file__).resolve().parents[1]
frontend=root/'android/paired-frontend'
src=root/'android/assets'
dest=root/'stage/android/assets'
if dest.exists():shutil.rmtree(dest)
shutil.copytree(src,dest)
dist=frontend/'dist/assets'
bundle=next(dist.glob('*.js'));css=next(dist.glob('*.css')).read_text()
esbuild=frontend/'node_modules/esbuild/bin/esbuild'
cmd=['node',str(esbuild)] if esbuild.read_bytes()[:2]==b'#!' else [str(esbuild)]
def build(infile,outfile):
    subprocess.run([*cmd,str(infile),'--bundle','--format=iife','--target=chrome80','--minify','--outfile='+str(outfile)],check=True,cwd=frontend)
tmp=dest.parent/'paired.js';build(bundle,tmp)
p=dest/'desktop/index.html';s=p.read_text()
old=(dest/'liquid-app.css').read_text()
assert old in s
s=s.replace(old,css,1)
scripts=list(re.finditer(r'(<script[^>]*>)(.*?)(</script>)',s,re.S));assert len(scripts)==3
m=scripts[-1];s=s[:m.start(2)]+tmp.read_text().replace('</script','<\\/script')+s[m.end(2):]
hashes=["'sha256-"+base64.b64encode(hashlib.sha256(v.encode()).digest()).decode()+"'" for v in re.findall(r'<script[^>]*>(.*?)</script>',s,re.S)]
s=re.sub(r"script-src (.*?);",lambda m:"script-src "+" ".join(hashes)+";",s,count=1)
p.write_text(s,encoding='utf-8',newline='\n')
(dest/'liquid-app.css').write_text(css,encoding='utf-8',newline='\n')
for name,source in [('appearance.js','appearanceStandalone.tsx'),('theme.js','themeStandalone.ts'),('terminal.js','paperStandalone.tsx')]:build(frontend/'src'/source,dest/name)
print("Prepared modified assets in",dest)

# Verify the inline paired frontend and all inline script CSP hashes.
embedded=(dest/'desktop/index.html').read_text(encoding='utf-8')
for script in re.findall(r'<script[^>]*>(.*?)</script>',embedded,re.S):
    if "'sha256-"+base64.b64encode(hashlib.sha256(script.encode()).digest()).decode()+"'" not in embedded:
        raise RuntimeError("Embedded Android script CSP hash mismatch.")
if "Trading Command Center" not in embedded:
    raise RuntimeError("Latest command workspace missing from Android assets.")
if args.publish:
    with tempfile.TemporaryDirectory(prefix=".android-assets-",dir=src.parent) as t:
        temp=Path(t);new=temp/"next";old=temp/"previous"
        shutil.copytree(dest,new)
        src.rename(old)
        try:new.rename(src)
        except BaseException:
            old.rename(src);raise
    print("Published the verified latest Android assets.")
