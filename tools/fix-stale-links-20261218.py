#!/usr/bin/env python3
"""2026-12-18 금요일 정기 점검 수정 스크립트.

1) 폐쇄된 네이버 스마트스토어(smartstore.naver.com/petschury) 링크 제거
   - 헤더 .btn-store-nav, 모바일메뉴 .mobile-store-box, 홈 #store 섹션
2) 구 도메인(www.agrokorea.kr, TLS 만료) 링크 제거 → 공지 카드를 정적 카드로
3) 링크 없는 뉴스 카드의 '기사 읽기 →' 가짜 어포던스 제거
4) 영어 페이지 내부 링크 교정(/about.html, /contact.html, /privacy.html)
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {'.git', 'assets', 'node_modules'}


def html_files():
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if f.endswith('.html'):
                yield os.path.join(dp, f)


def find_div_end(s, start):
    """start는 '<div' 시작 위치. 같은 깊이의 닫는 '</div>' 끝 위치+1 반환."""
    i = start
    depth = 0
    while True:
        m = re.compile(r'<(/?)div\b', re.I).search(s, i)
        if not m:
            return -1
        if m.group(1):
            depth -= 1
            if depth == 0:
                return s.index('>', m.end()) + 1
        else:
            depth += 1
        i = m.end()


ARROW_RE = re.compile(r'\s*<span class="nc-arrow">[^<]*</span>')


def strip_arrows_in_div_cards(s):
    out = []
    i = 0
    changed = 0
    pat = re.compile(r'<div class="news-card[^"]*"[^>]*>')
    while True:
        m = pat.search(s, i)
        if not m:
            out.append(s[i:])
            break
        end = find_div_end(s, m.start())
        if end < 0:
            out.append(s[i:])
            break
        block = s[m.start():end]
        new_block, n = ARROW_RE.subn('', block)
        changed += n
        out.append(s[i:m.start()])
        out.append(new_block)
        i = end
    return ''.join(out), changed


def strip_store_nav(s):
    s = re.sub(r'[ \t]*<a class="btn-store-nav"[\s\S]*?</a>\n?', '', s)
    s = re.sub(r'[ \t]*<div class="mobile-store-box">[\s\S]*?</a>\s*</div>\n?', '', s)
    return s


def strip_store_section(s):
    return re.sub(r'[ \t]*<section class="section" style="padding-top:0" id="store"[\s\S]*?</section>\n\n?', '', s)


def dekey_old_domain(s):
    """구 도메인 링크를 정적 카드(<div>)로 바꾸고 화살표 문구를 제거."""
    pat = re.compile(r'<a class="news-card([^"]*)"(?=[^>]*https://www\.agrokorea\.kr)[^>]*>([\s\S]*?)</a>')
    count = 0

    def repl(m):
        nonlocal count
        count += 1
        inner = ARROW_RE.sub('', m.group(2))
        return '<div class="news-card%s">%s</div>' % (m.group(1), inner)

    return pat.subn(repl, s)


def fix_en_links(rel, s):
    if rel == 'en/index.html':
        s = s.replace('href="/about.html"', 'href="about.html"')
        s = s.replace('href="/contact.html"', 'href="contact.html"')
    if rel.startswith('en/products/'):
        s = s.replace('href="/privacy.html"', 'href="../privacy.html"')
    return s


def main():
    total = {'store_nav': 0, 'store_section': 0, 'old_domain': 0, 'arrows': 0, 'en_links': 0}
    for path in sorted(html_files()):
        rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
        with open(path, encoding='utf-8') as fh:
            s = original = fh.read()

        before = s.count('btn-store-nav') + s.count('mobile-store-box')
        s = strip_store_nav(s)
        total['store_nav'] += before - (s.count('btn-store-nav') + s.count('mobile-store-box'))

        if 'id="store"' in s:
            n = s.count('id="store"')
            s = strip_store_section(s)
            total['store_section'] += n if 'id="store"' not in s else 0

        s, n_old = dekey_old_domain(s)
        total['old_domain'] += n_old

        if 'news.html' in rel:
            s, n_arrow = strip_arrows_in_div_cards(s)
            total['arrows'] += n_arrow

        new = fix_en_links(rel, s)
        if new != s:
            total['en_links'] += 1
            s = new

        if s != original:
            with open(path, 'w', encoding='utf-8') as fh:
                fh.write(s)
            print('updated', rel)

    print('summary', total)


if __name__ == '__main__':
    sys.exit(main())
