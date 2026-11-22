import json
import secrets
import sqlite3
from typing import Literal
from fastapi import APIRouter, Depends, Query, Request, Response
from pydantic import BaseModel, ConfigDict, Field
from . import game
from .security import (csrf, digest, fail, hash_password, new_session, normalize_email,
    normalize_username, password, rate, session, user_view, verify_password)

router = APIRouter(tags=['Accounts and verified Gene Hunter'])


class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid', strict=True)


class Register(Strict):
    username: str = Field(max_length=100)
    email: str = Field(max_length=300)
    password: str = Field(max_length=128)
    confirm_password: str = Field(max_length=128)


class Login(Strict):
    email: str = Field(max_length=300)
    password: str = Field(max_length=128)


class Empty(Strict):
    pass


class Finish(Strict):
    session_id: str = Field(min_length=20,max_length=100)


class Action(Finish):
    sequence: int = Field(ge=0,le=500)
    level_id: int = Field(ge=1,le=5)
    action: Literal['start','select','finish','next']
    gene_id: str | None = Field(default=None,max_length=40)


def ok(data):
    return dict(status='available',data=data)


@router.get('/api/auth/me')
def me(request: Request, response: Response):
    raw,row = session(request)
    token = digest(raw+':csrf') if row else new_session(request,response)
    response.headers['Cache-Control']='no-store'
    return ok(dict(user=user_view(row),csrf_token=token))


@router.post('/api/auth/register',dependencies=[Depends(csrf)],status_code=201)
def register(body: Register, request: Request, response: Response):
    rate(request,'register-ip',request.client.host if request.client else 'unknown',30)
    email=normalize_email(body.email)
    username,key=normalize_username(body.username)
    password(body.password,body.confirm_password)
    hashed=hash_password(body.password)
    store=request.app.state.accounts
    user=secrets.token_urlsafe(18)
    try:
        with store.transaction() as db:
            db.execute('INSERT INTO users VALUES(?,?,?,?,?,?,?,?)',(user,username,key,email,hashed,'dna',store.clock(),store.clock()))
    except sqlite3.IntegrityError:
        fail(409,'account_exists','用户名或邮箱已被使用')
    token=new_session(request,response,user)
    _,row=session_from_user(store,user)
    return ok(dict(user=user_view(row),csrf_token=token,message='注册成功，已登录'))


def session_from_user(store,user):
    with store.transaction() as db:
        row=db.execute('SELECT id AS user_id,username,email,avatar,created_at AS joined_at FROM users WHERE id=?',(user,)).fetchone()
    return None,row


@router.post('/api/auth/login',dependencies=[Depends(csrf)])
def login(body: Login, request: Request, response: Response):
    email=normalize_email(body.email)
    rate(request,'login-email',email,8)
    rate(request,'login-ip',request.client.host if request.client else 'unknown',120)
    store=request.app.state.accounts
    with store.transaction() as db:
        user=db.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone()
    if not verify_password(user['password_hash'] if user else None,body.password):
        fail(401,'invalid_credentials','邮箱或密码不正确')
    token=new_session(request,response,user['id'])
    _,row=session_from_user(store,user['id'])
    return ok(dict(user=user_view(row),csrf_token=token))


@router.post('/api/auth/logout',dependencies=[Depends(csrf)])
def logout(body: Empty,request: Request,response: Response):
    token=new_session(request,response)
    return ok(dict(user=None,csrf_token=token,message='已退出登录'))


def owner_row(db,key,user,now):
    row=db.execute('SELECT * FROM game_sessions WHERE id=? AND user_id=?',(key,user)).fetchone()
    if row is None:
        fail(404,'session_not_found','找不到此账户的游戏局')
    if row['status']!='active':
        fail(409,'session_closed','此游戏局已结束，不能重复结算')
    if now>=row['expires_at']:
        fail(409,'session_expired','此挑战已超过30分钟有效期，请重新开始')
    return row


@router.post('/api/games/gene-hunter/start',dependencies=[Depends(csrf)],status_code=201)
def start(body: Empty,request: Request):
    _,user=session(request,True)
    rate(request,'game-start',user['user_id'],20,3600000)
    store=request.app.state.accounts
    key=secrets.token_urlsafe(24)
    config=game.challenge()
    state=game.initial(config['levels'])
    now=store.clock()
    with store.transaction() as db:
        # One active run per user; a new challenge explicitly abandons an old one.
        db.execute("UPDATE game_sessions SET status='abandoned',finished_at=? WHERE user_id=? AND status='active'",(now,user['user_id']))
        db.execute('INSERT INTO game_sessions VALUES(?,?,?, ?,NULL,?,?,?,0,?)',(key,user['user_id'],'gene_hunter',now,'active',json.dumps(config),json.dumps(state),now+1800000))
        row=db.execute('SELECT * FROM game_sessions WHERE id=?',(key,)).fetchone()
    return ok(game.public_session(row,now))


