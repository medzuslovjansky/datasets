#!/usr/bin/env python3
"""How much the articles in data/titles.tsv are read, from the Wikimedia pageview dumps.

  fetch:  the latest monthly pageview_complete dump of user views, bzip2 as published, on stdout
  sum:    its decompressed lines on stdin -> one TSV row per item of the table on stdout

A view of a redirect in data/redirects.tsv counts for the article it leads to.
The main page (Q5296) is left out: its views are of the site, not of a subject.
"""
import csv
import datetime
import hashlib
import os
import sys
import urllib.error
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))  # -I drops the script's own directory
from titles import DUMPS, SITES, get
from redirects import targets

LANGS = [lang for lang in SITES if lang != 'en']
MAIN_PAGE = 'Q5296'
WIKI = {f'{lang}.wikipedia'.encode(): lang for lang in LANGS}
CHUNK = 1 << 20


def fetch(out):
    """Wikimedia publishes no checksum for these dumps: the sha1 in $SOURCES is of the bytes read."""
    month = datetime.date.today().replace(day=1)
    tried = []
    for _ in range(2):  # last month's dump comes out weeks late: then the month before
        month = (month - datetime.timedelta(days=1)).replace(day=1)
        url = f'{DUMPS}/other/pageview_complete/monthly/{month:%Y}/{month:%Y-%m}/pageviews-{month:%Y%m}-user.bz2'
        tried.append(url)
        try:
            src = get(url)
            break
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
    else:
        raise IOError('no pageview dump at ' + ' or '.join(tried))
    size, n, h = int(src.headers['Content-Length']), 0, hashlib.sha1()
    while chunk := src.read(CHUNK):
        n += len(chunk)
        h.update(chunk)
        out.write(chunk)
    if n != size:
        raise IOError(f'{url}: read {n} bytes of {size}')
    if os.environ.get('SOURCES'):
        with open(os.environ['SOURCES'], 'a') as f:
            f.write(f'{url}\t{h.hexdigest()}\n')


def with_redirects(titles, lines):
    """Adds "qid<TAB>lang<TAB>title" redirect lines to lang -> {title: qid}; an article keeps its title."""
    for line in lines:
        qid, lang, title = line.rstrip('\n').split('\t')
        titles[lang].setdefault(title, qid)
    return titles


def count(lines, titles):
    """Dump lines -> ({qid: {lang: views}}, {lang: lines matched}).
    A line: wiki, title, page id (or null), access method, views, views by day."""
    views, matched = defaultdict(lambda: defaultdict(int)), Counter()
    for line in lines:
        f = line.split(b' ')
        lang = WIKI.get(f[0])
        if not lang:
            continue
        if len(f) != 6 or not f[4].isdigit():
            raise ValueError(f'not a pageview line: {line[:200]!r}')
        if qid := titles[lang].get(f[1].decode(errors='replace').replace('_', ' ')):
            views[qid][lang] += int(f[4])
            matched[lang] += 1
    views.pop(MAIN_PAGE, None)
    return views, matched


def sum_(inp, out):
    with open('data/redirects.tsv') as f:
        titles = with_redirects(targets(LANGS), f)
    views, matched = count(inp, titles)
    print(' '.join(f'{lang}:{matched[lang]}' for lang in LANGS), file=sys.stderr)
    items = len({qid for t in titles.values() for qid in t.values()})
    # almost every item is read in a month (99.98 % in October 2026): far fewer means a wrong dump or format
    if missing := [lang for lang in LANGS if not matched[lang]]:
        sys.exit(f'no views matched in {" ".join(missing)}')
    if len(views) < 0.9 * items:
        sys.exit(f'views of {len(views)} items of {items}')
    w = csv.writer(out, delimiter='\t', lineterminator='\n')
    w.writerow(['qid', *LANGS])
    for qid in sorted(views, key=lambda q: int(q[1:])):
        w.writerow([qid, *(views[qid].get(lang, '') for lang in LANGS)])


def demo():
    titles = with_redirects({lang: {} for lang in LANGS} | {
        'ru': {'Казань': 'Q900', 'Заглавная страница': MAIN_PAGE},
        'pl': {'Kazań': 'Q900', 'Kazan': 'Q2'},
    }, ['Q900\tru\tКазан\n', 'Q900\tpl\tKazan\n'])
    assert titles['ru']['Казан'] == 'Q900' and titles['pl']['Kazan'] == 'Q2'
    views, matched = count([
        b'ru.wikipedia ' + 'Казань'.encode() + b' 123 desktop 100 A50B50\n',
        b'ru.wikipedia ' + 'Казань'.encode() + b' 123 mobile-web 30 C30\n',
        b'ru.wikipedia ' + 'Казан'.encode() + b' 456 desktop 5 A5\n',
        b'ru.wikipedia ' + 'Заглавная_страница'.encode() + b' 1 desktop 9000 A9000\n',
        b'ru.wikiquote ' + 'Казань'.encode() + b' 7 desktop 1000 A1000\n',
        b'pl.wikipedia ' + 'Kazań'.encode() + b' null desktop 3 A3\n',
        b'pl.wikipedia Kazan 9 desktop 4 A4\n',
        b'uk.wikipedia ' + 'Казань'.encode() + b' 8 desktop 9 A9\n',
    ], titles)
    assert views == {'Q900': {'ru': 135, 'pl': 3}, 'Q2': {'pl': 4}}, views
    assert matched == {'ru': 4, 'pl': 2}, matched
    try:
        count([b'ru.wikipedia X 1 desktop many A1\n'], titles)
        raise AssertionError('a bad count passed')
    except ValueError as e:
        assert 'not a pageview line' in str(e)
    print('ok')


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == 'fetch':
        fetch(sys.stdout.buffer)
    elif mode == 'sum':
        sum_(sys.stdin.buffer, sys.stdout)
    elif mode == 'demo':
        demo()
    else:
        sys.exit(__doc__)
