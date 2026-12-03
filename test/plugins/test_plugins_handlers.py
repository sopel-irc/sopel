"""Tests for the ``sopel.plugins.handlers`` module."""
from __future__ import annotations

import importlib.machinery
import importlib.metadata
import os
import pathlib
import sys

import pytest

from sopel.plugins import exceptions, handlers


MOCK_MODULE_CONTENT = """
\"\"\"plugin label
\"\"\"
"""


@pytest.fixture
def plugin_tmpfile(tmp_path: pathlib.Path) -> pathlib.Path:
    root = tmp_path / 'loader_mods'
    root.mkdir()
    mod_file = root / 'file_mod.py'
    mod_file.write_text(MOCK_MODULE_CONTENT)

    return mod_file


@pytest.fixture
def plugin_tmpfile_nodoc(tmp_path: pathlib.Path) -> pathlib.Path:
    root = tmp_path / 'loader_mods'
    root.mkdir()
    mod_file = root / 'file_mod_nodoc.py'
    mod_file.write_text("")

    return mod_file


def test_pyfile_file_not_found(tmp_path: pathlib.Path) -> None:
    not_a_file = tmp_path / 'not_a_mod_file.py'
    assert not_a_file.exists() is False

    with pytest.raises(exceptions.PluginError):
        handlers.PyFilePlugin(str(not_a_file))


def test_pyfile_init_file(tmp_path: pathlib.Path) -> None:
    init_file = tmp_path / '__init__.py'
    init_file.write_text(MOCK_MODULE_CONTENT)

    with pytest.raises(exceptions.PluginError):
        handlers.PyFilePlugin(str(init_file))


def test_pyfile_load(plugin_tmpfile: pathlib.Path) -> None:
    plugin = handlers.PyFilePlugin(str(plugin_tmpfile))
    assert plugin.is_loaded() is False

    print(sys.modules.get(plugin.name))

    assert plugin.name not in sys.modules

    try:
        plugin.load()

        assert plugin.is_loaded()
        assert plugin.name == 'file_mod'
        assert plugin.module_name == plugin.name
        assert plugin.module_name in sys.modules
        assert plugin.package is None
        assert plugin.filename == str(plugin_tmpfile)
        assert isinstance(plugin.module_spec, importlib.machinery.ModuleSpec)
        assert plugin.module_spec.name == 'file_mod'
        assert plugin.file_mtime == os.path.getmtime(plugin_tmpfile)
    finally:
        if plugin.name in sys.modules:
            del sys.modules[plugin.name]


def test_pyfile_load_removed_file(plugin_tmpfile: pathlib.Path) -> None:
    plugin = handlers.PyFilePlugin(str(plugin_tmpfile))
    assert plugin.is_loaded() is False

    plugin_tmpfile.unlink()  # remove file

    with pytest.raises(exceptions.PluginLoadingError):
        plugin.load()

    assert plugin.module_name not in sys.modules


def test_pyfile_reload(plugin_tmpfile: pathlib.Path) -> None:
    plugin = handlers.PyFilePlugin(str(plugin_tmpfile))

    try:
        plugin.load()

        assert plugin.is_loaded(), 'Sanity check: plugin should be loaded'
        assert plugin.get_label() == 'plugin label'

        plugin_tmpfile.write_text('')  # remove all content

        plugin.reload()
        assert plugin.is_loaded()
        assert plugin.get_label() == 'file_mod plugin'
    finally:
        if plugin.name in sys.modules:
            del sys.modules[plugin.name]


def test_pyfile_reload_removed_file(plugin_tmpfile: pathlib.Path) -> None:
    plugin = handlers.PyFilePlugin(str(plugin_tmpfile))

    try:
        plugin.load()

        assert plugin.is_loaded(), 'Sanity check: plugin should be loaded'

        plugin_tmpfile.unlink()  # remove file

        with pytest.raises(exceptions.PluginLoadingError):
            plugin.reload()

    finally:
        if plugin.name in sys.modules:
            del sys.modules[plugin.name]


def test_get_label_pymodule() -> None:
    plugin = handlers.PyModulePlugin('coretasks', 'sopel')
    meta = plugin.get_meta_description()

    assert 'name' in meta
    assert 'label' in meta
    assert 'type' in meta
    assert 'source' in meta

    assert meta['name'] == 'coretasks'
    assert meta['label'] == 'coretasks plugin', 'Expecting default label'
    assert meta['type'] == handlers.PyModulePlugin.PLUGIN_TYPE
    assert meta['source'] == 'sopel.coretasks'


