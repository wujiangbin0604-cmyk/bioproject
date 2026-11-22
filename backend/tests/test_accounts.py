"""Isolated real HTTP/cookie/SQL/replay tests; never create production accounts."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import sqlite3
import pytest
from fastapi.testclient import TestClient
from backend.app.main import create_app
from backend.app.accounts.db import Database
from backend.app.accounts.game import week_bounds, leaderboard

ORIGIN='https://testserver'
PASSWORD='ScientificGame2026!'


@pytest.fixture
def env(tmp_path,monkeypatch):
    monkeypatch.setenv('GENESCOPE_AUTH_ORIGINS',ORIGIN)
    monkeypatch.setenv('GENESCOPE_COOKIE_SECURE','1')
    monkeypatch.setenv('GENESCOPE_ACCOUNT_DB',str(tmp_path/'accounts.sqlite3'))
    app=create_app(tmp_path)
    clock=[int(datetime(2026,11,22,12,tzinfo=timezone.utc).timestamp()*1000)]
    app.state.accounts.clock=lambda:clock[0]
    return app,clock,tmp_path


def client(env):
    return TestClient(env[0],base_url=ORIGIN)


def post(c,path,data):
    csrf=c.get('/api/auth/me').json()['data']['csrf_token']
    return c.post(path,json=data,headers={'Origin':ORIGIN,'X-CSRF-Token':csrf})


def signup(c,name='Researcher',email='user@example.com'):
    return post(c,'/api/auth/register',dict(username=name,email=email,password=PASSWORD,confirm_password=PASSWORD))


def action(c,s,kind,gene=None):
    data=dict(session_id=s['session_id'],sequence=s['sequence'],level_id=s['state']['levelIndex']+1,action=kind)
    if gene is not None:data['gene_id']=gene
    return post(c,'/api/games/gene-hunter/action',data)


def completed(c,env,high=True):
    s=post(c,'/api/games/gene-hunter/start',{}).json()['data']
    for i in range(5):
        s=action(c,s,'start').json()['data']
        with env[0].state.accounts.transaction() as db:
            level=json.loads(db.execute('SELECT challenge_config FROM game_sessions WHERE id=?',(s['session_id'],)).fetchone()[0])['levels'][i]
        genes=[g['geneId'] for g in level['genes'] if g['discriminativeScore']>=.8] if high else []
        for gene in genes:
            env[1][0]+=100
            result=action(c,s,'select',gene)
            assert result.status_code==200,result.text
            s=result.json()['data']
        env[1][0]+=1000
        s=action(c,s,'finish').json()['data']
        s=action(c,s,'next').json()['data']
    return s


def test_registration_normalization_hash_cookie_and_rotation(env):
    c=client(env)
    pre=c.get('/api/auth/me')
    old=c.cookies.get('__Host-genescope_session')
    assert all(s in pre.headers['set-cookie'].lower() for s in ['httponly','secure','samesite=lax','path=/'])
    response=signup(c,email=' User@EXAMPLE.COM ')
    assert response.status_code==201,response.text
    assert response.json()['data']['user']['email']=='user@example.com'
    assert c.cookies.get('__Host-genescope_session')!=old
    assert c.get('/api/auth/me').json()['data']['user']['username']=='Researcher'
    with env[0].state.accounts.transaction() as db:
        user=db.execute('SELECT * FROM users').fetchone()
        assert user['password_hash'].startswith('$argon2id$') and PASSWORD not in user['password_hash']
        assert not db.execute('SELECT 1 FROM auth_sessions WHERE token_hash=?',(__import__('hashlib').sha256(old.encode()).hexdigest(),)).fetchone()


@pytest.mark.parametrize('field,value',[('username','a'),('username','<script>'),('email','bad'),('password','short'),('confirm_password','different')])
def test_invalid_registration(env,field,value):
    c=client(env)
    data=dict(username='Researcher',email='user@example.com',password=PASSWORD,confirm_password=PASSWORD)
    data[field]=value
    assert post(c,'/api/auth/register',data).status_code==422


@pytest.mark.parametrize('name,email',[('researcher','other@example.com'),('Different','USER@example.com')])
def test_duplicate_username_or_email(env,name,email):
    c=client(env);assert signup(c).status_code==201
    assert signup(client(env),name,email).status_code==409


def test_login_logout_expiry_and_session_restart(env):
    c=client(env);signup(c)
    raw=c.cookies.get('__Host-genescope_session')
    assert post(c,'/api/auth/logout',{}).status_code==200
    assert c.get('/api/auth/me').json()['data']['user'] is None
    attacker=client(env);attacker.cookies.set('__Host-genescope_session',raw)
    assert attacker.get('/api/auth/me').json()['data']['user'] is None
    assert post(c,'/api/auth/login',dict(email='user@example.com',password='incorrect123456')).status_code==401
    assert post(c,'/api/auth/login',dict(email='user@example.com',password=PASSWORD)).status_code==200
    env[0].state.accounts=Database(env[2]/'accounts.sqlite3',clock=lambda:env[1][0])
    assert c.get('/api/auth/me').json()['data']['user'] is not None
    env[1][0]+=7*24*3600000+1
    assert c.get('/api/auth/me').json()['data']['user'] is None


def test_csrf_origin_and_rate_limit(env):
    c=client(env);c.get('/api/auth/me')
    payload=dict(email='absent@example.com',password=PASSWORD)
    assert c.post('/api/auth/login',json=payload).status_code==403
    token=c.get('/api/auth/me').json()['data']['csrf_token']
    assert c.post('/api/auth/login',json=payload,headers={'Origin':'https://evil.example','X-CSRF-Token':token}).status_code==403
    assert c.post('/api/auth/login',json=payload,headers={'Origin':ORIGIN,'X-CSRF-Token':'forged'}).status_code==403
    for _ in range(8):assert post(c,'/api/auth/login',payload).status_code==401
    assert post(c,'/api/auth/login',payload).status_code==429


def test_unauthenticated_cannot_start_or_finish(env):
    c=client(env)
    for path,body in [('/api/games/gene-hunter/start',{}),('/api/games/gene-hunter/finish',{'session_id':'x'*32})]:
        assert post(c,path,body).status_code==401


def test_normal_replay_isolation_public_privacy_and_duplicate_finish(env):
    a,b=client(env),client(env)
    signup(a,'Alice','a@example.com');signup(b,'Bob','b@example.com')
    s=completed(a,env)
    assert post(b,'/api/games/gene-hunter/finish',{'session_id':s['session_id']}).status_code==404
    response=post(a,'/api/games/gene-hunter/finish',{'session_id':s['session_id']})
    assert response.status_code==200,response.text
    data=response.json()['data']
    assert data['score']==30800 and data['accuracy']==1 and data['correct_count']==25 and data['max_combo']==5
    assert post(a,'/api/games/gene-hunter/finish',{'session_id':s['session_id']}).status_code==409
    assert b.get('/api/users/me/game-history').json()['data']['total']==0
    assert a.get('/api/users/me/game-history').json()['data']['total']==1
    public=client(env).get('/api/games/gene-hunter/leaderboard').json()
    assert public['data']['total']==1
    assert not any(word in json.dumps(public) for word in ['email','password_hash','token','session_id'])
    env[0].state.accounts=Database(env[2]/'accounts.sqlite3',clock=lambda:env[1][0])
    assert a.get('/api/games/gene-hunter/my-stats').json()['data']['best_score']==30800


def test_challenge_secrets_sequence_expiry_and_forged_score(env):
    c=client(env);signup(c)
    s=post(c,'/api/games/gene-hunter/start',{}).json()['data']
    assert all(g['discriminativeScore']==0 and not g['isHighValue'] for lv in s['levels'] for g in lv['genes'])
    assert action(c,s,'select','EGFR').status_code==409
    playing=action(c,s,'start').json()['data']
    assert action(c,s,'start').status_code==409
    assert action(c,playing,'select','FORGED').status_code==422
    gene=playing['levels'][0]['genes'][0]['geneId']
    current=action(c,playing,'select',gene).json()['data']
    assert action(c,current,'select',gene).status_code==422
    assert post(c,'/api/games/gene-hunter/finish',{'session_id':s['session_id'],'score':99999999}).status_code==422
    assert post(c,'/api/games/gene-hunter/finish',{'session_id':s['session_id']}).status_code==409
    env[1][0]+=60000
    assert action(c,current,'select',playing['levels'][0]['genes'][1]['geneId']).status_code==409
    assert action(c,current,'finish').status_code==200
    env[1][0]+=1800000
    assert c.get('/api/games/gene-hunter/session/'+s['session_id']).status_code==409


def test_concurrent_finish_only_one_score_and_sql_backup(env):
    c=client(env);signup(c)
    s=completed(c,env,False)
    token=c.get('/api/auth/me').json()['data']['csrf_token']
    def finish(_):
        other=client(env);other.cookies.update(c.cookies)
        return other.post('/api/games/gene-hunter/finish',json={'session_id':s['session_id']},headers={'Origin':ORIGIN,'X-CSRF-Token':token}).status_code
    with ThreadPoolExecutor(2) as pool:assert sorted(pool.map(finish,range(2)))==[200,409]
    backup=env[2]/'backup.sqlite3'
    env[0].state.accounts.backup(backup)
    with sqlite3.connect(backup) as db:assert db.execute('SELECT COUNT(*) FROM game_scores').fetchone()[0]==1
    with pytest.raises(FileExistsError):env[0].state.accounts.backup(backup)


def test_best_per_user_ties_pagination_and_week_boundary(env):
    a,b=client(env),client(env);signup(a,'Alice','a@example.com');signup(b,'Bob','b@example.com')
    ids=[a.get('/api/auth/me').json()['data']['user']['id'],b.get('/api/auth/me').json()['data']['user']['id']]
    now=env[1][0];start,end=week_bounds(now)
    assert datetime.fromtimestamp(start/1000,timezone.utc).weekday()==6 # Sunday16UTC = Monday00China
    assert end-start==7*24*3600000
    rows=[('a0',ids[0],999,100,start-1),('a1',ids[0],100,100,start),('a2',ids[0],100,80,start+1),('b1',ids[1],100,80,start+2),('b2',ids[1],9999,1,end)]
    with env[0].state.accounts.transaction() as db:
        for key,user,score,duration,played in rows:
            db.execute('INSERT INTO game_sessions VALUES(?,?,?, ?,?, ?,?,?,?,?)',(key,user,'gene_hunter',played,played,'completed','{}','{}',0,played+1))
            db.execute('INSERT INTO game_scores VALUES(?,?,?,?,?,?,?,?,?,?,?)',(key,user,key,'gene_hunter',score,1,duration,1,1,played,'verified'))
        weekly=leaderboard(db,now,'week',ids[1],page=1,page_size=1)
        assert weekly['total']==2 and weekly['items'][0]['user_id']==ids[0] and weekly['items'][0]['duration_ms']==80
        assert weekly['my_rank']['rank']==2
        assert leaderboard(db,now,'week',ids[1],page=2,page_size=1)['items'][0]['user_id']==ids[1]
        assert leaderboard(db,now,'all',None)['items'][0]['score']==999


def test_migration_checksum_mismatch_refuses_database(env):
    with env[0].state.accounts.transaction() as db:db.execute("UPDATE schema_migrations SET checksum='tampered'")
    with pytest.raises(RuntimeError,match='迁移'):Database(env[2]/'accounts.sqlite3')


@pytest.mark.parametrize('order',[(False,True),(True,False)])
def test_multiple_runs_keep_only_best_but_preserve_both_history_records(env,order):
    c=client(env);signup(c)
    for high in order:
        s=completed(c,env,high)
        assert post(c,'/api/games/gene-hunter/finish',{'session_id':s['session_id']}).status_code==200
    stats=c.get('/api/games/gene-hunter/my-stats').json()['data']
    assert stats['best_score']==30800 and stats['valid_games']==2
    board=c.get('/api/games/gene-hunter/leaderboard').json()['data']
    assert board['total']==1 and board['items'][0]['score']==30800
    assert c.get('/api/users/me/game-history').json()['data']['total']==2
