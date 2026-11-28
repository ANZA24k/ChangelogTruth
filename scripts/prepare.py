"""Prepare a hash-locked release from a small, linear public GitHub range."""
import argparse
import importlib.util
import json
from pathlib import Path
from urllib.request import Request, urlopen

# Load only deterministic helpers, so preparation needs no GenVM runtime.
def helpers():
    import ast
    source = Path(__file__).resolve().parents[1] / 'contracts/changelog_truth.py'
    tree = ast.parse(source.read_text())
    tree.body = [n for n in tree.body if not isinstance(n, ast.ClassDef)
                 and not (isinstance(n, ast.ImportFrom) and n.module == 'genlayer')]
    scope = {}
    exec(compile(tree, str(source), 'exec'), scope)
    return scope


def fetch(url):
    with urlopen(Request(url, headers={'User-Agent': 'ChangelogTruth', 'Accept': 'application/vnd.github+json'}), timeout=30) as response:
        raw = response.read(2000001)
    if len(raw) > 2000000:
        raise ValueError('response byte limit')
    return json.loads(raw)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repository', required=True)
    ap.add_argument('--base', required=True)
    ap.add_argument('--head', required=True)
    ap.add_argument('--notes', type=Path, required=True)
    ap.add_argument('--claims', type=Path, required=True, help='JSON array of exact notes excerpts')
    ap.add_argument('--requirements', type=Path, required=True, help='JSON array')
    ap.add_argument('--out', type=Path, required=True)
    args = ap.parse_args()
    h = helpers()
    p = {'repository': args.repository, 'base': args.base, 'head': args.head,
         'notes': args.notes.read_text(), 'claims': json.loads(args.claims.read_text()),
         'requirements': json.loads(args.requirements.read_text()), 'comparison_hash': '0' * 64}
    h['policy'](h['canonical'](p))
    url = f'https://api.github.com/repos/{args.repository}/compare/{args.base}...{args.head}'
    raw = fetch(url)
    comparison = h['comparison'](raw, p)
    p['comparison_hash'] = h['digest'](comparison)
    b = {'comparison': comparison, 'artifacts': []}
    h['evidence'](h['canonical'](b), p)
    args.out.mkdir(parents=True, exist_ok=True)
    for name, value in [('policy', p), ('evidence', b)]:
        (args.out / f'{name}.json').write_text(h['canonical'](value) + '\n')
    print(json.dumps({'policy_hash': h['digest'](p), 'comparison_hash': p['comparison_hash'], 'files': len(comparison['files'])}))


if __name__ == '__main__':
    main()
