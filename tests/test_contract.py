import copy
import importlib.util
import json
from pathlib import Path

import pytest
from gltest.direct import VMContext, deploy_contract, create_address

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('prepare', ROOT / 'scripts/prepare.py')
prepare = importlib.util.module_from_spec(spec)
spec.loader.exec_module(prepare)
h = prepare.helpers()
j = h['canonical']


def sample():
    p = {'repository': 'example/product', 'base': 'a' * 40, 'head': 'b' * 40,
         'notes': 'Adds subtraction.', 'claims': ['Adds subtraction.'],
         'requirements': ['Document API changes.'], 'comparison_hash': '0' * 64}
    api = {'status': 'ahead', 'base_commit': {'sha': p['base']},
           'merge_base_commit': {'sha': p['base']}, 'total_commits': 1,
           'commits': [{'sha': p['head']}], 'files': [
               {'filename': 'math.py', 'status': 'modified', 'sha': 'c' * 40,
                'additions': 2, 'deletions': 0, 'patch': '@@ -1 +1,3 @@\n def add(a,b): return a+b\n+def sub(a,b):\n+    return a-b'}]}
    c = h['comparison'](api, p)
    p['comparison_hash'] = h['digest'](c)
    b = {'comparison': c, 'artifacts': []}
    row = {'index': 0, 'status': 'SUPPORTED', 'path': 'math.py', 'quote': '+def sub(a,b):', 'reason': 'Subtraction added.'}
    result = {'claims': [row], 'requirements': [{**row, 'status': 'MET'}],
              'breaking': [], 'omissions': [], 'summary': 'The claim is supported within the diff.'}
    return p, b, api, result


@pytest.fixture
def contract(monkeypatch):
    vm = VMContext()
    with vm.activate():
        c = deploy_contract(ROOT / 'contracts/changelog_truth.py', vm, sdk_version='v0.2.16')
        # The pinned Studio SDK exposes unsafe separately; direct mode patches
        # only run_nondet. Both use the same captured leader/validator harness.
        from genlayer import gl
        monkeypatch.setattr(gl.vm, 'run_nondet_unsafe', gl.vm.run_nondet)
        vm.sender = create_address('owner')
        yield vm, c


def submit(c):
    p, b, api, result = sample()
    rid = c.lock_release(j(p))
    c.submit_evidence(rid, j(b))
    return rid, p, b, api, result


def mocks(vm, api, result):
    vm.clear_mocks()
    vm.mock_web('api.github.com', {'status': 200, 'body': j(api)})
    vm.mock_llm('independent software release auditor', j(result))


def test_full_lifecycle_and_receipt_integrity(contract):
    vm, c = contract
    rid, p, b, api, result = submit(c)
    mocks(vm, api, result)
    c.assess(rid)
    assert json.loads(c.get_release(rid))['outcome'] == 'ACCURATE', c.get_receipt(2)
    assert vm.run_validator()
    previous = '0' * 64
    for index in range(c.receipt_count()):
        receipt = json.loads(c.get_receipt(index))
        current = receipt.pop('hash')
        assert h['digest'](receipt) == current
        assert receipt['previous'] == previous
        previous = current
    c.challenge(rid, 'Check whether the change removes compatibility.')
    c.assess(rid)
    assert c.receipt_count() == 5


def test_unauthorized_submission(contract):
    vm, c = contract
    p, b, _, _ = sample()
    rid = c.lock_release(j(p))
    vm.sender = create_address('attacker')
    with pytest.raises(Exception, match='owner only'):
        c.submit_evidence(rid, j(b))


def test_no_overwrite_or_replay(contract):
    _, c = contract
    rid, p, b, _, _ = submit(c)
    with pytest.raises(Exception, match='already locked'):
        c.lock_release(j(p))
    with pytest.raises(Exception, match='already locked'):
        c.submit_evidence(rid, j(b))


def test_round_bound(contract):
    vm, c = contract
    rid, _, _, api, result = submit(c)
    mocks(vm, api, result)
    for i in range(3):
        if i:
            c.challenge(rid, 'Recheck omitted changes.')
        c.assess(rid)
    with pytest.raises(Exception, match='challenge unavailable'):
        c.challenge(rid, 'Fourth review')


def test_validator_rejects_forged_decision(contract):
    vm, c = contract
    rid, p, b, api, result = submit(c)
    mocks(vm, api, result)
    c.assess(rid)
    forged = copy.deepcopy(result)
    forged['claims'][0]['status'] = 'CONTRADICTED'
    value = {'outcome': 'MISLEADING', 'reason': 'ASSESSED', 'assessment': forged}
    assert not vm.run_validator(leader_result=j(value))
    forged['claims'][0]['quote'] = 'does not exist'
    with pytest.raises(Exception, match='ungrounded'):
        vm.run_validator(leader_result=j(value))


