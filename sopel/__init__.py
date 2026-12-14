"""
Sopel is a simple, easy-to-use, open-source IRC utility bot, written in Python.

It’s designed to be easy to use, easy to run, and easy to extend.
"""
#
# Copyright 2008, Sean B. Palmer, inamidst.com
# Copyright 2012, Elsie Powell, http://embolalia.com
# Copyright 2012, Elad Alfassa <elad@fedoraproject.org>
#
# Licensed under the Eiffel Forum License 2.

from __future__ import annotations

import locale
import sys

from .versioning import SOPEL_VERSION, VERSION_INFO


__all__ = [
    'bot',
    'config',
    'db',
    'formatting',
    'irc',
    'loader',  # deprecated in 8.1, removed in 9.0
    'logger',
    'module',  # deprecated in 7.1, removed in 9.0
    'plugin',
    'tools',
    'trigger',
    'version_info',
]

loc = locale.getlocale()
if not loc[1] or ('UTF-8' not in loc[1] and 'utf8' not in loc[1]):
    print('Warning: Running with a non-UTF8 locale. If you see strange '
          'encoding errors, try setting the LC_ALL environment variable to '
          'something like "en_US.UTF-8".', file=sys.stderr)


__version__ = SOPEL_VERSION
version_info = VERSION_INFO
