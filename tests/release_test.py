"""Tests for the release rules in cliff.toml."""

import os
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).parent.parent


@pytest.mark.parametrize(
    ('message', 'expected'),
    [
        ('fix: a', 'v1.0.1'),
        ('perf: a', 'v1.0.1'),
        ('feat: a', 'v1.1.0'),
        ('chore: a', 'v1.0.0'),
        ('docs(api): a', 'v1.0.0'),
        # A type without a release of its own, but breaking.
        ('refactor!: a', 'v2.0.0'),
        ('chore: a\n\nBody.\n\nBREAKING CHANGE: b', 'v2.0.0'),
        ('Not a conventional commit', 'v1.0.0'),
    ],
)
def test_commit_type_decides_version(tmp_path, message, expected):
    env = os.environ | {
        'GIT_CONFIG_GLOBAL': os.devnull,
        'GIT_CONFIG_SYSTEM': os.devnull,
        'GIT_AUTHOR_NAME': 'test',
        'GIT_AUTHOR_EMAIL': 'test@example.invalid',
        'GIT_COMMITTER_NAME': 'test',
        'GIT_COMMITTER_EMAIL': 'test@example.invalid',
    }

    def run(*command):
        return subprocess.run(
            command,
            cwd=tmp_path,
            env=env,
            check=True,
            stdout=subprocess.PIPE,
            encoding='utf-8',
            timeout=30,
        ).stdout.strip()

    run('git', 'init', '--quiet')
    run('git', 'commit', '--quiet', '--allow-empty', '-m', 'feat: start')
    run('git', 'tag', 'v1.0.0')
    run('git', 'commit', '--quiet', '--allow-empty', '-m', message)
    # From mise, because an editor runs the tests without it on PATH.
    git_cliff = run('mise', '-C', str(ROOT), 'which', 'git-cliff')
    config = str(ROOT / 'cliff.toml')
    assert run(git_cliff, '--config', config, '--bumped-version') == expected
