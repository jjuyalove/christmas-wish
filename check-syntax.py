#!/usr/bin/env python3
"""index.html 안의 <script> 블록을 꺼내 문법을 검사한다 (tree-sitter 자바스크립트 파서)."""
import re
import sys

from tree_sitter import Language, Parser
import tree_sitter_javascript as tsjs

JS = Language(tsjs.language())
parser = Parser(JS)

src = open('index.html', encoding='utf-8').read()
blocks = re.finditer(r'<script(?P<attrs>[^>]*)>(?P<body>.*?)</script>', src, re.S)

total = 0
errors = 0
for i, m in enumerate(blocks, 1):
    attrs = m.group('attrs') or ''
    body = m.group('body')
    offset = m.start('body')
    line0 = src.count('\n', 0, offset) + 1
    tree = parser.parse(body.encode('utf-8'))
    total += 1
    stack = [tree.root_node]
    bad = []
    while stack:
        node = stack.pop()
        if node.is_error:
            bad.append(node)
        elif node.has_error:
            stack.extend(node.children)
        else:
            stack.extend(node.children)
    if tree.root_node.has_error:
        errors += 1
        print(f'❌ script #{i} (html line {line0}, attrs={attrs.strip()[:40]}) 문법 오류')
        for node in bad[:6]:
            row = body[:node.start_byte].count('\n') + 1
            col = node.start_byte - (body.rfind('\n', 0, node.start_byte) + 1) + 1
            text = node.text.decode('utf-8', 'replace')[:200].replace('\n', '\\n')
            print(f'   - html {line0 + row - 1}:{col}  {node.type}: {text}')
    else:
        print(f'✅ script #{i} (html line {line0}, attrs={attrs.strip()[:40]}) 정상')

print(f'\n총 {total}개 script 블록 중 오류 {errors}개')
sys.exit(1 if errors else 0)
