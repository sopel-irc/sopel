"""
version.py - Sopel Version Plugin
Copyright 2009, Silas Baronda
Copyright 2014, Dimitri Molenaars <tyrope@tyrope.nl>
Licensed under the Eiffel Forum License 2.

https://sopel.chat
"""
from __future__ import annotations

import datetime
import logging
import platform

from sopel import plugin
from sopel.versioning import sopel_git_commit, SOPEL_VERSION


logger = logging.getLogger(__name__)


@plugin.command('version')
@plugin.example('.version [plugin_name]')
@plugin.output_prefix('[version] ')
def version(bot, trigger):
    """Display the installed version of Sopel or a plugin.

    Includes the version of Python Sopel is installed on.
    Includes the commit hash if Sopel is installed from source.
    """
    plugin = trigger.group(3)
    if plugin and plugin.lower() != "sopel":
        # Plugin version
        if not bot.has_plugin(plugin):
            bot.say("I don't have a plugin named %r loaded." % plugin)
            return

        meta = bot.get_plugin_meta(plugin)
        if meta["version"] is None:
            version = "(unknown)"
        else:
            version = "v" + str(meta["version"])

        if meta["source"].startswith("sopel."):
            version += " (built in)"

        bot.say(plugin + " " + version)
        return

    # Sopel version
    parts = [
        'Sopel v%s' % SOPEL_VERSION,
        'Python: %s' % platform.python_version()
    ]
    try:
        sha = sopel_git_commit()
    except OSError:
        logger.warning("Failed to retrieve git commit hash", exc_info=True)
        sha = None

    if sha:
        parts.append('Commit: %s' % sha)

    bot.say(' | '.join(parts))


@plugin.ctcp('VERSION')
@plugin.rate(20)
def ctcp_version(bot, trigger):
    bot.write(('NOTICE', trigger.nick),
              '\x01VERSION Sopel IRC Bot version %s\x01' % SOPEL_VERSION)


@plugin.ctcp('SOURCE')
@plugin.rate(20)
def ctcp_source(bot, trigger):
    bot.write(('NOTICE', trigger.nick),
              '\x01SOURCE https://github.com/sopel-irc/sopel\x01')


@plugin.ctcp('PING')
@plugin.rate(10)
def ctcp_ping(bot, trigger):
    text = trigger.group()
    text = text.replace("PING ", "")
    text = text.replace("\x01", "")
    bot.write(('NOTICE', trigger.nick),
              '\x01PING {0}\x01'.format(text))


@plugin.ctcp('TIME')
@plugin.rate(20)
def ctcp_time(bot, trigger):
    dt = datetime.datetime.now()
    current_time = dt.strftime("%A, %d. %B %Y %I:%M%p")
    bot.write(('NOTICE', trigger.nick),
              '\x01TIME {0}\x01'.format(current_time))
