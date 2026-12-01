"""소원나무 — 같은 방 10분 안 재입장 시 채팅 유지 검증 (Playwright)

실행:
  LD_LIBRARY_PATH=/workspace/work/wish-limit-test/libs/usr/lib/x86_64-linux-gnu \
  python3 work/christmas-wish/tests/chat-keep-10min.spec.py

검증 항목
  1) A가 채팅 1개 → 홈으로 나갔다가 캐릭터 바꿔 10분 안 재입장 → 그 채팅이 보인다
  2) 같은 방에 B가 처음 입장 → A의 채팅이 보이지 않는다
  3) A의 lastActiveAt을 11분 전으로 바꾼 뒤 재입장 → 예전 채팅이 보이지 않는다 (새로 시작)
  4) 콘솔/페이지 에러 0건, 끝나면 시험 방 삭제
"""
import json
import sys
import time

from playwright.sync_api import sync_playwright

BASE = 'https://jjuyalove.github.io/christmas-wish/'
APP = 'test-wish-chat10'
CODE = '9901-x'
PW = '111111'
OUT = {}
ERRORS = []


def log(msg):
    print(msg, flush=True)


def new_ctx(browser, label):
    ctx = browser.new_context(viewport={'width': 430, 'height': 900})
    pg = ctx.new_page()
    pg.on('pageerror', lambda e: ERRORS.append(f'[{label}] pageerror: {e}'))
    pg.on('console', lambda m: ERRORS.append(f'[{label}] console.{m.type}: {m.text}') if m.type == 'error' else None)
    return ctx, pg


def enter_world(pg, name):
    """이름 입력 → 캐릭터 → 광장 입장"""
    pg.wait_for_selector('#step-login:not(.hidden)', timeout=20000)
    pg.fill('#username-input', name)
    pg.click('button[onclick="goToCharacterStep()"]')
    pg.wait_for_selector('#step-character:not(.hidden)', timeout=10000)
    pg.click('button[onclick="enterStreetWorld()"]')
    pg.wait_for_selector('#step-world:not(.hidden)', timeout=15000)
    pg.wait_for_timeout(1500)


def send_chat(pg, text):
    """채팅 모드로 바꾸고 메시지 한 줄 보내기"""
    pg.evaluate("() => toggleComposerBar(true)")
    pg.wait_for_timeout(300)
    mode = pg.evaluate("() => window.appState.isLanternMode")
    if mode:
        pg.click('#lantern-mode-btn')
        pg.wait_for_timeout(300)
    pg.fill('#wish-input', text)
    pg.click('#send-submit-btn')
    pg.wait_for_timeout(1800)


def chat_text(pg):
    return pg.evaluate("() => { const b=document.getElementById('chat-messages'); return b ? b.innerText.trim() : ''; }")


