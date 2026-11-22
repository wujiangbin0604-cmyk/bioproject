"""Original five-round scoring, with server clocks and freshly shuffled teaching challenges."""
import copy
from datetime import datetime, timedelta, timezone
import json
import math
import random
import secrets
from .security import fail

NAMES = [
['EGFR','ACTB','MUC1','SLC2A1','VIM','KRT19','GAPDH','EPCAM','B2M','RPLP0','CDH1','TUBB'],
['ESR1','RPS18','FOXA1','GATA3','MKI67','HPRT1','PGR','ERBB2','BCL2','LDHA','RPL13A','STAT3'],
['ALB','AFP','GPC3','ACTB','CYP3A4','KRT8','GAPDH','APOA1','VEGFA','RPLP0','MET','HIF1A'],
['NKX2-1','SFTPC','RPS18','KRT5','TP63','VIM','SOX2','B2M','CD44','KRT14','TUBB','JUN'],
['PAX8','CA9','ACTB','VHL','KRT7','GAPDH','SLC34A1','VEGFA','HPRT1','EGLN3','MET','B2M']]
SCORES = [[.91,.12,.88,.86,.47,.94,.10,.89,.61,.28,.72,.35], [.95,.18,.89,.92,.67,.23,.87,.90,.58,.46,.13,.38], [.93,.87,.91,.16,.85,.63,.11,.90,.74,.32,.48,.41], [.94,.90,.22,.88,.92,.55,.71,.31,.43,.86,.19,.64], [.93,.96,.15,.68,.87,.21,.90,.56,.33,.89,.49,.74]]
TITLES = ['初识表达差异','寻找双向信号','穿过噪声','细微之处','关键特征猎手']


def challenge():
    rng = random.Random(secrets.randbits(256))
    levels = []
    for index, names in enumerate(NAMES):
        scores = SCORES[index].copy()
        rng.shuffle(scores)
        genes = []
        for name, score in zip(names, scores):
            separation, noise = (1.45,.32) if score >= .8 else (.65,.66) if score >= .5 else (.08,1.2)
            direction = rng.choice([-1,1]) if index else 1
            values = [[round(max(-2,min(2,sign*direction*separation+rng.uniform(-noise,noise))),2) for _ in range(8)] for sign in [1,-1]]
            genes.append(dict(geneId=name, discriminativeScore=score, expressionValues=values, isHighValue=score>=.8))
        rng.shuffle(genes)
        levels.append(dict(levelId=index+1,title=TITLES[index],classAName='模拟类别 A',classBName='模拟类别 B',description='寻找组内相近、组间不同的行。合成教学表达不代表真实基因生物学效应。',genes=genes,topRankedGenes=[g['geneId'] for g in sorted(genes,key=lambda g:-g['discriminativeScore'])[:5]],timeLimit=60-index*5,targetHits=5,source='synthetic'))
    return dict(rules_version=1, levels=levels)


def initial(levels):
    return dict(phase='ready', levelIndex=0, deadline=None, remainingMs=levels[0]['timeLimit']*1000,totalScore=0,roundScore=0,combo=0,bestCombo=0,selections={},feedback=None,history=[],durationMs=0,roundStarted=None)


