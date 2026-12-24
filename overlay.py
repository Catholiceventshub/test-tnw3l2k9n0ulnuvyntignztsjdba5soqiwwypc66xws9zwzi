"""Changes to try on the test site, kept apart from the weekly bulletin data.

  python3 overlay.py make <changed dist> <main dist> <out folder>
      Built twice from the same main commit (once with the changes, once without),
      keeps only the files the changes touch. Calendar files that differ only in
      their DTSTAMP lines are left out. Push the out folder as "overlay/" on the try branch.

  python3 overlay.py apply <live copy> <overlay folder>
      Copies the overlay over a fresh copy of the live site. The hub page's DIR line
      (bulletin file versions, families, towns) comes from the live copy, so new
      bulletins show up; keys only the changes add (like orgs) are kept.
"""
import filecmp, json, os, re, shutil, sys

DIR = 'const DIR='


def dir_line(text):
    for line in text.split('\n'):
        if line.startswith(DIR):
            return line
    return None


def parse(line):
    return json.loads(line[len(DIR):].rstrip().rstrip(';'))


def same_ics(a, b):
    strip = lambda p: re.sub(r'^DTSTAMP:.*$', '', open(p, encoding='utf-8').read(), flags=re.M)
    return strip(a) == strip(b)


def make(new, base, out):
    os.makedirs(out, exist_ok=True)
    n = 0
    for folder, _, names in os.walk(new):
        for name in names:
            src = os.path.join(folder, name)
            rel = os.path.relpath(src, new)
            old = os.path.join(base, rel)
            if os.path.exists(old) and (filecmp.cmp(src, old, shallow=False) or (name.endswith('.ics') and same_ics(src, old))):
                continue
            os.makedirs(os.path.dirname(os.path.join(out, rel)), exist_ok=True)
            shutil.copy2(src, os.path.join(out, rel))
            n += 1
            print('overlay:', rel)
    print(n, 'files')


def apply(live, overlay):
    for folder, _, names in os.walk(overlay):
        for name in names:
            src = os.path.join(folder, name)
            rel = os.path.relpath(src, overlay)
            dst = os.path.join(live, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if name == 'index.html' and os.path.exists(dst):
                mine, theirs = open(src, encoding='utf-8').read(), open(dst, encoding='utf-8').read()
                a, b = dir_line(mine), dir_line(theirs)
                if a and b:
                    data = parse(b)
                    for k, v in parse(a).items():
                        data.setdefault(k, v)
                    line = DIR + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';'
                    with open(dst, 'w', encoding='utf-8', newline='') as f:
                        f.write(mine.replace(a, line, 1))
                    print('overlay (live DIR kept):', rel)
                    continue
            shutil.copy2(src, dst)
            print('overlay:', rel)


if __name__ == '__main__':
    {'make': make, 'apply': apply}[sys.argv[1]](*sys.argv[2:])
