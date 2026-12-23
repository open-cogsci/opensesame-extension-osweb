"""
This file is part of OpenSesame.

OpenSesame is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

OpenSesame is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with OpenSesame.  If not, see <http://www.gnu.org/licenses/>.
"""
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock

from libopensesame.exceptions import UserAborted

from opensesame_extensions.osweb.oswebext import oswebext
from opensesame_extensions.osweb.oswebext.oswebext import Oswebext
from osweb import convert
from osweb.oswebexceptions import (
    OSWebCompatibilityError,
    PythonToJavaScriptError,
)


def make_extension(canvas_backend='osweb'):
    """Creates an OSWeb extension without initializing its GUI actions."""
    ext = object.__new__(Oswebext)
    experiment = SimpleNamespace(
        var=SimpleNamespace(canvas_backend=canvas_backend)
    )
    ext.main_window = SimpleNamespace(
        experiment=experiment,
        get_ready=Mock(),
    )
    ext._external_js = Mock(return_value=['https://example.com/extension.js'])
    ext._refresh_control_panel = Mock()
    return ext


def patch_run_config(monkeypatch, bypass_linter=True):
    monkeypatch.setattr(oswebext, 'cfg', SimpleNamespace(
        oswebext_bypass_linter=bypass_linter,
        oswebext_fullscreen=False,
        oswebext_full_background_color=True,
        oswebext_welcome_text='Welcome',
        oswebext_intro_click=False,
    ))


def test_provider_only_overrides_osweb_experiments():
    ext = make_extension('osweb')
    handler = ext.provide_experiment_run_handler()
    assert handler == ext.event_osweb_run
    assert handler.__self__ is ext

    ext = make_extension('xpyriment')
    assert ext.provide_experiment_run_handler() is None


def test_handler_converts_launches_browser_and_returns_notification(
        monkeypatch):
    ext = make_extension()
    patch_run_config(monkeypatch)
    index_path = Path('/tmp/osweb-test/index.html')
    exp_to_html = Mock(return_value=index_path)
    browser_open = Mock(return_value=True)
    monkeypatch.setattr(convert, 'exp_to_html', exp_to_html)
    monkeypatch.setattr(oswebext.webbrowser, 'open', browser_open)

    handler = ext.provide_experiment_run_handler()
    ret_val = handler(
        fullscreen=True,
        subject_nr=7,
        logfile='/tmp/osweb-test/subject-7.csv',
    )

    assert isinstance(ret_val, UserAborted)
    assert str(ret_val) == 'Experiment started in external browser'
    exp_to_html.assert_called_once_with(
        ext.experiment,
        subject='7',
        logfile='/tmp/osweb-test/subject-7.json',
        fullscreen=True,
        full_background_color=True,
        welcome_text='Welcome',
        external_js=['https://example.com/extension.js'],
        intro_click=False,
    )
    browser_open.assert_called_once_with(f'file://{index_path}')
    ext.main_window.get_ready.assert_called_once_with()
    ext._refresh_control_panel.assert_called_once_with()


def test_linter_failure_does_not_convert_or_open_browser(monkeypatch):
    ext = make_extension()
    patch_run_config(monkeypatch, bypass_linter=False)
    check_compatibility = Mock(return_value=['Unsupported item'])
    exp_to_html = Mock()
    browser_open = Mock()
    monkeypatch.setattr(
        oswebext.linter, 'check_compatibility', check_compatibility)
    monkeypatch.setattr(convert, 'exp_to_html', exp_to_html)
    monkeypatch.setattr(oswebext.webbrowser, 'open', browser_open)

    ret_val = ext.event_osweb_run(subject_nr=7, logfile='subject-7.csv')

    assert isinstance(ret_val, OSWebCompatibilityError)
    exp_to_html.assert_not_called()
    browser_open.assert_not_called()


def test_conversion_failure_is_returned_without_opening_browser(monkeypatch):
    ext = make_extension()
    patch_run_config(monkeypatch)
    error = PythonToJavaScriptError('Invalid expression')
    exp_to_html = Mock(side_effect=error)
    browser_open = Mock()
    monkeypatch.setattr(convert, 'exp_to_html', exp_to_html)
    monkeypatch.setattr(oswebext.webbrowser, 'open', browser_open)

    ret_val = ext.event_osweb_run(subject_nr=7, logfile='subject-7.csv')

    assert ret_val is error
    browser_open.assert_not_called()
    ext._refresh_control_panel.assert_called_once_with()
