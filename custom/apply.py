#!/usr/bin/env python3
"""webhwp 사용자 수정 적용 스크립트.

rhwp-studio를 `RHWP_WITHOUT_HWPCTRL=1 npx vite build --base ./ --outDir dist-rel`로 빌드한 뒤
그 결과 폴더(dist)에 이 저장소의 사용자 수정을 적용한다.

사용: python3 custom/apply.py <dist-rel 경로> <rhwp 버전(예: 0.9.2)>

하는 일
1. 불필요 파일 제거(samples/, *.d.ts)
2. manifest.webmanifest: 이름, start_url·scope './', 파일 연결을 .hwp/.hwpx로 나누고 문서 아이콘 지정
3. index.html: 제목, 수식 글꼴 대체 표시 보정(eqfix.html), 설치 창 스크립트(head.html), 도구 메뉴 항목(menu.html),
   안내창·업데이트 알림(body.html, update.html) 삽입, 버전 문자열 기록
4. sw.js: 수정한 index.html·manifest의 precache revision(md5) 갱신
"""
import hashlib
import json
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TOOL_ITEM = ('<div class="md-item" data-cmd="tool:options"><span class="md-icon"></span>'
             '<span class="md-label" data-i18n="command.tool.options.label">환경 설정</span></div>')


def block(name):
    with open(os.path.join(HERE, name), encoding='utf-8') as f:
        return f.read()


def main(dist, version):
    if not re.fullmatch(r'\d+\.\d+\.\d+', version):
        sys.exit('버전 형식이 잘못됐습니다: ' + version)

    # 1. 불필요 파일
    shutil.rmtree(os.path.join(dist, 'samples'), ignore_errors=True)
    for n in os.listdir(dist):
        if n.endswith('.d.ts'):
            os.remove(os.path.join(dist, n))

    # 2. manifest
    mp = os.path.join(dist, 'manifest.webmanifest')
    with open(mp, encoding='utf-8') as f:
        m = json.load(f)
    icons = lambda k: [{'src': f'icons/file-{k}-256.png', 'sizes': '256x256', 'type': 'image/png'},
                       {'src': f'icons/file-{k}-48.png', 'sizes': '48x48', 'type': 'image/png'}]
    m.update(name='웹 한글 편집기', short_name='한글편집기', start_url='./', scope='./')
    m['file_handlers'] = [
        {'action': './', 'accept': {'application/x-hwp': ['.hwp']}, 'icons': icons('hwp')},
        {'action': './', 'accept': {'application/hwp+zip': ['.hwpx'], 'application/xml': ['.hml'],
                                    'text/xml': ['.hml']}, 'icons': icons('hwpx')},
    ]
    with open(mp, 'w', encoding='utf-8') as f:
        json.dump(m, f, ensure_ascii=False, separators=(',', ':'))

    # 3. index.html
    ip = os.path.join(dist, 'index.html')
    with open(ip, encoding='utf-8') as f:
        s = f.read()
    for need, what in [('</head>', 'head 끝'), ('</body>', 'body 끝'), (TOOL_ITEM, '도구 메뉴의 환경 설정 항목')]:
        if s.count(need) != 1:
            sys.exit(f'index.html 구조가 바뀌었습니다: {what}을(를) 찾지 못했습니다. 삽입 위치를 다시 확인하세요.')
    s = re.sub(r'<title>[^<]*</title>', '<title>웹 한글 편집기</title>', s, count=1)
    s = s.replace('</head>', block('eqfix.html') + block('head.html') + '</head>', 1)
    s = s.replace(TOOL_ITEM, TOOL_ITEM + block('menu.html'), 1)
    s = s.replace('</body>', block('body.html') + block('update.html') + '</body>', 1)
    s = s.replace('__AW_RHWP_VERSION__', version)
    with open(ip, 'w', encoding='utf-8') as f:
        f.write(s)

    # 4. sw.js revision
    sp = os.path.join(dist, 'sw.js')
    with open(sp, encoding='utf-8') as f:
        sw = f.read()
    for name in ('index.html', 'manifest.webmanifest'):
        with open(os.path.join(dist, name), 'rb') as f:
            h = hashlib.md5(f.read()).hexdigest()
        sw, n = re.subn(r'(url:"' + re.escape(name) + r'",revision:")[0-9a-f]+(")', r'\g<1>' + h + r'\g<2>', sw)
        if n != 1:
            sys.exit(f'sw.js에서 {name} 항목을 찾지 못했습니다.')
    with open(sp, 'w', encoding='utf-8') as f:
        f.write(sw)
    print('적용 완료:', dist, 'rhwp', version)


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