@router.get('/api/games/gene-hunter/session/{key}')
def recover(key: str,request: Request):
    _,user=session(request,True)
    store=request.app.state.accounts
    with store.transaction() as db:
        row=db.execute('SELECT * FROM game_sessions WHERE id=? AND user_id=?',(key,user['user_id'])).fetchone()
        if row is None:
            fail(404,'session_not_found','找不到此账户的游戏局')
        if row['status']!='completed':
            row=owner_row(db,key,user['user_id'],store.clock())
        result=game.public_session(row,store.clock())
        if row['status']=='completed':
            result['settlement']=dict(db.execute('SELECT score,accuracy,duration_ms FROM game_scores WHERE session_id=?',(key,)).fetchone())
            result['settlement']['stats']=game.stats(db,user['user_id'],store.clock())
    return ok(result)


@router.post('/api/games/gene-hunter/action',dependencies=[Depends(csrf)])
def action(body: Action,request: Request):
    _,user=session(request,True)
    rate(request,'game-action',user['user_id'],180,60000)
    store=request.app.state.accounts
    now=store.clock()
    with store.transaction() as db:
        row=owner_row(db,body.session_id,user['user_id'],now)
        state=json.loads(row['state'])
        config=json.loads(row['challenge_config'])
        if row['sequence']!=body.sequence or state['levelIndex']+1!=body.level_id:
            fail(409,'sequence_conflict','操作版本不一致，请恢复当前挑战')
        if body.action!='select' and body.gene_id is not None:
            fail(422,'invalid_action','只有选择操作可以指定基因')
        next_state=game.transition(state,config['levels'],body.action,body.gene_id,now)
        db.execute('UPDATE game_sessions SET state=?,sequence=sequence+1 WHERE id=?',(json.dumps(next_state),body.session_id))
        db.execute('INSERT INTO game_events VALUES(?,?,?,?,?,?)',(body.session_id,body.sequence,body.action,body.level_id,body.gene_id,now))
        row=db.execute('SELECT * FROM game_sessions WHERE id=?',(body.session_id,)).fetchone()
    return ok(game.public_session(row,now))


@router.post('/api/games/gene-hunter/finish',dependencies=[Depends(csrf)])
def finish(body: Finish,request: Request):
    _,user=session(request,True)
    rate(request,'game-finish',user['user_id'],30,60000)
    store=request.app.state.accounts
    now=store.clock()
    with store.transaction() as db:
        row=owner_row(db,body.session_id,user['user_id'],now)
        state=json.loads(row['state'])
        levels=json.loads(row['challenge_config'])['levels']
        replay=game.initial(levels)
        previous=row['started_at']
        events=db.execute('SELECT * FROM game_events WHERE session_id=? ORDER BY sequence',(body.session_id,)).fetchall()
        for index,event in enumerate(events):
            if event['sequence']!=index or event['received_at']<previous or event['level_id']!=replay['levelIndex']+1:
                fail(409,'verification_failed','游戏操作记录校验失败')
            replay=game.transition(replay,levels,event['action'],event['gene_id'],event['received_at'])
            previous=event['received_at']
        if replay!=state or state['phase']!='complete' or len(state['history'])!=5:
            fail(409,'incomplete_game','请先完成全部5关并查看挑战总结')
        count=sum(len(r['selections']) for r in state['history'])
        correct=sum(r['hits'] for r in state['history'])
        score_id=secrets.token_urlsafe(18)
        db.execute('INSERT INTO game_scores VALUES(?,?,?,?,?,?,?,?,?,?,?)',(score_id,user['user_id'],body.session_id,'gene_hunter',state['totalScore'],correct/count if count else 0,state['durationMs'],max(r['bestCombo'] for r in state['history']),correct,now,'verified'))
        db.execute("UPDATE game_sessions SET status='completed',finished_at=? WHERE id=?",(now,body.session_id))
        result=dict(db.execute('SELECT * FROM game_scores WHERE id=?',(score_id,)).fetchone())
        result.update(stats=game.stats(db,user['user_id'],now))
    return ok(result)


@router.get('/api/games/gene-hunter/leaderboard')
def leaderboard(request: Request,scope: Literal['all','week']='all',page: int=Query(1,ge=1,le=100000),page_size: int=Query(10,ge=1,le=50)):
    _,user=session(request)
    store=request.app.state.accounts
    with store.transaction() as db:
        result=game.leaderboard(db,store.clock(),scope,user['user_id'] if user else None,page,page_size)
    return ok(result)


@router.get('/api/games/gene-hunter/my-stats')
def my_stats(request: Request):
    _,user=session(request,True)
    store=request.app.state.accounts
    with store.transaction() as db:
        result=game.stats(db,user['user_id'],store.clock())
    return ok(result)


@router.get('/api/users/me/game-history')
def history(request: Request,page: int=Query(1,ge=1,le=100000),page_size: int=Query(10,ge=1,le=50)):
    _,user=session(request,True)
    with request.app.state.accounts.transaction() as db:
        rows=db.execute('SELECT id,score,accuracy,duration_ms,max_combo,correct_count,played_at,verification_status FROM game_scores WHERE user_id=? ORDER BY played_at DESC,id LIMIT ? OFFSET ?',(user['user_id'],page_size,(page-1)*page_size)).fetchall()
        total=db.execute('SELECT COUNT(*) FROM game_scores WHERE user_id=?',(user['user_id'],)).fetchone()[0]
    return ok(dict(items=[dict(r) for r in rows],total=total,page=page,page_size=page_size))
