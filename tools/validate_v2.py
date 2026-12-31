"""Validate a generated skill ZIP in an isolated extraction; no external writes."""
import argparse
import hashlib
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
parser = argparse.ArgumentParser(description=__doc__)
current_version = re.search(r'^  version: "([0-9]+\.[0-9]+\.[0-9]+)"$', (ROOT/'skills/omni-learning-anything/SKILL.md').read_text(), re.M).group(1)
parser.add_argument('--archive', type=Path, default=ROOT/f'dist/omni-learning-anything-skill-v{current_version}.zip')
args = parser.parse_args()
archive = args.archive.resolve()
with tempfile.TemporaryDirectory(prefix='omni-v2-install-') as temp:
    target = Path(temp).resolve()
    with ZipFile(archive) as z:
        for member in z.infolist():
            output = (target/member.filename).resolve()
            if not output.is_relative_to(target):
                raise ValueError('Unsafe ZIP path')
            if member.filename.startswith('.') or '/.' in member.filename or '.local.' in member.filename:
                raise ValueError('Unexpected private file in ZIP')
        z.extractall(target)
    skill = target/'omni-learning-anything'
    cli = skill/'scripts/omni_learning.py'
    p = subprocess.run([sys.executable,str(cli),'--version'],capture_output=True,text=True,check=True)
    version = re.search(r'^  version: "([0-9]+\.[0-9]+\.[0-9]+)"$', (skill/'SKILL.md').read_text(), re.M).group(1)
    assert p.stdout.strip() == 'omni-learning-anything '+version
    for file in (skill/'scripts').glob('*.py'):
        compile(file.read_text(), str(file), 'exec')
    for name in ('omni_notion.py','omni_feishu.py','omni_tencent.py','omni_dingtalk.py','omni_obsidian.py','omni_delivery.py','omni_connections.py','omni_official_cli.py','omni_html.py','omni_locale.py','omni_tencent_auth.py','omni_tencent_mcp.py'):
        assert (skill/'scripts'/name).is_file(), name
    for name in ('notion','feishu','tencent','dingtalk','obsidian','generic'):
        assert (skill/'references/providers'/f'{name}.md').is_file(), name
    assert (skill/'references/onboarding.md').is_file()
    result = subprocess.run([sys.executable,str(cli),'connect','--platform','notion'],check=True,capture_output=True,text=True)
    import json
    assert json.loads(result.stdout)['stage'] == 'location'
    subprocess.run([sys.executable,str(cli),'--project',str(target),'doctor'],check=True,capture_output=True)
    if int(version.split('.')[0]) >= 5:
        def invoke(*args):
            return json.loads(subprocess.run([sys.executable, str(cli), *args], check=True,
                                             capture_output=True, text=True).stdout)
        talks = invoke('courses', 'resources', '--kind', 'talk', '--query', 'TED')
        assert talks['total'] >= 10
        selected = talks['resources'][0]['id']
        bound = invoke('courses', 'bind', '--id', selected)
        assert bound['course']['id'] == selected
        for name in ('figures', 'languages', 'language-starters'):
            assert (skill / 'references' / (name + '.md')).is_file(), name
        for command in ('figure-build', 'language', 'language-audio'):
            subprocess.run([sys.executable, str(cli), command, '--help'], check=True, capture_output=True)
    if tuple(map(int, version.split('.'))) >= (5, 1, 0):
        for name in ('omni_position.py', 'omni_lesson_check.py'):
            assert (skill / 'scripts' / name).is_file(), name
        for command in (['lesson-check'], ['study', 'continue'], ['study', 'mark'],
                        ['study', 'resolve'], ['study', 'clear-position']):
            subprocess.run([sys.executable, str(cli), *command, '--help'], check=True, capture_output=True)
    if tuple(map(int, version.split('.'))) >= (5, 2, 0):
        for name in ('omni_concepts.py', 'omni_teaching.py', 'omni_variant.py'):
            assert (skill / 'scripts' / name).is_file(), name
        assert (skill / 'references' / 'adaptive.md').is_file()
        for command in ('concepts', 'variant', 'teaching', 'adapt', 'why'):
            subprocess.run([sys.executable, '-S', str(cli), 'study', command, '--help'],
                           check=True, capture_output=True)
    if tuple(map(int, version.split('.'))) >= (5, 3, 0):
        assert (skill / 'scripts' / 'omni_instant.py').is_file()
        assert (skill / 'references' / 'instant.md').is_file()
        for action in ('check', 'start', 'finish', 'context', 'extend'):
            subprocess.run([sys.executable, '-S', str(cli), 'instant', action, '--help'],
                           check=True, capture_output=True)
    checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
    assert checksum in (archive.parent/'SHA256SUMS').read_text()
    print(f'v{version} ZIP extraction, runtime checks, CLI and SHA256 verification passed')