def test_validator_rejects_source_disagreement(contract):
    vm, c = contract
    rid, _, _, api, result = submit(c)
    mocks(vm, api, result)
    c.assess(rid)
    api['commits'][0]['sha'] = 'd' * 40
    mocks(vm, api, result)
    assert not vm.run_validator()


@pytest.mark.parametrize('fault', ['source', 'json', 'quote', 'missing'])
def test_fail_closed(contract, fault):
    vm, c = contract
    rid, _, _, api, result = submit(c)
    if fault == 'source':
        api['base_commit']['sha'] = 'f' * 40
    if fault == 'quote':
        result['claims'][0]['quote'] = 'fabricated evidence'
    if fault == 'missing':
        result['claims'] = []
    mocks(vm, api, result)
    if fault == 'json':
        vm.clear_mocks()
        vm.mock_web('api.github.com', {'status': 200, 'body': j(api)})
        vm.mock_llm('independent software release auditor', 'not json')
    c.assess(rid)
    assert json.loads(c.get_release(rid))['outcome'] == 'INCONCLUSIVE'
    assert vm.run_validator()


@pytest.mark.parametrize('status,expected', [('SUPPORTED', 'ACCURATE'), ('CONTRADICTED', 'MISLEADING'), ('UNKNOWN', 'INCONCLUSIVE')])
def test_claim_outcomes(status, expected):
    p, b, _, r = sample()
    r['claims'][0]['status'] = status
    if status == 'UNKNOWN':
        r['claims'][0].update(path='', quote='')
    assert h['verdict'](r, p, b) == expected


def test_partial_and_omitted_breaking():
    p, b, _, r = sample()
    r['requirements'][0]['status'] = 'UNMET'
    assert h['verdict'](r, p, b) == 'PARTIAL'
    finding = {k: r['claims'][0][k] for k in ['path', 'quote', 'reason']}
    r['breaking'] = [finding]
    assert h['verdict'](r, p, b) == 'MISLEADING'


@pytest.mark.parametrize('mutation', ['base', 'head', 'diverge', 'truncate', 'binary', 'commits', 'too_many'])
def test_bad_remote_comparison(mutation):
    p, _, api, _ = sample()
    if mutation == 'base': api['base_commit']['sha'] = 'f' * 40
    if mutation == 'head': api['commits'][0]['sha'] = 'f' * 40
    if mutation == 'diverge': api['merge_base_commit']['sha'] = 'f' * 40
    if mutation == 'truncate': api['files'][0]['additions'] = 3
    if mutation == 'binary': del api['files'][0]['patch']
    if mutation == 'commits': api['total_commits'] = 2
    if mutation == 'too_many': api['files'] *= 100
    with pytest.raises(ValueError): h['comparison'](api, p)


@pytest.mark.parametrize('raw', ['{"a":1,"a":2}', '{"a":NaN}', 'x' * 48001])
def test_json_bounds(raw):
    with pytest.raises(ValueError): h['parse'](raw)


def test_artifact_hash_and_path():
    p, b, _, _ = sample()
    body = 'Test report for the pinned head'
    a = {'kind': 'test', 'path': 'reports/test.txt', 'commit': p['head'], 'body': body,
         'sha256': h['hashlib'].sha256(body.encode()).hexdigest()}
    b['artifacts'] = [a]
    assert h['evidence'](j(b), p) == b
    a['body'] += 'tampered'
    with pytest.raises(ValueError, match='hash mismatch'): h['evidence'](j(b), p)
    a['path'] = '../secret'
    with pytest.raises(ValueError, match='unsafe path'): h['evidence'](j(b), p)


def test_commitment_tamper():
    p, b, _, _ = sample()
    b['comparison']['files'][0]['patch'] += '\n+fake'
    with pytest.raises(ValueError, match='commitment mismatch'): h['evidence'](j(b), p)


def test_claim_must_be_in_notes():
    p, _, _, _ = sample()
    p['claims'] = ['invented claim']
    with pytest.raises(ValueError, match='absent'): h['policy'](j(p))


@pytest.mark.parametrize('mode', ['dict', 'json', 'fenced'])
def test_provider_json_formats(mode):
    p, b, _, result = sample()
    value = result if mode == 'dict' else j(result)
    if mode == 'fenced': value = '```json\n' + value + '\n```'
    parsed = h['model_result'](value)
    assert h['verdict'](parsed, p, b) == 'ACCURATE'


def test_model_duplicate_keys_rejected():
    with pytest.raises(ValueError, match='duplicate'):
        h['model_result']('{"claims":[],"claims":[]}')
