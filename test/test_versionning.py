"""Tests for Sopel version handling"""
from __future__ import annotations

import pytest

from sopel.versioning import parse_version, VersionInfo


@pytest.mark.parametrize("version,expected", (
    ('8.1.0', VersionInfo(8, 1, 0, 'final', 0)),
    # unknown suffix
    ('8.1.0.pre1', VersionInfo(8, 1, 0, 'final', 0)),
    ('8.1.0pre1', VersionInfo(8, 1, 0, 'final', 0)),
    ('8.1.0.post1', VersionInfo(8, 1, 0, 'final', 0)),
    ('8.1.0post1', VersionInfo(8, 1, 0, 'final', 0)),
    # suffix
    ('8.1.0dev1', VersionInfo(8, 1, 0, 'dev', 1)),
    ('8.1.0a2', VersionInfo(8, 1, 0, 'alpha', 2)),
    ('8.1.0b3', VersionInfo(8, 1, 0, 'beta', 3)),
    ('8.1.0rc4', VersionInfo(8, 1, 0, 'candidate', 4)),
    # dotted suffix
    ('8.1.0.dev1', VersionInfo(8, 1, 0, 'dev', 1)),
    ('8.1.0.a2', VersionInfo(8, 1, 0, 'alpha', 2)),
    ('8.1.0.b3', VersionInfo(8, 1, 0, 'beta', 3)),
    ('8.1.0.rc4', VersionInfo(8, 1, 0, 'candidate', 4)),
    # dash suffix
    ('8.1.0-dev1', VersionInfo(8, 1, 0, 'dev', 1)),
    ('8.1.0-a2', VersionInfo(8, 1, 0, 'alpha', 2)),
    ('8.1.0-b3', VersionInfo(8, 1, 0, 'beta', 3)),
    ('8.1.0-rc4', VersionInfo(8, 1, 0, 'candidate', 4)),
))
def test_parse_version(version: str, expected: VersionInfo):
    result = parse_version(version)
    assert expected == result


@pytest.mark.parametrize("failure", ('8', '8.1', 'a.b.c'))
def test_parse_version_fail(failure):
    with pytest.raises(RuntimeError):
        parse_version(failure)