def chat_visible(pg):
    """채팅 서랍을 열어 실제로 보이게 한 뒤 글자를 읽는다"""
    pg.evaluate("() => setChatVisible(true)")
    pg.wait_for_timeout(400)
    return chat_text(pg)


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()

        # ---------- 선생님: 시험 방 만들기 ----------
        tctx, tpg = new_ctx(browser, 'teacher')
        tpg.goto(f'{BASE}?app={APP}&mode=teacher', wait_until='domcontentloaded')
        tpg.wait_for_timeout(3500)
        tpg.click('#room-create-toggle')
        tpg.wait_for_timeout(400)
        tpg.fill('#room-title-input', '채팅유지테스트')
        tpg.fill('#room-code-input', CODE)
        tpg.fill('#room-pw-input', PW)
        tpg.fill('#room-pw2-input', PW)
        tpg.click('button[onclick="handleCreateRoom()"]')
        tpg.wait_for_timeout(4000)
        OUT['teacher_step'] = tpg.evaluate("() => ['step-room','step-login','step-character','step-world'].filter(id => !document.getElementById(id).classList.contains('hidden'))")
        log(f'방 만들기 후 화면: {OUT["teacher_step"]}')
        if 'step-login' in OUT['teacher_step']:
            enter_world(tpg, '선생님')
            log('선생님 광장 입장 완료')
        log('방 상태: ' + json.dumps(tpg.evaluate("() => ({roomId: window.appState.roomId, build: document.getElementById('version-bar') ? 1 : 0, title: window.appState.roomTitle})"), ensure_ascii=False))

        # ---------- A: 학생으로 입장 → 채팅 → 나갔다가 재입장 ----------
        actx, apg = new_ctx(browser, 'A')
        apg.goto(f'{BASE}?app={APP}&room={CODE}&mode=student', wait_until='domcontentloaded')
        apg.wait_for_timeout(3500)
        enter_world(apg, '유저A')
        send_chat(apg, 'A가 남긴 첫 채팅')
        OUT['A_after_send'] = chat_visible(apg)
        log(f'A 전송 후 채팅창: {OUT["A_after_send"]!r}')
        OUT['A_entry_record'] = apg.evaluate("() => localStorage.getItem('wish-chat-entry-v1')")
        log(f'A 입장 기록: {OUT["A_entry_record"]}')

        # 홈으로 나갔다가(캐릭터 바꾸기) 10분 안에 재입장
        apg.evaluate("() => goHomeReset()")
        apg.wait_for_timeout(1200)
        enter_world(apg, '유저A')
        apg.wait_for_timeout(1500)
        OUT['A_reenter_same_tab'] = chat_visible(apg)
        log(f'A 재입장(같은 탭) 채팅창: {OUT["A_reenter_same_tab"]!r}')

        # 새로고침 후에도 유지되는지 (10분 안)
        apg.reload(wait_until='domcontentloaded')
        apg.wait_for_timeout(6000)
        OUT['A_after_reload_world'] = apg.evaluate("() => !document.getElementById('step-world').classList.contains('hidden')")
        OUT['A_after_reload'] = chat_visible(apg)
        log(f'A 새로고침 후 광장={OUT["A_after_reload_world"]} 채팅창: {OUT["A_after_reload"]!r}')

        # ---------- B: 처음 입장한 사람에게는 예전 채팅이 안 보여야 한다 ----------
        bctx, bpg = new_ctx(browser, 'B')
        bpg.goto(f'{BASE}?app={APP}&room={CODE}&mode=student', wait_until='domcontentloaded')
        bpg.wait_for_timeout(3500)
        enter_world(bpg, '유저B')
        bpg.wait_for_timeout(1500)
        OUT['B_new_entry'] = chat_visible(bpg)
        OUT['B_has_A_msg'] = 'A가 남긴 첫 채팅' in OUT['B_new_entry']
        log(f'B 신규 입장 채팅창: {OUT["B_new_entry"]!r} (A 메시지 보임={OUT["B_has_A_msg"]})')

        # ---------- 10분 지난 뒤 재입장: 새로 시작 ----------
        #  실제 상황과 같게: 먼저 홈으로 나간 뒤(퇴장 시각 기록) 그 기록을 11분 전으로 바꾸고 재입장
        apg.evaluate("() => goHomeReset()")
        apg.wait_for_timeout(1000)
        apg.evaluate("""() => {
            const raw = localStorage.getItem('wish-chat-entry-v1');
            const map = raw ? JSON.parse(raw) : {};
            Object.keys(map).forEach(k => { map[k].lastActiveAt = Date.now() - 11*60*1000; });
            localStorage.setItem('wish-chat-entry-v1', JSON.stringify(map));
        }""")
        OUT['A_record_11min'] = apg.evaluate("() => localStorage.getItem('wish-chat-entry-v1')")
        enter_world(apg, '유저A')
        apg.wait_for_timeout(1500)
        OUT['A_after_11min'] = chat_visible(apg)
        log(f'A 11분 경과 재입장 채팅창: {OUT["A_after_11min"]!r}')
        OUT['A_record_after_reset'] = apg.evaluate("() => localStorage.getItem('wish-chat-entry-v1')")
        log(f'A 초기화 후 입장 기록: {OUT["A_record_after_reset"]}')
        # 초기화된 뒤에도 새 채팅은 정상으로 보이는지
        send_chat(apg, '초기화 뒤 새 채팅')
        OUT['A_after_reset_new_chat'] = chat_visible(apg)
        log(f'A 초기화 뒤 새 채팅: {OUT["A_after_reset_new_chat"]!r}')

        # ---------- 콘솔 에러 ----------
        OUT['errors'] = ERRORS
        log(f'에러 {len(ERRORS)}건: {ERRORS[:5]}')

        # ---------- 시험 방 삭제 ----------
        tpg.evaluate("() => { window.confirm = () => true; }")
        delres = tpg.evaluate("() => window.wishCloud.deleteRoom(window.appState.roomId)")
        log('시험 방 삭제 결과: ' + json.dumps(delres, ensure_ascii=False))
        tpg.wait_for_timeout(1500)
        chk = tpg.evaluate("() => window.wishCloud.getRoom(window.appState.roomId || '" + CODE + "')")
        OUT['room_after_delete'] = chk
        log('삭제 후 방 조회: ' + json.dumps(chk, ensure_ascii=False))

        browser.close()

    OUT['summary'] = {
        'A_send_shows': 'A가 남긴 첫 채팅' in OUT.get('A_after_send', ''),
        'A_reenter_keeps': 'A가 남긴 첫 채팅' in OUT.get('A_reenter_same_tab', ''),
        'A_reload_keeps': 'A가 남긴 첫 채팅' in OUT.get('A_after_reload', ''),
        'B_new_hidden': not OUT.get('B_has_A_msg'),
        'A_after_11min_reset': 'A가 남긴 첫 채팅' not in OUT.get('A_after_11min', ''),
        'A_after_reset_new_chat': '초기화 뒤 새 채팅' in OUT.get('A_after_reset_new_chat', ''),
        'errors': len(OUT.get('errors', [])),
    }
    print('SUMMARY ' + json.dumps(OUT['summary'], ensure_ascii=False))
    with open('work/christmas-wish/tests/chat-keep-10min.result.json', 'w', encoding='utf-8') as f:
        json.dump(OUT, f, ensure_ascii=False, indent=2)


if __name__ == '__main__':
    main()
