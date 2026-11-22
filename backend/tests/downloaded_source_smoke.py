"""Run the actual local launcher in an isolated downloaded source tree.

Requires that `python genescope.py setup` already succeeded there. Test accounts
are created only in that isolated tree. Optional browser mode needs Playwright.
"""
import argparse
import http.cookiejar
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import uuid
import psutil


def run(root,output,python,browser_mode=False):
    root,output=root.resolve(),output.resolve()
    if root==(Path(__file__).resolve().parents[2]) and (root/'account_data/accounts.sqlite3').exists():
        raise RuntimeError('请使用隔离下载副本，不能向已有用户数据库写入测试账户')
    if (root/'account_data/accounts.sqlite3').exists():
        raise RuntimeError('验收只在尚无账户数据库的全新源码副本执行')
    output.mkdir(parents=True,exist_ok=True)
    with socket.socket() as sock:
        sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
    base=f'http://127.0.0.1:{port}'
    env=os.environ.copy()
    for key in ['GENESCOPE_ACCOUNT_DB','GENESCOPE_COOKIE_SECURE','GENESCOPE_AUTH_ORIGINS','GENESCOPE_ALLOWED_ORIGINS']:
        env.pop(key,None)
    env['PYTHONUTF8']='1'
    process=None
    log=(output/'launcher.log').open('w',encoding='utf8')
    report={'status':'running','clean_source':True,'transport':'loopback HTTP with local-only cookie policy','checks':[],'server_deployed':False}

    def start():
        nonlocal process
        process=subprocess.Popen([str(python),str(root/'genescope.py'),'--no-browser','--port',str(port)],cwd=root,env=env,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0)
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for _ in range(100):
            if process.poll() is not None:raise RuntimeError('本地启动器提前退出，请查看launcher.log')
            try:
                with opener.open(base+'/api/v1/health',timeout=2) as r:
                    health=json.load(r)
                assert health['data']['api']=='ok' and health['data']['model_available']
                return
            except (OSError,AssertionError):time.sleep(.3)
        raise RuntimeError('源码副本启动超时')

    def stop():
        if process and process.poll() is None:
            # Terminate only the launcher and its own descendants, including uvicorn.
            try:children=psutil.Process(process.pid).children(recursive=True)
            except psutil.NoSuchProcess:children=[]
            for child in reversed(children):
                try:child.terminate()
                except psutil.NoSuchProcess:pass
            _,alive=psutil.wait_procs(children,timeout=10)
            for child in alive:
                try:child.kill()
                except psutil.NoSuchProcess:pass
            try:process.wait(timeout=10)
            except subprocess.TimeoutExpired:process.terminate();process.wait(timeout=10)

    def client():
        return urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))

    def request(c,path,body=None,expected=200):
        headers={}
        if body is not None:
            _,auth=request(c,'/api/auth/me')
            headers={'Content-Type':'application/json','Origin':base,'X-CSRF-Token':auth['data']['csrf_token']}
        req=urllib.request.Request(base+path,data=None if body is None else json.dumps(body).encode(),headers=headers)
        try:
            with c.open(req,timeout=20) as r:status=r.status;payload=r.read()
        except urllib.error.HTTPError as e:status=e.code;payload=e.read()
        assert status==expected,(path,status,payload.decode(errors='replace')[:300])
        return status,json.loads(payload)

    def complete(c,count):
        _,response=request(c,'/api/games/gene-hunter/start',{},201);s=response['data'];levels=s['levels'];key=s['session_id']
        def action(kind,gene=None):
            nonlocal s
            body=dict(session_id=key,sequence=s['sequence'],level_id=s['state']['levelIndex']+1,action=kind)
            if gene:body['gene_id']=gene
            _,data=request(c,'/api/games/gene-hunter/action',body);s=data['data']
        for level in levels:
            action('start')
            genes=[g for g in level['genes'] if abs(sum(g['expressionValues'][0])/8-sum(g['expressionValues'][1])/8)>2.2][:count]
            assert len(genes)==count
            for g in genes:action('select',g['geneId'])
            action('finish');action('next')
        _,result=request(c,'/api/games/gene-hunter/finish',dict(session_id=key))
        return key,result['data']

    try:
        start()
        a,b,public=client(),client(),client()
        credentials=[]
        for i,c in enumerate([a,b]):
            name='Downloaded'+uuid.uuid4().hex[:10]
            payload=dict(username=name,email=f'{name.lower()}@example.com',password='DownloadScientific2026!',confirm_password='DownloadScientific2026!')
            request(c,'/api/auth/register',payload,201);credentials.append(payload)
            assert request(c,'/api/auth/me')[1]['data']['user']['username']==name
        report['checks'].append('actual CLI launcher, fresh default account_data, two HTTP-cookie registrations')
        keys=[]
        for c,count,expected in [(a,5,30800),(b,4,22800)]:
            key,result=complete(c,count);keys.append(key);assert result['score']==expected
            request(c,'/api/games/gene-hunter/finish',dict(session_id=key),409)
        request(b,'/api/games/gene-hunter/finish',dict(session_id=keys[0]),404)
        request(a,'/api/games/gene-hunter/finish',dict(session_id=keys[0],score=999999),422)
        board=request(public,'/api/games/gene-hunter/leaderboard')[1]['data']
        assert [r['score'] for r in board['items']]==[30800,22800]
        assert not any(s in json.dumps(board) for s in ['email','password_hash','session_id','token'])
        report['checks'].append('two five-round games, exact 30800/22800 scores, real ranking and isolation/repeat/forged-score rejection')
        static=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        for path in ['/','/games/gene-hunter','/account','/research/formal-v2','/research/manuscript.md','/research/formal_v2_summary.json']:
            with static.open(base+path,timeout=10) as r:assert r.status==200
        data=request(public,'/api/v1/datasets')[1]
        assert all(d['status']=='pending' for d in data['items'])
        boundary=uuid.uuid4().hex
        payload=(f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="synthetic_format.csv"\r\nContent-Type: text/csv\r\n\r\n'.encode()+(root/'deployment/examples/sample_input.csv').read_bytes()+f'\r\n--{boundary}--\r\n'.encode())
        with static.open(urllib.request.Request(base+'/api/v1/predict',data=payload,headers={'Content-Type':'multipart/form-data; boundary='+boundary}),timeout=30) as r:
            assert r.status==200 and json.load(r)['data']['predicted_class']
        report['checks'].append('static research assets, honest empty datasets, frozen M1 synthetic-format inference (not performance evidence)')
        if browser_mode:
            from playwright.sync_api import sync_playwright,expect
            with sync_playwright() as p:
                kwargs={'headless':True}
                edge=Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
                if edge.is_file():kwargs['executable_path']=str(edge)
                browser=p.chromium.launch(**kwargs)
                page=browser.new_page(viewport={'width':1440,'height':1000});errors=[]
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(base+'/games/gene-hunter',wait_until='networkidle')
                page.get_by_role('button',name='注册',exact=True).click()
                ui='Browser'+uuid.uuid4().hex[:10]
                page.get_by_label('用户名',exact=True).fill(ui)
                page.get_by_label('邮箱',exact=True).fill(ui.lower()+'@example.com')
                page.get_by_label('密码',exact=True).fill('DownloadScientific2026!')
                page.get_by_label('确认密码',exact=True).fill('DownloadScientific2026!')
                page.get_by_role('button',name='注册并登录',exact=True).click()
                expect(page.get_by_role('button',name='用户菜单')).to_be_visible()
                with page.expect_response(lambda r:r.url.endswith('/api/games/gene-hunter/start')) as response:
                    page.get_by_role('button',name='正式挑战',exact=True).click()
                levels=response.value.json()['data']['levels']
                for i,level in enumerate(levels):
                    expect(page.locator('.gh-game-layout')).to_have_attribute('aria-busy','false')
                    page.get_by_role('button',name='开始挑战' if i==0 else f'开始第 {i+1} 关',exact=True).click()
                    expect(page.locator('.gh-game-layout')).to_have_attribute('aria-busy','false')
                    for gene in [g for g in level['genes'] if abs(sum(g['expressionValues'][0])/8-sum(g['expressionValues'][1])/8)>2.2]:
                        with page.expect_response(lambda r:r.url.endswith('/api/games/gene-hunter/action')):
                            page.get_by_role('button',name='选择基因 '+gene['geneId'],exact=True).click()
                        expect(page.locator('.gh-game-layout')).to_have_attribute('aria-busy','false')
                    page.get_by_role('button',name='提交本关 · 揭晓排名',exact=True).click()
                    expect(page.locator('.gh-game-layout')).to_have_attribute('aria-busy','false')
                    page.get_by_role('button',name='查看挑战总结' if i==4 else '进入下一关',exact=True).click()
                expect(page.get_by_text('30,800 分 · 已校验',exact=True)).to_be_visible(timeout=15000)
                page.screenshot(path=str(output/'clean_source_game.png'),full_page=True)
                page.get_by_role('button',name='查看排行榜',exact=True).click()
                page.goto(base+'/account',wait_until='networkidle')
                expect(page.locator('#game-history')).to_contain_text('30800')
                stop();start();page.reload(wait_until='networkidle')
                expect(page.locator('#game-history')).to_contain_text('30800')
                page.screenshot(path=str(output/'clean_source_restart.png'),full_page=True)
                assert not errors,errors
                browser.close()
                report['checks'].append('real browser UI registration and five-round game on fresh HTTP source; cookie and history survived actual CLI restart')
        else:
            stop();start()
        for c,payload in zip([a,b],credentials):
            assert request(c,'/api/auth/me')[1]['data']['user']['username']==payload['username']
            assert request(c,'/api/users/me/game-history')[1]['data']['total']==1
        report['checks'].append('actual launcher+uvicorn process restart preserved separate user sessions and scores')
        report.update(status='PASS',browser_tested=browser_mode,new_training_submissions=0,raw_datasets_included=False)
    finally:
        stop();log.close()
        (output/'downloaded_source_smoke.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print(json.dumps(report,ensure_ascii=False))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--root',type=Path,required=True);parser.add_argument('--output',type=Path,required=True);parser.add_argument('--python',type=Path,default=Path(sys.executable));parser.add_argument('--browser',action='store_true')
    args=parser.parse_args();run(args.root,args.output,args.python,args.browser)
