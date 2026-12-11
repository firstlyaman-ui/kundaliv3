#!/bin/sh
# Build the serverless deploy bundle in ${1:-/tmp/kv3deploy}: kundali/ + vendor/ + routes/ go into lib.zip.
# Build the serverless deploy bundle in ${1:-/tmp/kv3deploy}: kundali/ + vendor/ go into lib.zip.
set -e
SRC=$(cd "$(dirname "$0")" && pwd); OUT=${1:-/tmp/kv3deploy}
rm -rf "$OUT"; mkdir -p "$OUT/web"
cp "$SRC/app.py" "$SRC/requirements.txt" "$SRC/vercel.json" "$SRC/.python-version" "$SRC/LICENSE-NOTES.md" "$OUT/"
cp "$SRC/web/index.html" "$SRC/web/tools.html" "$OUT/web/"
mkdir -p "$OUT/web/icons" && cp "$SRC"/web/icons/*.png "$OUT/web/icons/"
cd "$SRC" && python3 -c "import zipfile,pathlib,sys;z=zipfile.ZipFile(sys.argv[1],'w',zipfile.ZIP_DEFLATED,compresslevel=9);[z.write(f,str(f)) for d in ('kundali','vendor','routes') for f in sorted(pathlib.Path(d).rglob('*')) if f.is_file() and '__pycache__' not in f.parts];[z.write(f,f) for f in ('pay.py','legal.py','upi.py','LICENSE','build_deploy.sh')]" "$OUT/lib.zip"
ls -la "$OUT" "$OUT/web"