def test_get_label_pyfile(plugin_tmpfile: pathlib.Path) -> None:
    plugin = handlers.PyFilePlugin(str(plugin_tmpfile))
    meta = plugin.get_meta_description()

    assert meta['name'] == 'file_mod'
    assert meta['label'] == 'file_mod plugin', 'Expecting default label'
    assert meta['type'] == handlers.PyFilePlugin.PLUGIN_TYPE
    assert meta['source'] == str(plugin_tmpfile)


def test_get_label_pyfile_loaded(plugin_tmpfile: pathlib.Path) -> None:
    plugin = handlers.PyFilePlugin(str(plugin_tmpfile))

    try:
        plugin.load()
        meta = plugin.get_meta_description()

        assert meta['name'] == 'file_mod'
        assert meta['label'] == 'plugin label'
        assert meta['type'] == handlers.PyFilePlugin.PLUGIN_TYPE
        assert meta['source'] == str(plugin_tmpfile)
    finally:
        if plugin.name in sys.modules:
            del sys.modules[plugin.name]


def test_get_label_pyfile_loaded_nodoc(
    plugin_tmpfile_nodoc: pathlib.Path,
) -> None:
    plugin = handlers.PyFilePlugin(str(plugin_tmpfile_nodoc))
    plugin.load()
    meta = plugin.get_meta_description()

    assert meta['name'] == 'file_mod_nodoc'
    assert meta['label'] == 'file_mod_nodoc plugin', 'Expecting default label'
    assert meta['type'] == handlers.PyFilePlugin.PLUGIN_TYPE
    assert meta['source'] == str(plugin_tmpfile_nodoc)


def test_get_label_entrypoint(plugin_tmpfile: pathlib.Path) -> None:
    # set up for manual load/import
    distrib_dir = os.path.dirname(str(plugin_tmpfile))
    sys.path.append(distrib_dir)

    # load the entry point
    try:
        entry_point = importlib.metadata.EntryPoint(
            'test_plugin', 'file_mod', 'sopel.plugins')
        plugin = handlers.EntryPointPlugin(entry_point)
        plugin.load()
    finally:
        sys.path.remove(distrib_dir)

    meta = plugin.get_meta_description()
    assert meta['name'] == 'test_plugin'
    assert meta['label'] == 'plugin label'
    assert meta['type'] == handlers.EntryPointPlugin.PLUGIN_TYPE
    assert meta['source'] == 'test_plugin = file_mod'


MOCK_PARENT_MODULE = """
from sopel import plugin

from .sub import foo


@plugin.command('mock')
def mock(bot, trigger):
    bot.say(foo)
"""

MOCK_SUB_MODULE = """
foo = 'bar baz'
"""


@pytest.fixture
def plugin_folder(tmp_path: pathlib.Path) -> str:
    root = tmp_path / 'test_folder_plugin'
    root.mkdir()

    parent = root / '__init__.py'
    with open(parent, 'w') as f:
        f.write(MOCK_PARENT_MODULE)

    submodule = root / 'sub.py'
    with open(submodule, 'w') as f:
        f.write(MOCK_SUB_MODULE)

    return str(root)


def test_folder_plugin_imports(plugin_folder: str) -> None:
    """Ensure submodule imports work as expected in folder plugins.

    Regression test for https://github.com/sopel-irc/sopel/issues/2619
    """
    handler = handlers.PyFilePlugin(plugin_folder)

    try:
        handler.load()
        assert handler.module.foo == 'bar baz'
    finally:
        if handler.name in sys.modules:
            del sys.modules[handler.name]


def test_get_version_entrypoint_package_does_not_match(
    plugin_tmpfile: pathlib.Path,
) -> None:
    # See gh-2593, wherein an entrypoint plugin whose project/package names
    # are not equal raised an exception that propagated too far
    distrib_dir = os.path.dirname(str(plugin_tmpfile))
    sys.path.append(distrib_dir)

    try:
        entry_point = importlib.metadata.EntryPoint(
            'test_plugin', 'file_mod', 'sopel.plugins')
        plugin = handlers.EntryPointPlugin(entry_point)
        plugin.load()
        plugin.module.__package__ = "FAKEFAKEFAKE"
        # Under gh-2593, this call raises a PackageNotFound error
        assert plugin.get_version() is None
    finally:
        sys.path.remove(distrib_dir)
