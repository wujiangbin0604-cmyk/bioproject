import asyncio
import json
from typing import Literal
from fastapi import APIRouter, HTTPException, Request, Query
from fastapi.responses import FileResponse, StreamingResponse, PlainTextResponse
from backend.app.lab_routes import local_mutation
from backend.app.services.lab_jobs import TaskConflict
from .schemas import ResearchRequest, Message
from .orchestrator import TERMINAL

router=APIRouter(prefix='/api/v1/agent',tags=['GeneScope 3.0 Agent'])

def service(request):
    return request.app.state.agent

def get(request,key):
    try:
        return service(request).memory.get(key)
    except FileNotFoundError as exc:
        raise HTTPException(404,str(exc)) from exc

@router.get('/tools')
def tools(request:Request):
    return {'items':service(request).executor.registry.descriptions()}

@router.get('/capabilities')
def capabilities(request:Request):
    from .settings import agent_settings
    config=agent_settings(service(request).project)
    return {'provider':config['GENESCOPE_AGENT_PROVIDER'],'model':config['GENESCOPE_AGENT_MODEL'] or None,'llm_configured':bool(config['GENESCOPE_AGENT_MODEL']),
            'validation_scope':'development_only','single_user_local':True,'schema_version':1}

@router.post('/tasks',status_code=202)
def create(request:Request,body:ResearchRequest):
    local_mutation(request)
    try:
        return service(request).create(body)
    except TaskConflict as exc:
        raise HTTPException(409,str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(422,str(exc)) from exc

@router.get('/tasks')
def tasks(request:Request,project_id:str|None=None):
    fields=['task_id','session_id','project_id','status','revision','created_at','dataset_id','elapsed_seconds','evaluation','request']
    return {'items':[{k:s[k] for k in fields} for s in service(request).memory.list(project_id)]}

@router.get('/tasks/{key}')
def task(request:Request,key:str):
    return get(request,key)

@router.post('/tasks/{key}/messages',status_code=202)
def message(request:Request,key:str,body:Message):
    local_mutation(request)
    state=get(request,key)
    if state['status'] not in TERMINAL:
        raise HTTPException(409,'等待当前任务结束或暂停后再追问')
    previous=state['request']
    return create(request,ResearchRequest(**{**previous,'goal':body.content,'session_id':state['session_id'],
                                          'dataset_id':state['dataset_id']}))

@router.get('/sessions/{session_id}')
def session(request:Request,session_id:str):
    return {'items':service(request).memory.history(session_id)}

@router.post('/tasks/{key}/{action}')
def control(request:Request,key:str,action:Literal['pause','resume','cancel']):
    local_mutation(request); get(request,key)
    try:
        return service(request).control(key,action)
    except TaskConflict as exc:
        raise HTTPException(409,str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(422,str(exc)) from exc

@router.get('/tasks/{key}/events')
async def events(request:Request,key:str,after:int=Query(0,ge=0)):
    get(request,key)
    try:
        after=max(after,int(request.headers.get('last-event-id','0')))
    except ValueError:
        raise HTTPException(422,'Last-Event-ID必须为整数')
    async def stream():
        cursor=after; revision=-1
        while not await request.is_disconnected():
            current=get(request,key)
            rows=service(request).memory.events(key,cursor)
            for row in rows:
                cursor=row['id']
                yield f"id: {cursor}\nevent: research_event\ndata: {json.dumps(row,ensure_ascii=False)}\n\n"
            if revision!=current['revision']:
                revision=current['revision']
                yield f"event: snapshot\ndata: {json.dumps(current,ensure_ascii=False)}\n\n"
            else:
                yield ': keepalive\n\n'
            if current['status'] in TERMINAL and len(rows)<100:
                break
            await asyncio.sleep(.4)
    return StreamingResponse(stream(),media_type='text/event-stream',headers={'Cache-Control':'no-cache','X-Accel-Buffering':'no'})

@router.get('/tasks/{key}/report')
def report(request:Request,key:str,download:bool=False):
    state=get(request,key)
    if not state['report']:
        raise HTTPException(409,'报告尚未生成')
    path=service(request).evidence.resolve(key,state['report'])
    if download:
        return FileResponse(path,filename=f'GeneScope_{key}.md',media_type='text/markdown')
    return PlainTextResponse(path.read_text(encoding='utf-8'))

@router.get('/tasks/{key}/artifacts')
def artifact(request:Request,key:str,path:str=Query(max_length=500)):
    get(request,key)
    try:
        source=service(request).evidence.resolve(key,path)
    except FileNotFoundError as exc:
        raise HTTPException(404,str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(409,str(exc)) from exc
    return FileResponse(source,filename=source.name)
