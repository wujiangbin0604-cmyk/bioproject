"""Exercise built GeneScope through a real loopback FastAPI app in a fresh workspace."""
import argparse
import csv
import hashlib
import io
import zipfile
import json
import os
from pathlib import Path
import shutil
import socket
import sys
import tempfile
import threading
import time

import uvicorn
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ['GENESCOPE_AGENT_PROVIDER'] = 'adaptive'
from local_runtime.app import LocalFrontend, create_app
from backend.app.platform2.data import Datasets


def serve(workspace):
    dataset = ROOT / 'datasets/gse45827'
    version = json.loads((dataset/'metadata.json').read_text(encoding='utf-8'))['version']
    dest = workspace/'datasets/gse45827'
    shutil.copytree(dataset/version, dest/version)
    shutil.copyfile(dataset/'metadata.json', dest/'metadata.json')
    app = create_app(workspace)
    app.state.account_loopback_only = True
    app.state.account_cookie_secure = False
    app.mount('/', LocalFrontend(directory=ROOT/'frontend/dist', html=True))
    sock = socket.socket()
    sock.bind(('127.0.0.1', 0))
    server = uvicorn.Server(uvicorn.Config(app, log_level='warning', timeout_graceful_shutdown=8))
    thread = threading.Thread(target=server.run, kwargs={'sockets':[sock]}, daemon=True)
    thread.start()
    deadline = time.monotonic()+30
    while not server.started:
        if not thread.is_alive() or time.monotonic()>deadline:
            raise RuntimeError('API did not start')
        time.sleep(.05)
    return server, thread, f'http://127.0.0.1:{sock.getsockname()[1]}'


