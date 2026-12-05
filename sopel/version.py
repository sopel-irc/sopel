"""Version information for Sopel

.. versionadded:: 8.1
"""
from __future__ import annotations

from collections import namedtuple
import importlib.metadata
import os
import re


SOPEL_VERSION = importlib.metadata.version('sopel')
PROJECT_DIR = os.path.dirname(os.path.dirname(__file__))
GIT_DIR = os.path.join(PROJECT_DIR, '.git')


VersionInfo = namedtuple(
    'VersionInfo',
    'major, minor, micro, releaselevel, serial',
)


def parse_version(version: str) -> VersionInfo:
    regex = re.compile(r'(\d+)\.(\d+)\.(\d+)(?:[\-\.]?(a|b|dev|rc)(\d+))?.*')
    version_match = regex.match(version)

    if version_match is None:
        raise RuntimeError("Can't parse version number!")

    version_groups = version_match.groups()
    major, minor, micro = (int(piece) for piece in version_groups[0:3])
    level = version_groups[3]
    serial = int(version_groups[4] or 0)

    if level == 'dev':
        level = 'dev'
    elif level == 'a':
        level = 'alpha'
    elif level == 'b':
        level = 'beta'
    elif level == 'rc':
        level = 'candidate'
    elif not level and version_groups[4] is None:
        level = 'final'
    else:
        level = 'alpha'

    return VersionInfo(major, minor, micro, level, serial)


VERSION_INFO = parse_version(SOPEL_VERSION)


def _read_commit(gitdir: str, head: str) -> str | None:
    """Given paths to ``.git/`` and ``HEAD``, determine the associated commit hash

    :param gitdir: path to a ``.git/`` directory
    :param head: path to ``HEAD`` file
    """
    result = None

    if os.path.isfile(head):
        with open(head) as h:
            head_loc = h.readline()[5:-1]  # strip ref: and \n
        head_file = os.path.join(gitdir, head_loc)
        if os.path.isfile(head_file):
            with open(head_file) as h:
                sha = h.readline().strip()
                if sha:
                    result = sha

    return result


def _resolve_git_dirs(path: str) -> tuple[str, str]:
    """Resolve a ``.git`` path to its 'true' ``.git/`` and `HEAD`

    This helper is useful for dealing with the ``.git`` file stored in a
    git worktree.

    :param path: path to a .git directory or worktree reference file
    """
    # default to the old behavior: assume `path` is a valid .git/ to begin with
    gitdir = path
    head = os.path.join(path, "HEAD")

    if os.path.isfile(path):
        # this may be a worktree, let's override the result properly if so
        with open(path, 'r') as f:
            first, rest = next(f).strip().split(maxsplit=1)
            if first == "gitdir:":
                # line is "gitdir: /path/to/parentrepo/.git/worktrees/thispath"
                gitdir = os.path.dirname(os.path.dirname(rest))
                head = os.path.join(rest, "HEAD")
            # else: we can't make sense of this file, stick to the default

    return gitdir, head


def sopel_git_commit() -> str | None:
    """Determine the git commit hash of this Sopel, if applicable
    """
    gitdir, head = _resolve_git_dirs(GIT_DIR)
    return _read_commit(gitdir, head)
