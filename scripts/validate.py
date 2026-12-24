#!/usr/bin/env python3
"""Static parser/contract checks; not an integration test or a successful image build."""
import json
from pathlib import Path
import sys
import yaml

root = Path(__file__).resolve().parents[1]
issues = []
for flavor, expected in {
    'suite': {'erpnext', 'hrms', 'crm', 'telephony', 'helpdesk', 'payments', 'lms', 'raven'},
    'insights': {'insights'},
}.items():
    try:
        manifest = json.loads((root / 'apps' / f'{flavor}.json').read_text())
        names = {entry['url'].rstrip('/').rsplit('/', 1)[-1] for entry in manifest}
        assert names == expected, f'{flavor}: {names} != {expected}'
        for entry in manifest:
            assert entry['url'].startswith('https://github.com/frappe/')
            assert entry['branch'] and isinstance(entry['branch'], str)
    except Exception as exc:
        issues.append(f'apps/{flavor}.json: {exc}')
for path in sorted((root / 'compose').glob('*/compose.yml')):
    try:
        data = yaml.safe_load(path.read_text())
        assert isinstance(data.get('services'), dict) and data['services']
        for name, svc in data['services'].items():
            assert 'image' in svc, f'{name}: no image'
        if path.parent.name in ('application', 'workers'):
            assert '/mnt/frappe-sites' in path.read_text()
    except Exception as exc:
        issues.append(f'{path.relative_to(root)}: {exc}')
for path in (root / '.github/workflows').glob('*.yml'):
    try:
        data = yaml.load(path.read_text(), Loader=yaml.BaseLoader)
        assert 'on' in data and 'jobs' in data
    except Exception as exc:
        issues.append(f'{path.relative_to(root)}: {exc}')
# Ensure staging Compose image references cannot silently drift apart.
import re
try:
    approved = json.loads((root / 'release/verified-staging.json').read_text())
    assert approved['classification'] == 'staging-candidate'
    expected_images = approved['images']
    for flavor in ('suite', 'insights'):
        uri = expected_images[flavor]
        assert re.fullmatch(r'ghcr\.io/(ben-001-sys|wb-devworld)/frappie-' + flavor + r'@sha256:[0-9a-f]{64}', uri), uri
    for path, flavor, name in [
        ('env/application.env.example', 'suite', 'FRAPPE_SUITE_IMAGE'),
        ('env/workers.env.example', 'suite', 'FRAPPE_SUITE_IMAGE'),
        ('env/insights.env.example', 'insights', 'FRAPPE_INSIGHTS_IMAGE')
    ]:
        line = name + '=' + expected_images[flavor]
        assert line in (root / path).read_text().splitlines(), f'{path}: expected pinned image {line}'
    assert approved['tests']['suite_site_create_install_migrate'] == 'passed'
    assert approved['tests']['insights_site_create_install_migrate'] == 'passed'
except Exception as exc:
    issues.append(f'release/verified-staging.json: {exc}')
# Release manifests for the Frappe 16 suite with the two CETECH apps.
for path in sorted((root / 'release' / 'manifests').glob('*.json')):
    try:
        m = json.loads(path.read_text())
        assert re.fullmatch(r'ghcr\.io/wb-devworld/cetech-frappe-suite-pim@sha256:[0-9a-f]{64}', m['base']), m['base']
        assert set(m['apps']) == {'cetech_pim', 'cetech_commerce_bridge'}, m['apps']
        for tag in m['apps'].values():
            assert re.fullmatch(r'v\d+\.\d+\.\d+', tag), tag
        for app, spec in m.get('frappe_apps', {}).items():
            assert re.fullmatch(r'[a-z_]+', app), app
            assert re.fullmatch(r'frappe/[a-z_]+', spec['repository']), spec
            assert re.fullmatch(r'[0-9a-f]{40}', spec['commit']), spec
        assert m['image'] is None or re.fullmatch(r'ghcr\.io/wb-devworld/cetech-frappe-suite-pim@sha256:[0-9a-f]{64}', m['image']), m['image']
    except Exception as exc:
        issues.append(f'{path.relative_to(root)}: {exc}')
# Site and ERPNext scripts: Python must parse; shell scripts must pass `bash -n`.
import subprocess
for folder in ('sites', 'erpnext'):
    for path in sorted((root / folder).rglob('*.py')):
        try:
            compile(path.read_text(), str(path), 'exec')
        except SyntaxError as exc:
            issues.append(f'{path.relative_to(root)}: {exc}')
    for path in sorted((root / folder).rglob('*.sh')):
        done = subprocess.run(['bash', '-n', str(path)], capture_output=True, text=True)
        if done.returncode:
            issues.append(f'{path.relative_to(root)}: {done.stderr.strip()}')
# Documents: links and numbers must lead somewhere, and PROJECT_KNOWLEDGE_INDEX.md names every page.
sys.path.insert(0, str(root / 'scripts'))
import check_knowledge_links
issues += check_knowledge_links.problems()
if issues:
    print('\n'.join('FAIL '+i for i in issues), file=sys.stderr)
    sys.exit(1)

print('Static validation passed: app manifests, release images, Compose syntax, workflow YAML, site and ERPNext scripts, and the documents.')
