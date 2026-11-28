#!/usr/bin/env python3
"""Alternative names of the articles in data/titles.tsv, from each Wikipedia's redirects.

  redirects.py <lang>...   -> "qid<TAB>lang<TAB>redirect title" lines on stdout

A redirect is kept when it is an article-namespace page that points to the whole of an
article in the table; redirects to a section (Foo#Bar) name a part, not the item.
"""
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))  # -I drops the script's own directory
from titles import SITES, UNESCAPE, dump

csv.field_size_limit(1 << 20)
QUOTED = rb"'((?:[^'\\]|\\.)*)'"  # an SQL string, escapes included
REDIRECT = re.compile(rb"\((\d+),0," + QUOTED + rb",'',''\)[,;]\n")  # rd_from, rd_namespace 0, rd_title, no interwiki, no fragment
PAGE = re.compile(rb"\((\d+),0," + QUOTED + rb",1,\d,")  # page_id, namespace 0, title, is_redirect 1


def title(raw):
    return UNESCAPE.sub(r'\1', raw.decode()).replace('_', ' ')


def targets(langs):
    """lang -> {article title: qid} for the rows of the table."""
    out = {lang: {} for lang in langs}
    with open('data/titles.tsv') as f:
        r = csv.reader(f, delimiter='\t', quoting=csv.QUOTE_NONE)
        cols = next(r)
        idx = [(cols.index(lang), lang) for lang in langs]
        for row in r:
            for i, lang in idx:
                if row[i]:
                    out[lang][row[i]] = row[0]
    return out


def redirects(lang, target):
    site = SITES[lang]
    src = {}  # redirect page id -> qid of its target
    for line in dump(site, 'redirect.sql.gz'):
        m = REDIRECT.fullmatch(line)
        if m and (qid := target.get(title(m[2]))):
            src[int(m[1])] = qid
    for line in dump(site, 'page.sql.gz'):
        m = PAGE.match(line)
        if m and (qid := src.get(int(m[1]))):
            yield qid, lang, title(m[2])


def demo():
    assert REDIRECT.fullmatch(b"(574,0,'\xd0\x9b\xd0\xb8_x','',''),\n")
    assert not REDIRECT.fullmatch(b"(556,2,'Borislav','',''),\n")
    assert not REDIRECT.fullmatch(b"(575,0,'Foo','','Section'),\n")
    m = PAGE.match(b"(556,0,'O\\'Neill_(x)',1,0,0.01,'2024','2024',1,27,'wikitext',NULL),\n")
    assert m and title(m[2]) == "O'Neill (x)"
    assert not PAGE.match(b"(558,0,'Foo',0,0,0.39,'2026','2026',1,2,'wikitext',NULL),\n")
    print('ok')


if __name__ == '__main__':
    if sys.argv[1:] == ['demo']:
        demo()
    elif sys.argv[1:]:
        langs = sys.argv[1:]
        t = targets(langs)
        for lang in langs:
            n = 0
            for row in redirects(lang, t[lang]):
                sys.stdout.write('%s\t%s\t%s\n' % row)
                n += 1
            print(f'{lang}: {n} redirects', file=sys.stderr, flush=True)
    else:
        sys.exit(__doc__)
