#!/usr/bin/env bash
set -euo pipefail
stage=${1:?请传入部署输出的实际/root/genescope-accounts-XXXXXX目录}
[ -f "$stage/context.json" ] && [ -f "$stage/apply-result.json" ]
release=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["release"])' "$stage/context.json")
backup=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["backup"])' "$stage/apply-result.json")
configs=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["compose_files"])' "$stage/context.json")
old_image=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["old_image"])' "$stage/context.json")
IFS=',' read -r -a files <<< "$configs"
compose=(docker compose)
for f in "${files[@]}"; do [ -f "$f" ]; compose+=(-f "$f"); done
"${compose[@]}" stop web
python3 "$stage/update_accounts.py" --release "$release" --rollback "$backup"
# Use the preserved exact old image without network rebuild. Leave account DB intact.
python3 - "$stage" "$old_image" <<'PY'
import json,sys,pathlib
pathlib.Path(sys.argv[1],'compose.rollback.json').write_text(json.dumps({'services':{'web':{'image':sys.argv[2]}}}))
PY
compose+=(-f "$stage/compose.rollback.json")
cd "$release"
"${compose[@]}" up -d --no-deps --no-build web
"${compose[@]}" ps
echo '旧代码与镜像已恢复。账户数据库及备份保留；若旧版本无账户功能，成绩将在再次升级后可见。按UPDATE.md继续健康检查。'
