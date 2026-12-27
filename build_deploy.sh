#!/bin/sh
# Build the serverless deploy bundle in ${1:-/tmp/kv3deploy}: kundali/ + vendor/ + routes/ go into lib.zip.
set -e
SRC=$(cd "$(dirname "$0")" && pwd); OUT=${1:-/tmp/kv3deploy}
# Never rm -rf an empty path, the filesystem root, the source tree, or a parent of it.
case "$OUT" in
  ""|/) echo "build_deploy.sh: refusing to delete '$OUT'" >&2; exit 1 ;;
esac
OUT_ABS=$(mkdir -p "$OUT" 2>/dev/null && cd "$OUT" && pwd) || { echo "build_deploy.sh: cannot use output dir '$OUT'" >&2; exit 1; }
case "$OUT_ABS" in
  /|"$SRC"|"$SRC"/*) echo "build_deploy.sh: refusing to delete '$OUT_ABS' (inside the source tree)" >&2; exit 1 ;;
esac
case "$SRC/" in
  "$OUT_ABS"/*) echo "build_deploy.sh: refusing to delete '$OUT_ABS' (it contains the source tree)" >&2; exit 1 ;;
esac
rm -rf "$OUT_ABS"; mkdir -p "$OUT_ABS/web"
cp "$SRC/app.py" "$SRC/requirements.txt" "$SRC/vercel.json" "$SRC/.python-version" "$SRC/LICENSE-NOTES.md" "$OUT_ABS/"
cp "$SRC/web/index.html" "$SRC/web/tools.html" "$SRC/web/saved_profiles.js" "$OUT_ABS/web/"
mkdir -p "$OUT_ABS/web/icons" && cp "$SRC"/web/icons/*.png "$OUT_ABS/web/icons/"
cd "$SRC" && python3 -c "import zipfile,pathlib,sys;z=zipfile.ZipFile(sys.argv[1],'w',zipfile.ZIP_DEFLATED,compresslevel=9);[z.write(f,str(f)) for d in ('kundali','vendor','routes') for f in sorted(pathlib.Path(d).rglob('*')) if f.is_file() and '__pycache__' not in f.parts];[z.write(f,f) for f in ('pay.py','legal.py','upi.py','LICENSE','build_deploy.sh')]" "$OUT_ABS/lib.zip"
ls -la "$OUT_ABS" "$OUT_ABS/web"
