"""Export Git-tracked checkout files only, without the .git directory."""
import argparse,subprocess
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED

parser=argparse.ArgumentParser(__doc__)
parser.add_argument("output",type=Path)
args=parser.parse_args()
root=Path(__file__).resolve().parents[1]
files=subprocess.check_output(["git","ls-files","-z"],cwd=root).decode("utf-8").rstrip("\0").split("\0")
output=args.output.resolve()
output.parent.mkdir(parents=True,exist_ok=True)
for name in files:
    p=root/name
    if not p.is_file() or p.is_symlink():raise SystemExit("Missing or nonregular tracked file: "+name)
    if p.suffix.lower() in (".db",".sqlite",".sqlite3",".jks",".keystore",".pfx",".key",".pem",".apk",".aab") or p.name==".env":raise SystemExit("Refusing possible private/build file: "+name)
with ZipFile(output,"w",ZIP_DEFLATED,compresslevel=6) as z:
    for name in files:z.write(root/name,Path("FX-Trading-Journal")/name)
with ZipFile(output) as z:
    assert z.testzip() is None
print(f"Verified {len(files)} tracked project files: {output}")