def transition(state, levels, kind, gene_id, now):
    state = copy.deepcopy(state)
    level = levels[state['levelIndex']]
    phase = state['phase']
    if kind == 'start' and phase == 'ready':
        state.update(phase='playing',deadline=now+level['timeLimit']*1000,roundStarted=now)
    elif kind == 'select' and phase == 'playing':
        if now >= state['deadline']:
            fail(409,'round_expired','本关时间已到，请提交本关')
        gene = next((g for g in level['genes'] if g['geneId']==gene_id),None)
        if not gene or gene_id in state['selections']:
            fail(422,'invalid_selection','题目不存在或该基因已经选择')
        score = gene['discriminativeScore']
        hit = 'high' if score >= .8 else 'medium' if score >= .5 else 'low'
        combo = state['combo']+1 if hit=='high' else 0
        multiplier = 2 if combo>=4 else 1.5 if combo==3 else 1.2 if combo==2 else 1
        points = math.floor(800*multiplier+.5) if hit=='high' else 300 if hit=='medium' else 0
        result = dict(kind=hit,points=points,combo=combo)
        state['selections'][gene_id] = result
        state.update(totalScore=state['totalScore']+points,roundScore=state['roundScore']+points,combo=combo,bestCombo=max(combo,state['bestCombo']),remainingMs=state['deadline']-now,feedback=dict(id=len(state['selections']),geneId=gene_id,**result))
    elif kind == 'finish' and phase == 'playing':
        hits = sum(g['kind']=='high' for g in state['selections'].values())
        stars = 3 if hits>=level['targetHits'] else 2 if hits>=math.ceil(level['targetHits']*.6) else 1 if hits else 0
        elapsed = min(level['timeLimit']*1000,max(0,now-state['roundStarted']))
        state['history'].append(dict(levelId=level['levelId'],score=state['roundScore'],hits=hits,stars=stars,bestCombo=state['bestCombo'],selections=state['selections']))
        state.update(phase='review',deadline=None,remainingMs=0,feedback=None,durationMs=state['durationMs']+elapsed)
    elif kind == 'next' and phase == 'review':
        if state['levelIndex']==len(levels)-1:
            state['phase']='complete'
        else:
            next_index = state['levelIndex']+1
            keep = {key:state[key] for key in ['totalScore','history','durationMs']}
            state = {**initial(levels),**keep,'levelIndex':next_index,'remainingMs':levels[next_index]['timeLimit']*1000}
    else:
        fail(409,'invalid_action','操作顺序不合法，请恢复当前挑战后重试')
    return state


def public_session(row, now):
    config, state = json.loads(row['challenge_config']), json.loads(row['state'])
    levels = copy.deepcopy(config['levels'])
    completed = {r['levelId'] for r in state['history']}
    for level in levels:
        if level['levelId'] not in completed:
            level['topRankedGenes']=[]
            for gene in level['genes']:
                gene['discriminativeScore']=0
                gene['isHighValue']=False
    return dict(session_id=row['id'],sequence=row['sequence'],server_now=now,expires_at=row['expires_at'],status=row['status'],state=state,levels=levels)


def week_bounds(now):
    local = datetime.fromtimestamp(now/1000, timezone(timedelta(hours=8)))
    monday = (local-timedelta(days=local.weekday())).replace(hour=0,minute=0,second=0,microsecond=0)
    return int(monday.timestamp()*1000), int((monday+timedelta(days=7)).timestamp()*1000)


def leaderboard(db, now, scope, viewer, page=1, page_size=10):
    start, end = week_bounds(now) if scope=='week' else (0, now+1)
    sql = '''WITH best AS (
      SELECT s.*,ROW_NUMBER() OVER(PARTITION BY user_id ORDER BY score DESC,duration_ms,played_at,id) AS personal
      FROM game_scores s WHERE verification_status='verified' AND played_at>=? AND played_at<?),
      ranked AS (SELECT b.*,u.username,u.avatar,ROW_NUMBER() OVER(ORDER BY score DESC,duration_ms,played_at,b.id) AS rank
      FROM best b JOIN users u ON u.id=b.user_id WHERE personal=1)
      SELECT rank,user_id,username,avatar,score,accuracy,duration_ms,max_combo,correct_count,played_at FROM ranked ORDER BY rank'''
    rows = [dict(r) for r in db.execute(sql,(start,end)).fetchall()]
    mine = next((r for r in rows if r['user_id']==viewer),None)
    return dict(items=rows[(page-1)*page_size:page*page_size],total=len(rows),page=page,page_size=page_size,my_rank=mine,scope=scope,timezone='Asia/Shanghai',window_start=start,window_end=end,server_now=now,tie_break='score DESC, duration_ms ASC, played_at ASC, score_id ASC')


def stats(db, user, now):
    summary = dict(db.execute('SELECT COUNT(*) AS valid_games,COALESCE(MAX(score),0) AS best_score,COALESCE(AVG(accuracy),0) AS average_accuracy FROM game_scores WHERE user_id=?',(user,)).fetchone())
    summary.update(all_time_rank=leaderboard(db,now,'all',user)['my_rank'],weekly_rank=leaderboard(db,now,'week',user)['my_rank'])
    summary['achievements'] = [label for condition,label in [(summary['valid_games']>=1,'首次完成'),(summary['valid_games']>=10,'十次探索'),(summary['best_score']>=20000,'关键特征猎手')] if condition]
    return summary
