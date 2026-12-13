"""Run with Python Playwright and Chromium."""
from pathlib import Path
import os
import json
import struct
from playwright.sync_api import sync_playwright

url = (Path(__file__).resolve().parents[1] / 'index.html').as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
    errors = []
    for width in [1280, 768, 375, 320]:
        page = browser.new_page(viewport={'width': width, 'height': 820}, has_touch=True, locale='ja-JP')
        page.set_default_timeout(3500)
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(url)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'), width
        prompt = page.locator('#promptRaw')
        before = prompt.input_value()
        assert 'Hero on the left' in before
        page.click('[data-camera="reverse"]')
        assert 'Hero on the right' in prompt.input_value()
        page.click('#undo')
        assert before == prompt.input_value()
        page.click('#redo')
        assert 'Hero on the right' in prompt.input_value()
        page.click('#undo')

        # Drag from the first marker to the centre, accounting for canvas scaling.
        page.locator('#geomCanvas').scroll_into_view_if_needed()
        box = page.locator('#geomCanvas').bounding_box()
        source = page.evaluate('board.handles.find(h=>h.key===0)')
        x = box['x'] + box['width'] * source['x']/960
        y = box['y'] + box['height'] * source['y']/416
        target = box['x'] + box['width']/2
        if width < 500:
            cdp = page.context.new_cdp_session(page)
            for event, px in [('touchStart',x),('touchMove',target),('touchEnd',None)]:
                cdp.send('Input.dispatchTouchEvent', {'type':event,'touchPoints':[] if px is None else [{'x':px,'y':y}]})
        else:
            page.mouse.move(x, y)
            page.mouse.down()
            page.mouse.move(target,y,steps=4)
            page.mouse.up()
        page.wait_for_function("document.getElementById('promptRaw').value.includes('Hero in the center')")
        page.click('#undo')
        assert before == prompt.input_value()
        page.fill('#x','30')
        page.locator('#x').blur()
        assert 'Hero' not in prompt.input_value() and '画面外' in page.inner_text('#warning')
        page.select_option('#sceneSelect','scene-2')
        page.select_option('#sceneSelect','scene-1')
        assert page.input_value('#x')=='30'
        page.click('#undo')
        assert before == prompt.input_value()
        for mode, tag in [('low','low-angle'),('high','high-angle'),('overhead','overhead'),('eyelevel','eye-level')]:
            page.click('[data-camera="'+mode+'"]')
            assert tag in prompt.input_value(), (mode,prompt.input_value())
        page.select_option('#projection','orthographic')
        assert page.is_disabled('#fov') and 'orthographic view' in prompt.input_value()
        page.select_option('#event','ev-3')
        assert 'rushing forward' in prompt.input_value() and page.locator('#cast button').count() == 1
        page.select_option('#sceneSelect','scene-3')
        assert 'sunrise' in prompt.input_value()
        page.select_option('#event','ev-7')
        assert '10 people' in prompt.input_value()
        page.click('#undo')
        assert 'sunrise' in prompt.input_value()
        page.click('#duplicate')
        page.fill('#sceneName','別案')
        page.fill('#sceneTags','clear sky, pink clouds')
        page.click('#appearance summary')
        page.fill('#hairColor','orange')
        assert 'orange hair' in prompt.input_value() and 'pink clouds' in prompt.input_value()
        page.locator('#hairColor').blur()
        with page.expect_download() as d:
            page.click('#save')
        saved=d.value.path().read_bytes()
        data=json.loads(saved)
        assert len(data['scenes'])==4
        assert data['scenes'][1]['geometry']['guides'][0]['meta']['label']=='alley perspective'
        assert data['scenes'][3]['name']=='別案'
        assert 'orange hair' in data['scenes'][0]['prompt']['rawPrompt']
        page.reload()
        for content in [b'{',b'{"scenes":[{}]}',saved]:
            page.set_input_files('#projectFile',{'name':'project.json','mimeType':'application/json','buffer':content})
            if content != saved:
                page.wait_for_selector('#status:text("読み込めません")')
                assert prompt.input_value()==before
            else:
                page.wait_for_selector('#status:text("読み込みました")')
        page.select_option('#sceneSelect',data['scenes'][3]['id'])
        assert 'pink clouds' in prompt.input_value()
        with page.expect_download() as png:
            page.click('#png')
        assert struct.unpack('>II',png.value.path().read_bytes()[16:24]) == (1280,720)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not errors, errors
        print(width,'passed',flush=True)
        page.close()
    browser.close()
