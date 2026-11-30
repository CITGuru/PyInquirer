# -*- coding: utf-8 -*-
from __future__ import unicode_literals

import pytest

import PyInquirer
import PyInquirer.prompt  # noqa
from PyInquirer import Separator, prompt
from PyInquirer.prompts import checkbox, input, list, rawlist  # noqa
from .helpers import feed_app_with_input, keys


def run(type_, text, **kwargs):
    return feed_app_with_input(type_, 'm', text, **kwargs)[0]


@pytest.fixture
def asked(monkeypatch):
    """Messages of the questions prompt() asks."""
    import sys
    module = sys.modules['PyInquirer.prompt']
    messages = []

    def question(message, **kwargs):
        messages.append(message)

    monkeypatch.setattr(input, 'question', question)
    monkeypatch.setattr(module, 'run_application', lambda app, **kwargs: 'a')
    return messages


def test_message_function(asked):
    prompt({'type': 'input', 'name': 'x',
            'message': lambda answers: 'hi ' + answers['n']}, {'n': 'bob'})
    assert asked == ['hi bob']


@pytest.mark.parametrize('when, expected', [
    (None, {'x': 'a'}), (True, {'x': 'a'}), (False, {}),
    (lambda answers: True, {'x': 'a'}), (lambda answers: False, {})])
def test_when(asked, when, expected):
    question = {'type': 'input', 'name': 'x', 'message': 'm', 'when': when}
    assert prompt(question) == expected


def test_when_invalid(asked):
    with pytest.raises(ValueError):
        prompt({'type': 'input', 'name': 'x', 'message': 'm', 'when': 'yes'})


@pytest.mark.parametrize('default, expected', [
    (12, '12'), (0, '0'), (None, ''), ('a', 'a'), (1.5, '1.5')])
def test_input_default(default, expected):
    assert run('input', keys.ENTER, default=default).text == expected


def test_list_disabled_first():
    choices = [Separator(), {'name': 'a', 'disabled': 'no'}, 'b']
    assert run('list', keys.ENTER, choices=choices) == 'b'


def test_list_dicts_before_strings():
    assert run('list', keys.ENTER, choices=[{'name': 'a', 'value': 1}, 'b']) == 1


def test_checkbox_checked_with_value():
    choices = [{'name': 'a', 'value': 'va', 'checked': True}, {'name': 'b'},
               {'name': 'c', 'checked': True}]
    assert run('checkbox', keys.ENTER, choices=choices) == ['va', 'c']
    assert run('checkbox', ' ' + keys.ENTER, choices=choices) == ['c']


@pytest.mark.parametrize('default, expected', [
    (None, 1), (2, 2), ('b', 'b'), (3, 'b'), (0, 1), (99, 1), ('zz', 1)])
def test_rawlist_default(default, expected):
    choices = [Separator(), {'name': 'A', 'value': 1}, {'name': 'B', 'value': 2}, 'b']
    assert run('rawlist', keys.ENTER, choices=choices, default=default) == expected


def test_rawlist_dicts():
    choices = [{'name': 'A', 'value': 'va'}, {'name': 'B'}, 'c']
    assert run('rawlist', '1' + keys.ENTER, choices=choices) == 'va'
    assert run('rawlist', '2' + keys.ENTER, choices=choices) == 'B'
    assert run('rawlist', '3' + keys.ENTER, choices=choices) == 'c'


def test_version():
    assert PyInquirer.__version__ == '1.0.4'


def test_print_json(capsys):
    import json
    from .helpers import remove_ansi_escape_sequences
    PyInquirer.print_json({'a': 'b'})
    out = capsys.readouterr().out
    assert '\\x1b' not in out  # escape sequences are printed as they are
    assert json.loads(remove_ansi_escape_sequences(out)) == {'a': 'b'}


@pytest.mark.parametrize('keys_, expected', [
    ('y', True), ('Y', True), ('n', False), ('N', False), (keys.ENTER, True)])
def test_confirm_ignores_other_keys(keys_, expected):
    from PyInquirer.prompts import confirm  # noqa
    text = 'xz' + keys.UP + keys.BACK + keys_ + keys.ENTER
    result, cli = feed_app_with_input('confirm', 'm', text)
    assert result is expected
    assert cli.current_buffer.text == ''


@pytest.mark.parametrize('validate', [
    lambda answer: len(answer) > 0 or 'Pick one', lambda answer: len(answer) > 0])
def test_checkbox_validate(validate):
    choices = [{'name': 'a'}, {'name': 'b'}]
    text = keys.ENTER + ' ' + keys.ENTER
    assert run('checkbox', text, choices=choices, validate=validate) == ['a']


def test_checkbox_plain_choices():
    text = ' ' + keys.DOWN + ' ' + keys.ENTER
    assert run('checkbox', text, choices=['a', 1, {'name': 'c'}]) == ['a', 1]


def test_list_plain_choices():
    assert run('list', keys.ENTER, choices=[1, 2]) == 1


@pytest.mark.parametrize('default, expected', [
    (None, 1), (2, 2), ('B', 2), ('b', 'b'), (4, 'b'), (0, 1), (99, 1),
    ('off', 1), (3, 1), ('zz', 1)])
def test_list_default(default, expected):
    choices = [Separator(), {'name': 'A', 'value': 1}, {'name': 'B', 'value': 2},
               {'name': 'off', 'disabled': 'no'}, 'b']
    assert run('list', keys.ENTER, choices=choices, default=default) == expected


def test_list_click():
    from prompt_toolkit.mouse_events import MouseEventTypes
    from PyInquirer.prompts.list import InquirerControl

    class Event(object):
        event_type = MouseEventTypes.MOUSE_DOWN

    class Cli(object):
        result = None

        def set_return_value(self, value):
            self.result = value

    control = InquirerControl([Separator(), {'name': 'n', 'value': 'v'}, 'b'])
    handlers = [t[2] for t in control._get_choice_tokens(None) if len(t) > 2]
    assert len(handlers) == 2  # separators can't be clicked
    cli = Cli()
    handlers[0](cli, Event())
    assert cli.result == 'v'


def test_editor_validate_function():
    from PyInquirer.prompts import editor  # noqa
    result = run('editor', keys.ENTER + 'x' + keys.ENTER, eargs={'editor': 'true'},
                 default='foo', validate=lambda text: 'x' in text or 'no x')
    assert 'x' in getattr(result, 'text', result)


def test_keyboard_interrupt(asked, monkeypatch):
    import sys

    def interrupt(app, **kwargs):
        raise KeyboardInterrupt()

    monkeypatch.setattr(sys.modules['PyInquirer.prompt'], 'run_application', interrupt)
    question = {'type': 'input', 'name': 'x', 'message': 'm'}
    assert prompt(question) == {}
    with pytest.raises(KeyboardInterrupt):
        prompt(question, raise_keyboard_interrupt=True)
