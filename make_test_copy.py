"""Turn a copy of the live Catholic Events Hub site into the test site.

Usage: python3 make_test_copy.py <folder with the built site> <output folder> <test address, e.g. host/name/>
Every page gets a noindex tag and a Test Site label. Visitor counting is removed and forms don't send.
Links, calendar feeds and saved choices are the test site's own. Stops if a page still has a live piece in it.
"""
import os, re, shutil, sys

SRC, OUT, HOST = sys.argv[1], sys.argv[2], sys.argv[3].strip('/') + '/'
LIVE = 'catholiceventshub.github.io/'
PATH = '/' + HOST.split('/', 1)[1]
NOINDEX = '<meta name="robots" content="noindex, nofollow">'
BAR = ('<div style="background:#F4B63F;color:#0F1A38;font:700 14px/1.4 system-ui,sans-serif;text-align:center;'
       'padding:6px 12px">Test Site: Not the Published One</div>')
FORM = re.compile(r'https://formsubmit\.co/[0-9a-zA-Z@._-]+')
COUNTER = re.compile(r'<script>window\.goatcounter=.*?</script>\s*<script data-goatcounter=[^>]*></script>', re.S)


def page(t):
    t = COUNTER.sub('', t)
    t = re.sub(r'<meta name="robots"[^>]*>\n?', '', t)
    t = re.sub(r'<link rel="canonical"[^>]*>\n?', '', t)
    t = t.replace('<head>', '<head>\n' + NOINDEX, 1).replace('<title>', '<title>Test: ', 1)
    t = re.sub(r'<body([^>]*)>', lambda m: m.group(0) + '\n' + BAR, t, count=1)
    t = re.sub(r'const PREVIEW = [^;]*;', 'const PREVIEW = true;', t)
    t = t.replace("location.host + '/'", "location.host + '%s'" % PATH)
    t = FORM.sub('about:blank', t)
    # site-root files (fonts, the map library) come from this copy, not the live site's root
    for q in ('"', "'", '('):
        t = t.replace(q + '/vendor/', q + PATH + 'vendor/')
    for key in ('ceh1', 'b2c3', 'ceh-theme'):   # same host as the live site, so keep saved choices apart
        t = t.replace("'%s'" % key, "'test-%s'" % key)
    return t


def problems(t):
    bad = [w for w in ('goatcounter', 'gc.zgo.at', 'https://formsubmit.co/') if w in t]
    if re.search(re.escape(LIVE) + '(?!' + re.escape(PATH[1:]) + ')', t):
        bad.append('a live address')
    if NOINDEX not in t or BAR not in t:
        bad.append('no noindex tag or label')
    if 'const FORMS' in t and 'const PREVIEW = true;' not in t:
        bad.append('forms can send')
    return bad


shutil.copytree(SRC, OUT, ignore=shutil.ignore_patterns('.git', '_headers', 'sitemap.xml', 'robots.txt', 'preview', 'README.md', 'sw.js'))
pages, bad = 0, []
for folder, _, names in os.walk(OUT):
    for name in names:
        if not name.endswith(('.html', '.js', '.ics', '.txt', '.webmanifest', '.css')):
            continue
        path = os.path.join(folder, name)
        with open(path, encoding='utf-8', newline='') as f:
            old = f.read()
        new = old
        if name.endswith('.html'):
            new, pages = page(old), pages + 1
        new = new.replace(LIVE, HOST)
        if name.endswith('.html') and problems(new):
            bad.append('%s: %s' % (os.path.relpath(path, OUT), ', '.join(problems(new))))
        if new != old:
            with open(path, 'w', encoding='utf-8', newline='') as f:
                f.write(new)
if bad or pages < 500:
    sys.exit('Not published. %d pages.\n' % pages + '\n'.join(bad[:20]))
print('%d pages ready for https://%s' % (pages, HOST))
