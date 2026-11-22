#!/usr/bin/env bash
# Upload this update ZIP and its SHA file to /root. No gateway/auth changes.
set -euo pipefail
cd /root
name=GeneScope2_Accounts_20261122_v5
sha256sum -c "$name.zip.sha256"
stage=$(mktemp -d /root/genescope-accounts-XXXXXX)
python3 -m zipfile -e "/root/$name.zip" "$stage"
mapfile -t ids < <(docker ps --filter label=com.docker.compose.project=genescope2 --filter label=com.docker.compose.service=web --format '{{.ID}}')
[ "${#ids[@]}" -eq 1 ] || { echo '请先核实唯一的genescope2/web服务'; exit 1; }
cid=${ids[0]}
release=$(docker inspect -f '{{ index .Config.Labels "com.docker.compose.project.working_dir" }}' "$cid")
configs=$(docker inspect -f '{{ index .Config.Labels "com.docker.compose.project.config_files" }}' "$cid")
[ -f "$release/genescope2_manifest.json" ]
IFS=',' read -r -a files <<< "$configs"
compose=(docker compose)
for f in "${files[@]}"; do [ -f "$f" ]; compose+=(-f "$f"); done
"${compose[@]}" config --quiet
echo "实际发布目录: $release"
echo "实际Compose文件: $configs"
docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Ports}}'
docker inspect -f '{{range .Mounts}}{{println .Source "->" .Destination}}{{end}}' "$cid"
account_dir=$(docker inspect "$cid" | python3 -c 'import json,sys,pathlib; m=[x["Source"] for x in json.load(sys.stdin)[0]["Mounts"] if x["Destination"]=="/app/datasets"]; assert len(m)==1; p=pathlib.Path(m[0]); assert p.name=="datasets"; print(p.parent/"accounts")')
[ ! -L "$account_dir" ]
port=$(docker inspect -f '{{(index (index .NetworkSettings.Ports "8080/tcp") 0).HostPort}}' "$cid")
api="http://127.0.0.1:$port"
python3 - "$api" <<'PY'
import json,sys,urllib.request
for path,key in [('/api/v1/experiments','items'),('/api/v1/lab/tasks','tasks')]:
    with urllib.request.urlopen(sys.argv[1]+path,timeout=20) as f: data=json.load(f)
    assert key in data,'任务接口不兼容'
    assert all(r.get('status') in {'completed','complete','failed','cancelled','interrupted'} for r in data[key]),'仍有未完成实验，等待后重试'
PY
python3 "$stage/update_accounts.py" --release "$release" --payload "$stage"
old_image=$(docker inspect -f '{{.Image}}' "$cid")
old_tag="genescope:accounts-backup-$(date -u +%Y%m%dT%H%M%SZ)"
docker image tag "$old_image" "$old_tag"
python3 - "$release" "$configs" "$account_dir" "$old_image" "$old_tag" "$api" "$stage" <<'PY'
import json,sys,pathlib,shutil,hashlib
keys=['release','compose_files','account_dir','old_image','old_image_tag','api_origin','payload']
stage=pathlib.Path(sys.argv[-1]);context=dict(zip(keys,sys.argv[1:]))
backup_dir=stage/'config-backups';backup_dir.mkdir(mode=0o700)
context['compose_backups']={}
for index,name in enumerate(sys.argv[2].split(',')):
    source=pathlib.Path(name);target=backup_dir/(str(index)+'-'+source.name)
    shutil.copy2(source,target)
    context['compose_backups'][name]={'file':str(target),'sha256':hashlib.sha256(target.read_bytes()).hexdigest()}
stage.joinpath('context.json').write_text(json.dumps(context,indent=2))
stage.joinpath('compose.accounts.json').write_text(json.dumps({'services':{'web':{'environment':{'GENESCOPE_ACCOUNT_DB':'/app/account_data/accounts.sqlite3','GENESCOPE_COOKIE_SECURE':'1','GENESCOPE_AUTH_ORIGINS':'https://47.243.232.201'},'volumes':[sys.argv[3]+':/app/account_data']}}},indent=2))
PY
compose+=(-f "$stage/compose.accounts.json")
"${compose[@]}" config --quiet
python3 "$stage/update_accounts.py" --release "$release" --payload "$stage" --apply | tee "$stage/apply-result.json"
cd "$release"
"${compose[@]}" --progress plain build web
# Quiesce old app before migration. Only the web service is stopped; gateway/data remain.
"${compose[@]}" stop web
install -d -m 0700 -o 10001 -g 10001 "$account_dir"
"${compose[@]}" run --rm --no-deps -T web python -m backend.app.accounts.manage --db /app/account_data/accounts.sqlite3 --backup "/app/account_data/backups/pre-migration-$(date -u +%Y%m%dT%H%M%SZ).sqlite3"
"${compose[@]}" up -d --no-deps --no-build web
# Wait for startup; up -d does not imply readiness.
python3 - "$api" <<'PY'
import json,sys,time,urllib.request
api=sys.argv[1]
for attempt in range(40):
    try:
        with urllib.request.urlopen(api+'/api/v1/health',timeout=5) as r: health=json.load(r)
        assert health['data']['api']=='ok' and health['data']['model_available']
        break
    except Exception:
        if attempt==39:raise SystemExit('健康检查超时；查看容器日志，按ROLLBACK.md回滚')
        time.sleep(3)
for path in ['/api/auth/me','/api/games/gene-hunter/leaderboard','/research/formal_v2_summary.json']:
    with urllib.request.urlopen(api+path,timeout=15) as r:
        assert r.status==200
        if path=='/api/auth/me':
            cookie=r.headers.get('Set-Cookie','').lower()
            assert all(x in cookie for x in ['httponly','secure','samesite=lax'])
print('API、冻结模型、账户Secure Cookie和研究资源检查通过；请继续HTTPS双用户浏览器验收')
PY
"${compose[@]}" ps
printf '\n保留的更新/回滚记录目录: %s\n' "$stage"
