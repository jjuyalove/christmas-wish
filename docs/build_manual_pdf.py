#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""크리스마스 소원 나무 사용 설명서 PDF를 만든다 (reportlab + 나눔고딕).

- 한글 폰트: docs/fonts/NanumGothic-Regular.ttf · NanumGothic-Bold.ttf (임베드)
- 그림: docs/images/*.jpg (라이브 화면 캡처 · 화면 버전 2026-11-29-19)
- 결과: downloads/christmas-wish-사용설명서.pdf

README.md와 같은 내용·같은 그림 순서로 만든다. 화면을 고치면
docs/images/ 캡처를 새로 넣고 PAGE_BUILD를 올린 뒤 이 스크립트를 다시 돌린다.
  python3 docs/build_manual_pdf.py

나눔고딕에는 이모지 글자가 없어 PDF에서 빈 네모로 나오므로, 본문 글에는 이모지를 쓰지 않는다.
(그림 안의 이모지는 캡처 그대로라 문제없다. _clean()은 혹시 남은 이모지를 걸러 주는 안전장치)
"""
import os
import re
from PIL import Image as PILImage
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, PageTemplate, Frame, Spacer,
                                Image, Table, TableStyle, PageBreak, NextPageTemplate)
from reportlab.platypus import Paragraph as _RLParagraph

_EMOJI_RE = re.compile('[\U0001F000-\U0001FAFF\u2600-\u2604\u2607-\u27BF'
                       '\u2B00-\u2BFF\uFE0F\u200D]')


def _clean(text):
    if not isinstance(text, str):
        return text
    out = _EMOJI_RE.sub('', text)
    out = re.sub('[ \t]{2,}', ' ', out)
    out = re.sub(r'\s*·\s*', ' · ', out)      # 가운데점은 앞뒤를 띄운다
    out = re.sub(r'\s+([,.)」』])', r'\1', out)
    return out


def Paragraph(text, style, **kwargs):
    return _RLParagraph(_clean(text), style, **kwargs)


ROOT = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(ROOT, 'images')
OUT = os.path.abspath(os.path.join(ROOT, '..', '..', '..', 'downloads', 'christmas-wish-사용설명서.pdf'))

# 나눔고딕(한글) — 없으면 받아 온다 (저장소에는 올리지 않는다)
FONT_DIR = os.path.join(ROOT, 'fonts')
FONT_URL = 'https://github.com/google/fonts/raw/main/ofl/nanumgothic/'
os.makedirs(FONT_DIR, exist_ok=True)
for fname in ('NanumGothic-Regular.ttf', 'NanumGothic-Bold.ttf'):
    fpath = os.path.join(FONT_DIR, fname)
    if not os.path.exists(fpath):
        import urllib.request
        print('font download:', fname)
        urllib.request.urlretrieve(FONT_URL + fname, fpath)

pdfmetrics.registerFont(TTFont('Nanum', os.path.join(FONT_DIR, 'NanumGothic-Regular.ttf')))
pdfmetrics.registerFont(TTFont('NanumB', os.path.join(FONT_DIR, 'NanumGothic-Bold.ttf')))
pdfmetrics.registerFontFamily('Nanum', normal='Nanum', bold='NanumB', italic='Nanum', boldItalic='NanumB')

NAVY = colors.HexColor('#12203c')
AMBER = colors.HexColor('#b7791f')
SLATE = colors.HexColor('#3b4a63')
LIGHT = colors.HexColor('#eef2f8')
TEXT = colors.HexColor('#1f2937')
PAGE_BUILD = '2026-11-29-19'

PAGE_W, PAGE_H = A4
LM = RM = 18 * mm
TM = 16 * mm
BM = 18 * mm
CONTENT_W = PAGE_W - LM - RM

S = {
    'title': ParagraphStyle('title', fontName='NanumB', fontSize=30, leading=38, textColor=colors.white, alignment=TA_CENTER),
    'subtitle': ParagraphStyle('subtitle', fontName='Nanum', fontSize=12, leading=20, textColor=SLATE, alignment=TA_CENTER),
    'h1': ParagraphStyle('h1', fontName='NanumB', fontSize=17, leading=23, textColor=NAVY, spaceBefore=2, spaceAfter=6),
    'h2': ParagraphStyle('h2', fontName='NanumB', fontSize=12.5, leading=18, textColor=AMBER, spaceBefore=8, spaceAfter=4),
    'body': ParagraphStyle('body', fontName='Nanum', fontSize=10, leading=16.5, textColor=TEXT, spaceAfter=5),
    'bullet': ParagraphStyle('bullet', fontName='Nanum', fontSize=10, leading=16.2, textColor=TEXT,
                             leftIndent=11, bulletIndent=2, spaceAfter=2.5),
    'caption': ParagraphStyle('caption', fontName='Nanum', fontSize=8.5, leading=12, textColor=SLATE,
                              alignment=TA_CENTER, spaceBefore=3, spaceAfter=7),
    'note': ParagraphStyle('note', fontName='Nanum', fontSize=9, leading=14, textColor=colors.HexColor('#4b5563'),
                           backColor=LIGHT, borderPadding=(6, 8, 6, 8), spaceBefore=3, spaceAfter=6),
    'th': ParagraphStyle('th', fontName='NanumB', fontSize=9.5, leading=14, textColor=colors.white),
    'td': ParagraphStyle('td', fontName='Nanum', fontSize=9.2, leading=14, textColor=TEXT),
}


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont('Nanum', 8)
    canvas.setFillColor(colors.HexColor('#8a94a6'))
    canvas.drawString(LM, 11 * mm, '크리스마스 소원 나무 · 사용 설명서 (화면 버전 %s)' % PAGE_BUILD)
    canvas.drawRightString(PAGE_W - RM, 11 * mm, '%d' % doc.page)
    canvas.setStrokeColor(colors.HexColor('#dbe2ee'))
    canvas.setLineWidth(0.6)
    canvas.line(LM, 14 * mm, PAGE_W - RM, 14 * mm)
    canvas.restoreState()


def cover_page(canvas, doc):
    canvas.saveState()
    canvas.setFillColor(NAVY)
    canvas.rect(0, PAGE_H - 76 * mm, PAGE_W, 76 * mm, stroke=0, fill=1)
    canvas.setFillColor(AMBER)
    canvas.rect(0, PAGE_H - 78 * mm, PAGE_W, 2 * mm, stroke=0, fill=1)
    canvas.restoreState()
    footer(canvas, doc)


def img(name, h_mm=None, caption=None, w_mm=None):
    """그림 한 장 + 캡션. h_mm(높이 기준) 또는 w_mm(폭 기준) 중 하나로 크기를 정한다."""
    path = os.path.join(IMG, name)
    w, h = PILImage.open(path).size
    if w_mm:
        scale = min(w_mm * mm / w, (h_mm * mm / h) if h_mm else 10 ** 6)
    else:
        scale = min(CONTENT_W / w, (h_mm or 60) * mm / h)
    out = [Image(path, width=w * scale, height=h * scale)]
    if caption:
        out.append(Paragraph(caption, S['caption']))
    return out


def bullets(items):
    return [Paragraph(t, S['bullet'], bulletText='•') for t in items]


def table(rows, head_bg, grid_color, widths):
    data = [[Paragraph(rows[0][0], S['th']), Paragraph(rows[0][1], S['th'])]]
    for q, a in rows[1:]:
        data.append([Paragraph(q, S['td']), Paragraph(a, S['td'])])
    t = Table(data, colWidths=[CONTENT_W * widths[0], CONTENT_W * widths[1]], repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), head_bg),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, LIGHT]),
        ('GRID', (0, 0), (-1, -1), 0.4, grid_color),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 5),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
    ]))
    return t


story = [NextPageTemplate('body')]

# ================= 표지 =================
story.append(Spacer(1, 24 * mm))
story.append(Paragraph('크리스마스 소원 나무', S['title']))
story.append(Spacer(1, 4 * mm))
story.append(Paragraph('선생님 · 학생 사용 설명서', ParagraphStyle(
    'cover2', fontName='NanumB', fontSize=15, leading=22, textColor=colors.HexColor('#f3c877'), alignment=TA_CENTER)))
story.append(Spacer(1, 18 * mm))
story.append(Paragraph('교실에서 함께 쓰는 소원 나무<br/>나무에 소원 카드를 달고, 하늘로 풍등을 띄워요.', S['subtitle']))
story.append(Spacer(1, 14 * mm))
story.extend(img('03-world-teacher.jpg', 82))
story.append(Spacer(1, 5 * mm))
story.append(Paragraph('https://jjuyalove.github.io/christmas-wish/', ParagraphStyle(
    'url', fontName='Nanum', fontSize=10.5, leading=15, textColor=NAVY, alignment=TA_CENTER)))
story.append(Paragraph('화면 버전 %s · 2026년 11월 29일' % PAGE_BUILD, ParagraphStyle(
    'ver', fontName='Nanum', fontSize=9, leading=14, textColor=SLATE, alignment=TA_CENTER)))
story.append(PageBreak())

# ================= 1 + 2.1 =================
story.append(Paragraph('1. 어떤 앱인가요', S['h1']))
story.append(Paragraph(
    '크리스마스 소원 나무는 교실에서 함께 쓰는 인터랙티브 웹앱입니다. 선생님이 수업 방을 열면 학생은 QR 코드로 '
    '들어와, 나무에 소원 카드를 달고 하늘로 풍등을 띄웁니다. 같은 수업에 들어온 사람의 화면에 소원이 실시간으로 나타납니다.',
    S['body']))
story.extend(bullets([
    '2.5D 광장에서 내 캐릭터가 걷고, 친구·가상 친구들과 소원 나무 앞에 모입니다.',
    '배경 테마 세 가지: 크리스마스 광장 · 라푼젤 호수 · 별밤 분홍나무',
    '휴대폰(세로·가로), 태블릿, PC 모두에서 쓸 수 있고, 홈 화면에 추가하면 앱처럼 열립니다.',
    '수업 하나에 강사 기기 6대까지 이어서 접속할 수 있습니다.',
]))
story.append(Paragraph('이 설명서의 그림은 모두 실제 라이브 화면을 캡처한 것입니다. 화면 버전 <b>%s</b> 기준입니다.' % PAGE_BUILD, S['note']))

story.append(Paragraph('2. 선생님(강사) 사용법', S['h1']))
story.append(Paragraph('2.1 수업 만들기', S['h2']))
story.extend(img('01-create-class.jpg', w_mm=72, caption='그림 1. 새 수업 만들기 - 수업 이름 · 수업 코드 · 강사 비밀번호 (눈 아이콘으로 비밀번호 보기)'))
story.extend(bullets([
    '라이브 주소를 열고 <b>새 수업 만들기</b>를 누릅니다.',
    '<b>수업 이름</b>(예: 5학년 3반), <b>수업 코드</b>(학생과 함께 쓰는 이름, 예: 1205-a), <b>강사 비밀번호</b>(6자 이상)를 넣습니다. 수업 코드 옆 주사위 버튼을 누르면 코드를 자동으로 만들어 줍니다.',
    '비밀번호 칸의 <b>눈 모양 아이콘</b>을 누르면 입력한 값이 보입니다(확인 칸에도 있습니다).',
    '<b>수업 방 만들기</b>를 누르면 방이 열리고, 만든 기기가 자동으로 강사 기기가 됩니다.',
]))
story.append(Paragraph('다른 기기에서 이어서 하려면 <b>수업 코드로 들어가기 (선생님)</b>에 코드와 비밀번호를 넣습니다. '
                       '강사 기기는 수업마다 6대까지입니다.', S['note']))

# ================= 2.2 + 2.3 =================
story.append(PageBreak())
story.append(Paragraph('2.2 이름과 캐릭터', S['h2']))
story.extend(img('02-character.jpg', 62, '그림 2. 내 캐릭터 꾸미기 - 기본 캐릭터 또는 직접 그리기'))
story.extend(bullets([
    '<b>선생님 이름</b>을 적고 캐릭터를 고릅니다. 기본 캐릭터(울라프 · 마크 블록 · 로블록스) 또는 <b>직접 그리기</b>.',
    '표정 · 장식(산타 · 루돌프 · 왕관) · 색상을 골라 나만의 캐릭터를 만듭니다.',
    '<b>전송하고 소원 광장으로 입장하기</b>를 누르면 광장으로 들어갑니다.',
]))

story.append(Paragraph('2.3 소원 광장', S['h2']))
story.extend(img('03-world-teacher.jpg', 72, '그림 3. 선생님 화면 - 나무 카드 · 풍등 · 아래 소원 입력'))
story.extend(bullets([
    '아래 <b>소원 / 채팅</b>을 눌러 소원을 적고 보냅니다. 보낸 소원은 나무 카드와 풍등으로 함께 나타납니다.',
    '오른쪽 위 <b>선생님 설정</b>에서 배경 테마 · 배경음악 · 가상 친구 · 채팅 켜기/끄기 · 금지어 · 소원 관리 · 소원초기화 · 학생 QR · 수업 종료를 다룹니다.',
    '카드를 톡 누르면(PC는 마우스를 올리면) 소원 전문이 말풍선으로 열립니다.',
    '소원·채팅·설정은 서버에 저장되어, 같은 수업의 다른 기기에도 바로 보입니다.',
]))

# ================= 2.4 + 2.5 =================
story.append(PageBreak())
story.append(Paragraph('2.4 소원 카드 · 이름표 · 말풍선', S['h2']))
story.extend(img('06-tooltip.jpg', w_mm=78, caption='그림 4. 내 소원의 확대 말풍선 - 위쪽 가운데에만 「삭제」가 나옵니다'))
story.extend(bullets([
    '카드 아래 <b>이름표는 언제나 작성자 이름</b>(최대 4자)입니다. ‘내 소원’ 같은 표시는 쓰지 않습니다.',
    '내가 쓴 소원은 <b>노란 테두리와 노란 이름표</b>로만 살짝 구분합니다.',
    '카드에는 캐릭터 그림을 달지 않습니다(작은 별 하나만). 카드가 작아져 나무를 가리지 않게 하기 위해서입니다.',
    '<b>내가 쓴 소원</b>의 말풍선에만 위쪽 가운데 <b>「삭제」</b> 단추가 나옵니다. 누르고 한 번 더 확인하면 그 소원 하나만 지워집니다(나무 카드와 풍등이 함께).',
    '다른 사람 소원의 말풍선에는 삭제 단추가 없습니다. 선생님도 남의 소원 말풍선에서는 지우지 않고 <b>소원 관리</b>에서 지웁니다.',
]))

story.append(Paragraph('2.5 소원 관리 (선생님 전용)', S['h2']))
story.extend(img('10-wish-admin.jpg', 80, '그림 5. 소원 관리 - 이름 · 문구 · 단 시각과 함께 보고 하나씩 지웁니다'))
story.extend(bullets([
    '<b>선생님 설정 → 소원 관리</b>를 누르면 이 수업의 소원이 목록으로 뜹니다. 친구가 새로 달면 목록도 바로 새로 그려집니다.',
    '<b>「삭제」</b>로 소원 하나씩, <b>「소원 전체 초기화」</b>로 한 번에 지웁니다. (확인 후 서버에서도 함께 지웁니다)',
    '선생님은 누구 소원이든 지울 수 있고, 학생은 자기가 쓴 소원만 지울 수 있습니다.',
]))

# ================= 2.6 + 2.7(목록) =================
story.append(PageBreak())
story.append(Paragraph('2.6 금지어 관리', S['h2']))
story.append(Paragraph('수업에서 쓰면 안 되는 말을 미리 정해 두면, 장난으로 쓴 욕설이나 부적절한 말이 소원·채팅으로 '
                       '올라오는 일을 막을 수 있습니다. 수업을 만들면 기본 목록이 자동으로 들어가고, 선생님은 우리 반에 맞게 고치기만 하면 됩니다.', S['body']))
story.extend(img('04-banned-words.jpg', 108, '그림 6. 금지어 관리 - 기본 금지어 49개가 자동으로 들어 있습니다'))
story.extend(bullets([
    '수업을 만들면 <b>기본 금지어 49개</b>가 자동으로 들어갑니다. (성적인 비속어·은어, 폭력·협박, 수업에서 장난으로 쓰는 욕설·초성)',
    '목록은 <b>60개까지</b> 저장됩니다. 필요 없는 말은 X로 지우고, 우리 반 말을 추가할 수 있습니다.',
    '<b>기본 금지어 채우기</b>를 누르면 빠진 기본 금지어만 다시 채웁니다.',
    '금지어가 들어간 소원·채팅은 전송되지 않고, 입력한 글은 그대로 남습니다. 띄어쓰기와 대소문자는 무시하고 찾습니다.',
    '예전에 만든 수업도 금지어 목록이 없으면 기본 금지어가 적용됩니다. (선생님이 일부러 빈 목록으로 저장한 수업은 그대로 비어 있습니다)',
]))
story.append(Paragraph('‘성적’(시험 성적) · ‘자살’ · ‘보지’ · ‘자지’ · ‘새끼’(새끼손가락, 강아지 새끼)처럼 정상적인 소원에도 '
                       '들어가는 말은 일부러 넣지 않았습니다.', S['note']))

story.append(PageBreak())
story.append(Paragraph('2.7 배경음악 · 우리 반 음악', S['h2']))
story.extend(img('11-music-list.jpg', w_mm=58, caption='그림 7. 배경음악 목록 맨 아래의 「음악 추가하기」'))
story.extend(bullets([
    '목록에서 크리스마스 음악 · 라푼젤 음악 · 잔잔한 음악 · 음악 끄기를 고릅니다.',
    '목록 맨 아래 <b>음악 추가하기</b>를 고르면 우리 반 음악을 넣는 창이 열립니다.',
]))
story.extend(img('12-music-add.jpg', 76, '그림 8. 우리 반 음악 - 내 기기 파일(한 곡 5MB까지) 또는 인터넷 오디오 주소, 최대 10곡'))
story.extend(bullets([
    '내 기기에 있는 mp3·m4a 파일(한 곡 <b>5MB까지</b>)이나 인터넷 오디오 주소를 넣습니다. <b>최대 10곡</b>.',
    '넣은 곡은 학생 화면에도 같이 들립니다. (유튜브·구글 드라이브 공유 주소는 재생되지 않습니다)',
    '고른 음악·테마는 학생 화면에도 그대로 적용됩니다.',
]))

story.append(PageBreak())
story.append(Paragraph('2.8 학생 초대 (QR) · 선생님 전용 링크', S['h2']))
story.extend(img('05-qr.jpg', w_mm=58, caption='그림 9. 학생 입장 QR - 아래쪽 선생님 전용 링크 상자에 선생님 주소와 복사 단추가 함께 있습니다'))
story.extend(bullets([
    '<b>학생 QR</b>을 누르면 QR 코드와 주소가 나옵니다. 학생은 스마트폰 카메라로 QR을 찍으면 입장 화면으로 바로 갑니다.',
    'QR 그림 서버가 막힌 학교 네트워크에서는 <b>주소 복사</b>로 주소를 복사해 학생에게 보냅니다.',
    '같은 창 아래쪽 <b>선생님 전용 링크</b>에 선생님 전용 주소(<b>...?room=수업코드&amp;mode=teacher</b>)와 <b>선생님 전용 링크 복사</b> 단추가 따로 있습니다. 학생에게 주는 주소와 섞이지 않게 학생에게는 보내지 마세요.',
    '선생님 전용 링크는 <b>즐겨찾기(북마크)</b>에 넣어 두면 좋습니다. 학생 링크를 열어 보다 화면이 꼬여도 이 링크로는 <b>항상 선생님 화면</b>으로 열립니다. (수업 코드가 함께 들어 있어도 강사 비밀번호는 그대로 필요합니다)',
    '수업 방 고르기(홈) 화면에도 <b>선생님 전용 링크 복사</b>가 있어 <b>...?mode=teacher</b> 주소를 바로 저장할 수 있습니다.',
    '한 번 강사로 들어온 기기는 <b>선생님 기기</b>로 기억되어, 기본 주소(파라미터 없이)로 열어도 학생 화면으로 끌려가지 않고 선생님 홈이 나옵니다.',
]))
story.extend(img('14-teacher-link-home.jpg', w_mm=92, caption='그림 10. 선생님 홈(수업 방 열기) 맨 아래의 선생님 전용 링크 복사'))
story.append(Paragraph('주소는 <b>https://jjuyalove.github.io/christmas-wish/?room=수업코드&amp;mode=student</b> 모양이고, '
                       '선생님 전용 주소는 여기에 <b>mode=teacher</b>가 붙습니다.', S['note']))

# ================= 2.9 =================
story.append(PageBreak())
story.append(Paragraph('2.9 방 이름 배지로 선생님 들어가기', S['h2']))
story.extend(img('13-teacher-login.jpg', w_mm=88, caption='그림 11. 학생 입장 화면의 방 이름 배지를 누르면 나오는 강사 비밀번호 창'))
story.extend(bullets([
    '학생 폰으로 들어가다가 선생님 화면이 필요하면 <b>학생 입장 화면의 방 이름 배지</b>(예: 크리스마스 소원 나무)를 누릅니다. 배지 모양은 그대로라 학생들은 누를 일이 없습니다.',
    '강사 비밀번호를 넣고 <b>선생님으로 들어가기</b>를 누르면 그 수업의 <b>선생님 화면으로 바로</b> 들어갑니다. 틀리면 안내만 나오고 학생 화면이 그대로 유지됩니다.',
    '학생은 비밀번호가 필요 없습니다. 창을 닫고 이름을 적으면 그대로 학생으로 들어갑니다.',
]))

# ================= 2.10 =================
story.append(Paragraph('2.10 수업 종료', S['h2']))
story.extend(img('09-ended.jpg', 86, '그림 12. 수업 종료 화면 - 「수업이 종료되었습니다」 한 줄만 보여 줍니다'))
story.extend(bullets([
    '<b>수업 종료</b>를 누르면 학생 화면이 종료 안내로 바뀌고, 이후에는 링크로도 들어올 수 없습니다.',
    '종료 화면에는 <b>「수업이 종료되었습니다」</b>만 크게 보여 줍니다. 선생님에게는 참여자 정리 결과와 함께 <b>수업 다시 열기 · 수업 삭제 · 홈으로</b> 버튼이 보입니다.',
    '<b>수업 삭제</b>를 누르면 소원·풍등·채팅·참여자 기록이 모두 지워지고 되돌릴 수 없습니다.',
]))

# ================= 3. 학생 =================
story.append(PageBreak())
story.append(Paragraph('3. 학생 사용법', S['h1']))
story.append(Paragraph('3.1 들어가기', S['h2']))
story.extend(img('07-student-entry.jpg', 76, '그림 13. 학생 입장 화면 - 이름을 적고 캐릭터를 만듭니다 (방 이름 배지를 누르면 선생님으로 들어가기)'))
story.extend(bullets([
    '선생님이 보여 준 <b>QR 코드</b>를 찍습니다(또는 받은 주소를 엽니다).',
    '<b>내 이름(닉네임)</b>을 적고 <b>다음: 캐릭터 만들기</b>를 누릅니다.',
    '캐릭터를 고르고 <b>전송하고 소원 광장으로 입장하기</b>를 누르면 광장에 들어갑니다.',
]))

story.append(Paragraph('3.2 광장에서', S['h2']))
story.extend(img('08-world-student.jpg', 74, '그림 14. 학생 화면 - 친구 소원 카드와 풍등이 실시간으로 나타납니다'))
story.extend(bullets([
    '<b>소원 / 채팅</b>을 눌러 소원을 적고 보냅니다.',
    '카드를 톡 누르면 누가 쓴 소원인지 <b>이름과 소원 내용</b>이 말풍선으로 보입니다.',
    '<b>내가 쓴 소원의 말풍선에만 「삭제」</b>가 보입니다. 다른 친구 소원은 지울 수 없고, 지우기 전에 한 번 더 물어봅니다.',
]))

# ================= 5 + 6 =================
story.append(PageBreak())
story.append(Paragraph('4. 한 반이 함께 쓸 때', S['h1']))
story.extend(bullets([
    '30~40명이 한 수업에 동시에 접속해도 되도록 접속자·소원 구독 한도를 넉넉히 잡았습니다(참여자 120 · 나무 소원 250 · 채팅 150).',
    '소원이 많아지면 카드가 <b>자동으로 작아집니다</b>. (12개까지 100% → 24개까지 88% → 40개까지 78% → 60개까지 62%) 카드가 겹치거나 나무 밖으로 나가지 않게 자리를 잡고, 화면 맨 위 설정 바에 가려지지 않게 그 아래부터 답니다.',
    '캐릭터는 30초마다 자리를 알리고, 10분 넘게 신호가 없는 캐릭터는 목록에서 정리됩니다.',
]))

story.append(Paragraph('5. 자주 묻는 것', S['h1']))
story.append(table([
    ('질문', '답'),
    ('소원을 지울 수 있는 사람은?', '선생님은 「소원 관리」에서 모든 소원을, 학생은 자기 소원 말풍선의 「삭제」로 자기 것만 지울 수 있습니다.'),
    ('카드 아래 이름이 잘 안 보여요', '이름표는 4자까지, 카드 바로 아래에 작게 붙습니다. 화면을 확대하면 더 잘 보입니다.'),
    ('왜 ‘내 소원’이라고 안 나오나요?', '누가 썼는지 이름으로 통일했습니다. 내 소원은 노란 테두리와 노란 이름표로 구분합니다.'),
    ('금지어는 몇 개까지 넣을 수 있나요?', '60개까지 저장됩니다. 기본 49개가 들어 있어 우리 반 말을 더 넣을 수 있습니다.'),
    ('소원이 사라졌어요', '선생님이 소원초기화(또는 소원 관리에서 삭제)를 했거나, 내가 말풍선의 「삭제」를 누른 경우입니다.'),
    ('휴대폰에서 화면이 잘려요', '세로·가로 모두 지원합니다. 오른쪽 아래 전체화면 버튼을 눌러 보세요.'),
    ('수업 코드를 잊어버렸어요', '학생은 QR만 있으면 됩니다. 선생님은 새 수업 코드로 수업을 새로 만들어 주세요.'),
    ('음악이 안 들려요', '학생 화면은 첫 터치 뒤에 소리가 납니다(휴대폰 브라우저 규칙). 화면을 한 번 누른 뒤 다시 들어 보세요.'),
    ('선생님 화면으로 돌아가려면?', '주소 뒤에 mode=teacher가 붙은 선생님 전용 링크로 열거나, 학생 입장 화면의 방 이름 배지를 눌러 강사 비밀번호를 넣습니다. 강사로 들어온 기기는 기본 주소로 열어도 선생님 홈이 나옵니다.'),
], NAVY, colors.HexColor('#d5dced'), (0.34, 0.66)))

story.append(Spacer(1, 6 * mm))
story.append(Paragraph('6. 개발 메모', S['h1']))
story.extend(bullets([
    '<b>index.html</b> 한 파일이 화면 전체입니다. 소원·참여자·설정은 Firebase Firestore(<b>christmas-wish-6bd1a</b>)에, 파일은 GitHub Pages로 배포합니다.',
    '<b>firestore.rules</b> — 방·소원·채팅·음악 조각의 접근 규칙(소원 삭제는 강사 또는 쓴 사람만).',
    '<b>version.json</b>의 build와 index.html의 APP_BUILD는 같은 값이어야 합니다. 화면을 고칠 때 둘 다 올립니다.',
    '<b>?app=test-...</b> 를 붙이면 시험용 저장 공간에서 실제 수업 데이터와 섞이지 않고 시험할 수 있습니다.',
    '<b>docs/build_manual_pdf.py</b> — 이 설명서를 만드는 스크립트입니다. docs/images/ 캡처를 새로 넣고 다시 돌리면 PDF가 갱신됩니다.',
]))

# ================= 7. 버전 기록 =================
story.append(PageBreak())
story.append(Paragraph('7. 화면 버전 기록', S['h1']))
story.append(table([
    ('버전', '바뀐 것'),
    ('2026-11-29-19', '배지로 강사 입장할 때 주소도 mode=teacher로 바꿔 새로고침해도 선생님 화면 유지'),
    ('2026-11-29-18', '학생 입장 화면의 방 이름 배지를 눌러 강사 비밀번호를 넣으면 선생님으로 바로 들어가기(틀리면 학생 화면 유지)'),
    ('2026-11-29-17', '선생님 전용 링크(?mode=teacher) 추가 · QR 창과 홈 화면에 선생님 전용 링크 복사 단추'),
    ('2026-11-29-16', '소원이 30~60개일 때 카드를 조금 더 작게 (상단 바 아래에서도 겹치지 않게)'),
    ('2026-11-29-15', '카드 자리 겹침 완화를 120회까지 (소원이 많고 나무가 좁은 테마에서도)'),
    ('2026-11-29-14', '소원 카드가 화면 맨 위 설정 바에 가려지지 않게 상단 안전선 아래부터 달기'),
    ('2026-11-29-13', '한 반 30~40명 동시 접속 대비(참여자 120 · 소원 250) · 소원이 많을수록 카드 작게 · 자리 겹침 완화 70회'),
    ('2026-11-29-12', '말풍선·소원 관리에서 ‘테스트선생님님의 소원’처럼 ‘님’이 겹치지 않게 정리'),
    ('2026-11-29-11', '카드의 X 배지 제거 · 내 소원 말풍선 위쪽 가운데 「삭제」 · 선생님 「소원 관리」(목록·개별 삭제·전체 초기화·실시간)'),
    ('2026-11-29-10', '수업 종료 화면에서 부가 안내 문구를 빼고 「수업이 종료되었습니다」만 보이게 정리'),
    ('2026-11-29-9', '소원 카드 이름표를 작성자 이름으로 통일 · 학생은 내 소원만 / 선생님은 모든 소원 삭제 · 기본 금지어 49개 자동 적용'),
    ('2026-11-29-8', '소원 카드를 실제 나무 잎 윤곽 안쪽에만 달도록 조정'),
    ('2026-11-29-7', '카드에서 작성자 미니 캐릭터 제거 · 라푼젤 상단 가지에도 소원 달기 · 음악 목록의 「음악 추가하기」 · 비밀번호 눈 모양 버튼'),
], AMBER, colors.HexColor('#e3d6bf'), (0.24, 0.76)))

story.append(Spacer(1, 8 * mm))
story.append(Paragraph('문의·수정 요청은 라이브 주소의 선생님 설정에서 「수업 삭제」로 시험용 방을 지운 뒤, '
                       '저장소(jjuyalove/christmas-wish)의 이슈로 남겨 주세요.', S['note']))

doc = BaseDocTemplate(OUT, pagesize=A4, leftMargin=LM, rightMargin=RM, topMargin=TM, bottomMargin=BM,
                      title='크리스마스 소원 나무 사용 설명서', author='이주영')
frame = Frame(LM, BM, CONTENT_W, PAGE_H - TM - BM, id='body', showBoundary=0)
doc.addPageTemplates([
    PageTemplate(id='cover', frames=[frame], onPage=cover_page),
    PageTemplate(id='body', frames=[frame], onPage=footer),
])
doc.build(story)
print('saved', OUT, os.path.getsize(OUT) // 1024, 'KB')