def check(browser, url, out):
    errors, streams = [], []
    page = browser.new_page(viewport={'width':1440, 'height':920})
    page.on('pageerror', lambda error: errors.append(str(error)))
    def inspect(response):
        if response.url.endswith('/events') and response.status == 200:
            streams.append(response.url)
        if response.status >= 400 and response.status != 401:
            errors.append(f'{response.status} {response.url}')
    page.on('response', inspect)
    page.set_default_timeout(12000)
    def shot(name):
        page.screenshot(path=out/(name+'.png'))
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),name
    def button(name):
        return page.get_by_role('button', name=name, exact=True)
    def link(name):
        return page.get_by_role('link', name=name, exact=True)
    try:
        page.goto(url)
        page.wait_for_load_state('networkidle')
        print('Home:', page.locator('h1,h2').all_text_contents(), flush=True)
        shot('home')
        assert link('基因猎手').is_visible()
        canvas = page.locator('.agent-hero canvas')
        def frame():
            return canvas.evaluate('el => el.toDataURL("image/jpeg",.45).slice(1200,14000)')
        assert canvas.is_visible() and page.get_by_text('今天想研究什么？').is_visible()
        before = frame()
        page.wait_for_timeout(340)
        assert before != frame()
        assert not page.get_by_text('0.5×').count() and not page.get_by_text('播放').count()
        page.emulate_media(reduced_motion='reduce')
        page.wait_for_timeout(120)
        before = frame()
        page.wait_for_timeout(300)
        assert before == frame()
        page.emulate_media(reduced_motion='no-preference')
        button('精简特征数量').click()
        assert '20' in page.get_by_label('科研目标', exact=True).input_value()
        page.get_by_label('科研目标', exact=True).fill('在 GSE45827 上比较三种特征选择方法，最多使用 20 个特征。')
        page.locator('.agent-mini-map').wait_for()
        page.wait_for_timeout(350)
        shot('selected')
        page.locator('.agent-strip').click()
        page.locator('.agent-detail canvas').first.wait_for()
        page.locator('.agent-strip').click()
        button('切换明暗主题').click()
        page.wait_for_timeout(360)
        shot('dark')
        button('切换明暗主题').click()
        button('收起侧栏').click()
        button('展开侧栏').click()
        print('PASS: rotation, reduced motion, goal, dataset heatmap, theme and sidebar',flush=True)
        button('设置目标与预算').click()
        page.get_by_label('最多特征数', exact=True).fill('20')
        page.get_by_label('最多实验次数', exact=True).fill('2')
        page.get_by_label('科研目标', exact=True).fill('使用 ANOVA 探索不同的特征数量，生成报告')
        with page.expect_response(lambda r: r.url.endswith('/agent/tasks') and r.request.method=='POST') as created:
            button('开始研究').click()
        assert created.value.status == 202
        task = created.value.json()
        key = task['task_id']
        assert task['request']['constraints']['max_features'] == 20
        page.wait_for_url('**/?task='+key)
        page.get_by_role('heading',name='动态科研计划',exact=True).wait_for()
        page.wait_for_timeout(650)
        page.locator('.agent-live canvas').first.wait_for(timeout=30000)
        page.wait_for_timeout(420)
        shot('running')
        button('数据检查').click()
        assert page.locator('.agent-tool-log').get_by_text('核对数据来源').is_visible()
        button('交叉验证').click()
        experiment = page.locator('.agent-tool-log li').filter(has_text='运行分类实验').last
        experiment.locator('summary').click()
        assert 'anova' in experiment.locator('code').inner_text()
        button('交叉验证').click()
        print('PASS: live chart, stage filters and tool arguments',flush=True)
        done = page.get_by_role('heading',name='科研报告与证据已保存',exact=True)
        page.locator('.agent-report-card,.agent-run .arco-alert').first.wait_for(timeout=180000)
        saved = page.request.get(f'{url}/api/v1/agent/tasks/{key}').json()
        assert saved['status']=='completed', saved.get('error')
        assert any(key in stream for stream in streams) and saved['experiment_attempts']==2
        assert all(not e['reused'] for e in saved['experiments'])
        assert done.is_visible() and page.locator('table tbody tr').count()>=1
        completed_streams = streams.count(f'{url}/api/v1/agent/tasks/{key}/events')
        print('Completed via SSE',key,'experiments',saved['experiment_attempts'],flush=True)
        page.wait_for_timeout(650)
        shot('result')
        assert page.locator('.agent-ranks button').count() == 2
        for metric, field, reverse in [('Jaccard','jaccard_mean',True),('特征数','n_features',False),('冗余','mean_abs_correlation',False),('Macro-F1','macro_f1',True)]:
            button(metric).click()
            expected = sorted((r[field] for e in saved['experiments'] for r in e['results']),reverse=reverse)
            shown = [float(x) for x in page.locator('.agent-ranks b').all_inner_texts()]
            assert len(shown)==len(expected) and all(abs(x-y)<.0001 for x,y in zip(shown,expected))
        page.locator('.agent-ranks button').last.click()
        assert 'selected' in page.locator('.agent-table-wrap tbody tr').last.get_attribute('class')
        button('预览报告').click()
        preview = page.locator('.agent-report-preview').inner_text()
        assert 'SHA-256' in preview and key in preview
        page.locator('.agent-report-preview summary').filter(has_text='证据引用').click()
        file_link = page.locator('.agent-file').first
        actual = page.request.get(url+file_link.get_attribute('href')).body()
        assert hashlib.sha256(actual).hexdigest()==file_link.locator('small').inner_text()
        shot('report')
        button('查看原文').click()
        assert page.locator('.agent-report-preview').inner_text().strip().startswith('# GeneScope')
        page.keyboard.press('Escape')
        with page.expect_download() as archive:
            link('下载工件 ZIP').click()
        with zipfile.ZipFile(archive.value.path()) as z:
            assert 'manifest.json' in z.namelist() and z.testzip() is None
        print('PASS: metric sort, report evidence SHA-256, export ZIP',flush=True)
        with page.expect_download() as dl:
            link('下载报告').click()
        assert dl.value.suggested_filename.endswith('.md')
        assert key in dl.value.path().read_text(encoding='utf-8')
        completed = page.url
        link('用所选模型预测').click()
        page.wait_for_load_state('networkidle')
        page.locator('.prediction-detail').get_by_text('完整输入', exact=False).first.wait_for()
        selected_model = min(saved['experiments'],key=lambda e:e['results'][0]['macro_f1'])['results'][0]['model_id']
        assert selected_model in page.url
        with page.expect_download() as features:
            button('下载完整输入特征清单').click()
        expected = features.value.path().read_text(encoding='utf-8').splitlines()
        dataset = Datasets(ROOT).load('gse45827', saved['dataset_version'])
        assert len(expected)==29873 and expected == list(dataset.feature_names)
        # Test transport and model identity with an existing local row. This is not an accuracy evaluation.
        sample = io.StringIO()
        csv.writer(sample).writerows([expected, dataset.X[0].tolist()])
        page.get_by_label('选择单样本CSV').set_input_files({
            'name':'regression.csv', 'mimeType':'text/csv', 'buffer':sample.getvalue().encode('utf-8')})
        button('下一步').click()
        with page.expect_response(lambda r: r.url.endswith('/api/v1/predict') and r.request.method == 'POST') as response:
            button('开始预测').click()
        assert response.value.status == 200, response.value.status
        inferred = response.value.json()['data']
        assert inferred['input_feature_count']==len(expected) and inferred['model_id']==selected_model
        assert page.locator('.prediction-class strong').inner_text() == inferred['predicted_class']
        with page.expect_download() as prediction:
            button('导出预测结果').click()
        assert json.loads(prediction.value.path().read_text(encoding='utf-8')) == inferred
        print('PASS: upload, registered model inference and exact JSON export',flush=True)
        page.goto(completed)
        done.wait_for()
        page.locator('.agent-history .current').click()
        assert done.is_visible()
        page.wait_for_load_state('networkidle')
        link('查看模型对比').click()
        page.wait_for_url('**/comparison?ids=*')
        page.wait_for_load_state('networkidle')
        page.locator('.comparison-detail-grid canvas').first.wait_for()
        assert all(e['experiment_id'] in page.url for e in saved['experiments'])
        bars = page.locator('.comparison-bars canvas').first
        bars.scroll_into_view_if_needed()
        page.wait_for_timeout(900)
        box = bars.bounding_box()
        bars.click(position={'x':55+(box['width']-80)*.75,'y':130})
        selected_id = sorted(saved['experiments'],key=lambda e:e['results'][0]['macro_f1'])[0]['experiment_id']
        page.locator('.workspace-toolbar').get_by_text(selected_id[:8],exact=False).first.wait_for()
        page.mouse.move(30, 30)
        page.wait_for_timeout(450)
        assert 'GSE45827' in page.locator('.header-dataset').inner_text()
        shot('comparison')
        print('PASS: model selection, prediction feature list and comparison chart click',flush=True)
        page.goto(completed)
        done.wait_for()
        page.wait_for_load_state('networkidle')
        link('数据集中心').click()
        page.wait_for_load_state('networkidle')
        assert '/datasets' in page.url
        title = page.locator('.dataset-title-link').filter(has_text='GSE45827')
        title.click()
        page.wait_for_load_state('networkidle')
        button('在 Agent 中研究').click()
        page.locator('.agent-mini-map').wait_for()
        page.wait_for_load_state('networkidle')
        assert 'GSE45827' in page.locator('.agent-strip').inner_text()
        link('数据集中心').click()
        title.click()
        page.wait_for_load_state('networkidle')
        button('配置分类实验').click()
        page.locator('.lab-dataset-option.is-selected').filter(has_text='GSE45827').wait_for()
        button('下一步').click()
        budget = page.locator('.lab-fit-budget progress')
        previous = budget.get_attribute('value')
        page.locator('.model-card-grid button').last.click()
        assert previous != budget.get_attribute('value')
        page.wait_for_load_state('networkidle')
        shot('lab')
        print('PASS: dataset selection transferred to Agent and lab, live fit budget',flush=True)
        page.goto(url)
        page.wait_for_load_state('networkidle')
        page.get_by_label('科研目标',exact=True).fill('在 GSE45827 上建立分类实验，最多 12 个特征')
        button('开始研究').click()
        page.locator('.agent-live').wait_for(timeout=30000)
        button('暂停').click()
        button('恢复任务').wait_for(timeout=30000)
        assert '已暂停' in page.locator('.agent-status').inner_text()
        button('恢复任务').click()
        button('暂停').wait_for()
        button('取消').click()
        page.locator('.agent-status.cancelled').wait_for(timeout=30000)
        assert page.locator('.agent-report-card').count()==0
        page.wait_for_load_state('networkidle')
        print('PASS: pause, resume, cancel',flush=True)
        page.set_viewport_size({'width':390, 'height':844})
        page.goto(completed)
        done.wait_for()
        page.wait_for_load_state('networkidle')
        assert streams.count(f'{url}/api/v1/agent/tasks/{key}/events') == completed_streams
        print('PASS: returning to saved results did not reopen SSE', flush=True)
        shot('mobile-result')
        button('打开科研导航').click()
        assert link('基因猎手').is_visible()
        page.goto(url)
        page.wait_for_load_state('networkidle')
        shot('mobile-home')
        for width in (320, 768, 1024, 1920):
            page.set_viewport_size({'width':width,'height':850})
            page.wait_for_timeout(300)
            assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),width
        assert not errors, errors
        print('PASS: live request, stream, experiment, report, download, navigation, desktop/mobile',flush=True)
    except Exception:
        print('Page:',page.locator('body').inner_text()[:900], errors, flush=True)
        page.screenshot(path=out/'error.png',full_page=True)
        raise
    finally:
        page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path, help='Directory for test screenshots and temporary work')
    out = parser.parse_args().output.resolve()
    out.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=out) as folder, sync_playwright() as p:
        server, thread, url = serve(Path(folder))
        try:
            browser = p.chromium.launch(headless=True, channel='chrome')
            try:
                check(browser, url, out)
            finally:
                browser.close()
        finally:
            server.should_exit = True
            thread.join(20)
            assert not thread.is_alive(), 'local test server did not exit'
            assert not server.server_state.connections, 'unclosed HTTP connections'
            assert not server.server_state.tasks, 'unclosed ASGI requests'
            print('PASS: test server closed all requests and connections', flush=True)
