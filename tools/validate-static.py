#!/usr/bin/env python3
"""정적 사이트 검증: HTML 태그 균형, 내부 링크, JSON-LD, 외부 링크 정책.

node가 없는 환경에서 tools/validate-site.mjs 대신 돌리는 검사.
"""
import json
import os
import re
import sys
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP = {'.git', 'assets', 'node_modules'}
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link',
        'meta', 'param', 'source', 'track', 'wbr'}


class Balance(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        if tag in VOID:
            return
        self.stack.append((tag, self.getpos()))

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack:
            self.errors.append('stray </%s> at %s' % (tag, self.getpos()))
            return
        if self.stack[-1][0] == tag:
            self.stack.pop()
        else:
            # 허용되지 않는 교차: 가장 가까운 동일 태그까지 닫힌 것으로 본다
            names = [t for t, _ in self.stack]
            if tag in names:
                idx = len(names) - 1 - names[::-1].index(tag)
                for t, pos in self.stack[idx:]:
                    self.errors.append('unclosed <%s> opened at %s (closed by </%s>)'
                                       % (t, pos, tag))
                del self.stack[idx:]
            else:
                self.errors.append('stray </%s> at %s' % (tag, self.getpos()))


def pages():
    out = []
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP]
        for f in fn:
            # 네이버·구글 소유확인용 평문 파일은 검사 대상이 아니다
            if f.endswith('.html') and not f.startswith(('naver', 'google')):
                out.append(os.path.join(dp, f))
    return sorted(out)


def main():
    problems = []
    page_list = pages()
    for path in page_list:
        rel = os.path.relpath(path, ROOT).replace(os.sep, '/')
        src = open(path, encoding='utf-8').read()

        b = Balance()
        b.feed(src)
        b.close()
        if b.stack:
            problems.append('%s: unclosed at EOF %s' % (rel, [t for t, _ in b.stack]))
        for e in b.errors:
            problems.append('%s: %s' % (rel, e))

        # 내부 링크/이미지 존재 여부
        for attr in ('href', 'src'):
            for m in re.finditer(attr + r'="([^"]+)"', src):
                u = m.group(1).replace('&amp;', '&')
                if re.match(r'^(https?:|mailto:|tel:|data:|#|javascript:)', u):
                    continue
                target = os.path.normpath(os.path.join(
                    os.path.dirname(path), unquote(urlsplit(u).path)))
                if not os.path.exists(target):
                    problems.append('%s: missing %s -> %s' % (rel, attr, u))

        # id 중복
        ids = re.findall(r'\sid="([^"]+)"', src)
        dup = {i for i in ids if ids.count(i) > 1}
        if dup:
            problems.append('%s: duplicate id %s' % (rel, sorted(dup)))

        # JSON-LD 파싱
        for m in re.finditer(r'<script[^>]*application/ld\+json[^>]*>([\s\S]*?)</script>', src):
            try:
                json.loads(m.group(1))
            except Exception as exc:
                problems.append('%s: JSON-LD parse error %s' % (rel, exc))

        # 폐쇄 판매처·만료 도메인 잔존
        for bad in ('smartstore.naver.com', 'www.agrokorea.kr', 'agrokorea.kr/kor'):
            if bad in src:
                problems.append('%s: stale reference %s' % (rel, bad))

        # h1 개수
        h1 = len(re.findall(r'<h1\b', src))
        if h1 != 1:
            problems.append('%s: h1 count %d' % (rel, h1))

    # index FAQ 화면 문구 ↔ FAQPage 스키마 일치
    idx = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    visible = re.findall(r'<h3 class="faq-q">Q\. (.+?)</h3>\s*<p class="faq-a">(.+?)</p>', idx, re.S)
    schema = json.loads(re.search(r'<script id="geo-dynamic-schema" type="application/ld\+json">([\s\S]*?)</script>', idx).group(1))
    faq = [n for n in schema['@graph'] if n.get('@type') == 'FAQPage'][0]
    for (q, a), ent in zip(visible, faq['mainEntity']):
        if q.strip() != ent['name'].strip():
            problems.append('FAQ question mismatch: %r vs %r' % (q, ent['name']))
        if a.strip() != ent['acceptedAnswer']['text'].strip():
            problems.append('FAQ answer mismatch: %r' % q)

    print('pages checked:', len(page_list))
    print('FAQ entries compared:', len(visible), '/', len(faq['mainEntity']))
    if problems:
        print('PROBLEMS:', len(problems))
        for p in problems:
            print(' -', p)
        return 1
    print('ALL CHECKS PASSED')
    return 0


if __name__ == '__main__':
    sys.exit(main())
