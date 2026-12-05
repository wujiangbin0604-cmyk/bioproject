"""Headless browser acceptance and actual UI task recording."""
import json
import os
import time
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/screenshots'
REPORT=ROOT/'reports/agent3'

def main():
    cache=ROOT.parent/'.agent-browsers'
    if cache.exists():
        os.environ.setdefault('PLAYWRIGHT_BROWSERS_PATH',str(cache))
    OUT.mkdir(parents=True,exist_ok=True); REPORT.mkdir(parents=True,exist_ok=True)
    errors=[]
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,channel='chrome')
        context=browser.new_context(viewport={'width':1550,'height':1000},record_video_dir=str(REPORT/'video'),record_video_size={'width':1280,'height':820})
        page=context.new_page()
        # Isolate the browser's project namespace so the recording includes fresh computation.
        # This only adds a legitimate request field; no API responses or scientific data are mocked.
        def isolate_project(route):
            if route.request.method=='POST':
                body=route.request.post_data_json
                body['project_id']='browser-'+str(time.time_ns())
                route.continue_(post_data=json.dumps(body))
            else:
                route.continue_()
        page.route('**/api/v1/agent/tasks',isolate_project)
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.goto('http://127.0.0.1:8793'); page.wait_for_load_state('networkidle')
        print('Rendered headings:',page.locator('h1,h2').all_text_contents(),flush=True)
        page.screenshot(path=str(OUT/'genescope3-workbench.png'),full_page=True)
        assert page.get_by_role('heading',name='从问题出发，让实验回答。').is_visible()
        assert page.get_by_role('link',name='基因猎手',exact=True).is_visible()
        page.get_by_role('button',name='设置目标与预算',exact=True).click()
        page.get_by_label('最多特征数',exact=True).fill('20')
        page.get_by_label('最多实验次数',exact=True).fill('1')
        page.get_by_label('科研目标',exact=True).fill('自主选择一个数据集并建立分类实验，生成真实证据报告')
        page.get_by_role('button',name='开始研究',exact=True).click()
        page.wait_for_url('**/?task=*')
        page.get_by_role('heading',name='动态科研计划',exact=True).wait_for()
        page.screenshot(path=str(OUT/'genescope3-running.png'),full_page=True)
        page.get_by_role('heading',name='科研报告与证据已保存',exact=True).wait_for(timeout=180000)
        page.screenshot(path=str(OUT/'genescope3-result.png'),full_page=True)
        assert page.locator('table tbody tr').count()>=1
        page.get_by_role('button',name='预览报告',exact=True).click()
        page.get_by_text('科研报告预览',exact=True).wait_for()
        page.screenshot(path=str(OUT/'genescope3-report.png'),full_page=True)
        preview=page.locator('.agent-report-preview').inner_text()
        assert 'SHA-256' in preview and 'GeneScope 3.0' in preview
        page.keyboard.press('Escape')
        with page.expect_download() as download:
            page.get_by_role('link',name='下载报告',exact=True).click()
        assert download.value.suggested_filename.endswith('.md')
        completed_url=page.url
        # Preserve old modules through actual navigation, not dead placeholder links.
        page.get_by_role('link',name='数据集中心',exact=True).click()
        page.wait_for_load_state('networkidle')
        assert '/datasets' in page.url
        page.goto(completed_url); page.get_by_role('heading',name='科研报告与证据已保存',exact=True).wait_for()
        page.set_viewport_size({'width':390,'height':844})
        page.wait_for_load_state('networkidle')
        try:
            page.wait_for_function("[...document.querySelectorAll('.agent-main canvas,.agent-inspector canvas')].filter(c => c.getBoundingClientRect().width > 0).every(c => c.getBoundingClientRect().right <= window.innerWidth + 1)",timeout=5000)
        except Exception:
            print(page.evaluate("({innerWidth,canvases:[...document.querySelectorAll('canvas')].map(c=>({rect:c.getBoundingClientRect().toJSON(),parent:c.parentElement.parentElement.parentElement.getBoundingClientRect().toJSON()})),body:document.body.getAttribute('style')})"),flush=True)
            page.screenshot(path=str(OUT/'genescope3-mobile-debug.png'),full_page=True)
            raise
        page.screenshot(path=str(OUT/'genescope3-mobile.png'),full_page=True)
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1')
        page.get_by_role('button',name='打开科研导航',exact=True).click()
        assert page.get_by_role('link',name='基因猎手',exact=True).is_visible()
        task_id=page.url.split('task=')[-1]
        result=page.request.get(f'http://127.0.0.1:8793/api/v1/agent/tasks/{task_id}').json()
        assert result['experiment_attempts']==1 and not result['experiments'][0]['reused']
        video=page.video
        context.close()
        video.save_as(str(REPORT/'GeneScope3_demo.webm'))
        browser.close()
    assert not errors,errors
    (REPORT/'browser.json').write_text(json.dumps({'page_errors':errors,'task_id':task_id,
        'desktop':[1550,1000],'mobile':[390,844],'no_horizontal_overflow':True,'report_download':True,
        'real_ui_task_completed':True,'legacy_navigation_verified':True,
        'video':'reports/agent3/GeneScope3_demo.webm'},ensure_ascii=False,indent=2),encoding='utf-8')

if __name__=='__main__':
    main()
