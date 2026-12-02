#!/usr/bin/env python3
"""Keep the review queue (pending[]) out of the public GitHub repo.

The repo's data/atlas.json always has "pending": [] because the repo is public.
The held items (possible investigations, disappearances, removals) live only in
the private Claude page's copy of data/atlas.json.

  merge <claude_page_atlas.json>
      Copies the repo's data/atlas.json, puts the Claude page's pending[] into it,
      and writes work/atlas.full.json. Edit that file during an update.

  split
      Reads work/atlas.full.json, checks it, recomputes meta.counts, and writes:
        data/atlas.json        repo copy, pending emptied, one-record-per-line JSON
        work/atlas.claude.json Claude page copy, pending kept, compact JSON
      Commit data/atlas.json; publish work/atlas.claude.json to the Claude page
      as data/atlas.json.
"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.join(ROOT, 'data', 'atlas.json')
WORK = os.path.join(ROOT, 'work')
FULL = os.path.join(WORK, 'atlas.full.json')
CLAUDE = os.path.join(WORK, 'atlas.claude.json')


def load(p):
    with open(p, encoding='utf-8') as f:
        return json.load(f)


def counts(d):
    ppl = d.get('people', [])
    return {
        'current': sum(1 for p in ppl if p.get('status') in ('active', 'designate')),
        'total': len(ppl),
        'full': sum(1 for p in ppl if p.get('profile') == 'full'),
        'pendingReview': len(d.get('pending', [])),
        'withRep': sum(1 for p in ppl if p.get('rep')),
        'withUS': sum(1 for p in ppl if p.get('us')),
        'unverified': sum(1 for p in ppl if p.get('unverified')),
    }


def check_sources(d):
    known = set(d.get('sources', {}))
    used = set()
    def walk(x):
        if isinstance(x, dict):
            for k, v in x.items():
                if k in ('src', 'noPostSrc'):
                    for s in (v if isinstance(v, list) else [v]):
                        if isinstance(s, str) and s:
                            used.add(s)
                else:
                    walk(v)
        elif isinstance(x, list):
            for v in x:
                walk(v)
    walk({k: v for k, v in d.items() if k not in ('sources', 'pending')})
    return sorted(used - known)


def pretty(d):
    """One top-level key per block and one record per line: small git diffs."""
    out = ['{']
    keys = list(d)
    for i, k in enumerate(keys):
        v = d[k]
        comma = ',' if i < len(keys) - 1 else ''
        dump = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':'))
        if isinstance(v, list) and v:
            out.append(f'{json.dumps(k)}:[')
            out += [dump(x) + (',' if j < len(v) - 1 else '') for j, x in enumerate(v)]
            out.append(']' + comma)
        elif isinstance(v, dict) and v and k == 'sources':
            out.append(f'{json.dumps(k)}:{{')
            items = list(v.items())
            out += [f'{json.dumps(a, ensure_ascii=False)}:{dump(b)}' + (',' if j < len(items) - 1 else '')
                    for j, (a, b) in enumerate(items)]
            out.append('}' + comma)
        else:
            out.append(f'{json.dumps(k)}:{dump(v)}{comma}')
    out.append('}')
    return '\n'.join(out) + '\n'


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ('merge', 'split'):
        sys.exit(__doc__)
    os.makedirs(WORK, exist_ok=True)
    if sys.argv[1] == 'merge':
        if len(sys.argv) != 3:
            sys.exit('usage: queue.py merge <claude_page_atlas.json>')
        d = load(REPO)
        d['pending'] = load(sys.argv[2]).get('pending', [])
        with open(FULL, 'w', encoding='utf-8') as f:
            json.dump(d, f, ensure_ascii=False, separators=(',', ':'))
        print(f'work/atlas.full.json written; {len(d["pending"])} items in the review queue')
        return
    d = load(FULL)
    missing = check_sources(d)
    if missing:
        sys.exit('Source ids used but missing from sources{}: ' + ', '.join(missing))
    d['meta']['counts'] = counts(d)
    with open(CLAUDE, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, separators=(',', ':'))
    pub = dict(d)
    pub['pending'] = []
    pub['meta'] = dict(d['meta'], counts=dict(d['meta']['counts'], pendingReview=0))
    text = pretty(pub)
    assert json.loads(text) == pub
    with open(REPO, 'w', encoding='utf-8') as f:
        f.write(text)
    print('data/atlas.json (public, queue emptied) and work/atlas.claude.json (with queue) written;',
          d['meta']['counts'])


if __name__ == '__main__':
    main()
