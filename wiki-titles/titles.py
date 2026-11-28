#!/usr/bin/env python3
"""Wikidata sitelinks -> a wide table of article titles in the Slavic Wikipedias.

  filter: the latest wb_items_per_site dump -> "qid<TAB>lang<TAB>title" lines, articles only
  pivot:  those lines sorted by qid on stdin -> one TSV row per item on stdout
"""
import csv
import gzip
import hashlib
import io
import json
import os
import re
import sys
import urllib.request
from itertools import groupby

DUMPS = 'https://dumps.wikimedia.org'
UA = {'User-Agent': 'medzuslovjansky-datasets/0.1 (dataset build script)'}

# column -> Wikidata site id; the order is the column order of the table
SITES = {
    'isv': 'isvwiki', 'en': 'enwiki',
    'ru': 'ruwiki', 'be': 'bewiki', 'be-tarask': 'be_x_oldwiki', 'uk': 'ukwiki', 'rue': 'ruewiki',
    'pl': 'plwiki', 'csb': 'csbwiki', 'szl': 'szlwiki', 'cs': 'cswiki', 'sk': 'skwiki',
    'hsb': 'hsbwiki', 'dsb': 'dsbwiki',
    'sl': 'slwiki', 'hr': 'hrwiki', 'bs': 'bswiki', 'sr': 'srwiki', 'sh': 'shwiki',
    'mk': 'mkwiki', 'bg': 'bgwiki', 'cu': 'cuwiki', 'rsk': 'rskwiki',
}
BRANCH = {
    **dict.fromkeys(['ru', 'be', 'be-tarask', 'uk', 'rue', 'rsk'], 'east'),
    **dict.fromkeys(['pl', 'csb', 'szl', 'cs', 'sk', 'hsb', 'dsb'], 'west'),
    **dict.fromkeys(['sl', 'hr', 'bs', 'sr', 'sh', 'mk', 'bg', 'cu'], 'south'),
}


def keep(langs):
    """A row is kept when it has an Interslavic title or all three branches."""
    return 'isv' in langs or len({BRANCH[l] for l in langs if l in BRANCH}) == 3

ROW = re.compile(rb"\(\d+,(\d+),'(%s)','(.*)'\)[,;]\n" % '|'.join(SITES.values()).encode())
UNESCAPE = re.compile(r'\\(.)')


def parse(line):
    """One SQL value row -> (qid, lang, title), or None for other sites and SQL noise."""
    m = ROW.fullmatch(line)
    if not m:
        return None
    qid, site, title = m.groups()
    return int(qid), BY_SITE[site.decode()], UNESCAPE.sub(r'\1', title.decode())


BY_SITE = {site: lang for lang, site in SITES.items()}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120)


class Checked(io.RawIOBase):
    """A download that raises at its end unless its sha1 is the one Wikimedia published."""

    def __init__(self, raw, sha1, url):
        self.raw, self.sha1, self.url, self.h = raw, sha1, url, hashlib.sha1()

    def readable(self):
        return True

    def readinto(self, b):
        n = self.raw.readinto(b)
        if n:
            self.h.update(memoryview(b)[:n])
        elif self.h.hexdigest() != self.sha1:
            raise IOError(f'{self.url}: sha1 {self.h.hexdigest()}, Wikimedia published {self.sha1}')
        return n


def dump(site, name):
    """One file of the run behind {site}/latest/, decompressed and checked; its URL and sha1 go to $SOURCES."""
    rss = get(f'{DUMPS}/{site}/latest/{site}-latest-{name}-rss.xml').read().decode()
    day = re.search(rf'{site}/(\d{{8}})', rss)[1]
    file = f'{site}-{day}-{name}'
    sums = get(f'{DUMPS}/{site}/{day}/{site}-{day}-sha1sums.txt').read().decode()
    sha1 = next(line.split()[0] for line in sums.splitlines() if line.endswith(' ' + file))
    url = f'{DUMPS}/{site}/{day}/{file}'
    if os.environ.get('SOURCES'):
        with open(os.environ['SOURCES'], 'a') as f:
            f.write(f'{url}\t{sha1}\n')
    return gzip.open(io.BufferedReader(Checked(get(url), sha1, url), 1 << 20))


def namespaces(site):
    """Lower-cased names of every non-article namespace of one wiki, from its dump."""
    q = json.load(dump(site, 'siteinfo-namespaces.json.gz'))['query']
    names = set()
    for ns in q['namespaces'].values():
        if ns['id'] != 0:
            names |= {ns['*'].lower(), ns.get('canonical', '').lower()}
    names |= {a['*'].lower() for a in q['namespacealiases'] if a['id'] != 0}
    return names - {''}


def is_article(title, ns_names):
    prefix, colon, _ = title.partition(':')
    return not (colon and prefix.lower() in ns_names)


def filter_(out):
    ns = {lang: namespaces(site) for lang, site in SITES.items()}
    for line in dump('wikidatawiki', 'wb_items_per_site.sql.gz'):
        row = parse(line)
        if row and is_article(row[2], ns[row[1]]):
            out.write('%d\t%s\t%s\n' % row)


def pivot(inp, out):
    w = csv.writer(out, delimiter='\t', lineterminator='\n')
    w.writerow(['qid', *SITES])
    rows = (line.rstrip('\n').split('\t', 2) for line in inp)
    for qid, group in groupby(rows, key=lambda r: r[0]):
        titles = {lang: title for _, lang, title in group}
        if keep(titles):
            w.writerow(['Q' + qid, *(titles.get(lang, '') for lang in SITES)])


def demo():
    assert parse(b"(6531,3643845,'afwiki','Azanian People\\'s Liberation Army'),\n") is None
    assert parse(b"(1,159,'ruwiki','\xd0\xa0\xd0\xbe\xd1\x81\xd1\x81\xd0\xb8\xd1\x8f'),\n") == (159, 'ru', 'Россия')
    assert parse(b"(2,5,'enwiki','O\\'Neill \\\"x\\\"');\n") == (5, 'en', 'O\'Neill "x"')
    assert parse(b"INSERT INTO `wb_items_per_site` VALUES\n") is None
    ns = {'категория', 'category'}
    assert not is_article('Категория:Реки', ns) and is_article('Миссия: невыполнима', ns)
    out = io.StringIO()
    pivot(['159\tru\tРоссия\n', '159\tpl\tRosja\n', '159\tsr\tРусија\n',
           '160\ten\tX\n', '160\tru\tИкс\n', '160\tuk\tІкс\n', '160\tpl\tIks\n',
           '161\tisv\tPes\n', '161\tru\tСобака\n'], out)
    lines = out.getvalue().splitlines()
    assert len(lines) == 3 and lines[1].startswith('Q159\t\t\tРоссия') and lines[2].startswith('Q161\tPes'), lines
    sha1 = hashlib.sha1(b'abc').hexdigest()
    assert Checked(io.BytesIO(b'abc'), sha1, 'x').read() == b'abc'
    try:
        Checked(io.BytesIO(b'abd'), sha1, 'x').read()
        raise AssertionError('a wrong sha1 passed')
    except IOError as e:
        assert 'Wikimedia published' in str(e)
    print('ok')


if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if mode == 'filter':
        filter_(sys.stdout)
    elif mode == 'pivot':
        pivot(sys.stdin, sys.stdout)
    elif mode == 'demo':
        demo()
    else:
        sys.exit(__doc__)
