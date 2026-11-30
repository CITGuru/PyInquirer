# -*- coding: utf-8 -*-
import pytest
from prompt_toolkit.application.current import create_app_session
from prompt_toolkit.input import create_pipe_input
from prompt_toolkit.output import DummyOutput

import PyInquirer
from PyInquirer import (
    PromptParameterException, Separator, Token, prompt, style_from_dict)
from PyInquirer.prompts import list as list_prompt
from prompt_toolkit.validation import Validator, ValidationError

from .helpers import keys


def ask(questions, text, *args, **kwargs):
    with create_pipe_input() as inp:
        inp.send_text(text)
        with create_app_session(input=inp, output=DummyOutput()):
            return prompt(questions, *args, **kwargs)


def q(type_, **kwargs):
    return dict({'type': type_, 'name': 'x', 'message': 'msg'}, **kwargs)


def test_api():
    assert callable(prompt) and prompt.prompt is prompt
    with pytest.raises(PyInquirer.PromptParameterException):
        prompt({'type': 'list', 'name': 'x', 'message': 'm'})
    with pytest.raises(PromptParameterException):
        prompt({'type': 'list'})
    with pytest.raises(ValueError, match='No question type'):
        prompt(q('common'))
    from PyInquirer import color_print  # noqa


@pytest.mark.parametrize('key', [Token.QuestionMark, 'questionmark'])
def test_style_from_dict(key):
    style = style_from_dict({key: '#123456 bold'})
    attrs = style.get_attrs_for_style_str('class:questionmark')
    assert attrs.color == '123456' and attrs.bold


def test_attribute_error_is_not_swallowed():
    def choices(answers):
        return None.foo
    with pytest.raises(AttributeError):
        prompt(q('list', choices=choices))


@pytest.mark.parametrize('when, expected', [
    (True, {'x': True}), (False, {}),
    (lambda a: True, {'x': True}), (lambda a: False, {})])
def test_when(when, expected):
    assert ask(q('confirm', when=when), keys.ENTER) == expected


def test_callables():
    seen = []
    question = q(
        'list', message=lambda a: seen.append(dict(a)) or 'm',
        choices=lambda a: ['a', a['n']], default=lambda a: a['n'])
    assert ask(question, keys.ENTER, {'n': 'b'})['x'] == 'b'
    assert ask(question, keys.ENTER, {'n': 'c'})['x'] == 'c'
    assert seen == [{'n': 'b'}, {'n': 'c'}]


def test_callable_disabled():
    choices = [{'name': 'a', 'disabled': lambda a: 'no'},
               {'name': 'b', 'disabled': lambda a: False}]
    assert ask(q('list', choices=choices), keys.ENTER) == {'x': 'b'}


@pytest.mark.parametrize('question', [
    q('list', choices=['a']), q('checkbox', choices=['a']),
    q('rawlist', choices=['a']), q('confirm'), q('input'), q('password'),
    q('expand', choices=[{'key': 'a', 'name': 'a'}])])
def test_ctrl_c(question):
    assert ask(question, keys.CONTROLC) == {}
    with pytest.raises(KeyboardInterrupt):
        ask(question, keys.CONTROLC, raise_keyboard_interrupt=True)


@pytest.mark.parametrize('default, expected', [
    (None, 'b'), ('c', 'cv'), ('cv', 'cv'), (3, 'cv'), (4, 4), (1, 'b')])
def test_list_default(default, expected):
    choices = [Separator(), {'name': 'a', 'disabled': True}, 'b',
               {'name': 'c', 'value': 'cv'}, 4]
    assert ask(q('list', choices=choices, default=default), keys.ENTER) == \
        {'x': expected}


def test_list_click_returns_value():
    from prompt_toolkit.mouse_events import MouseEvent, MouseEventType, MouseButton
    from unittest import mock
    with create_pipe_input() as inp, \
            create_app_session(input=inp, output=DummyOutput()):
        app = list_prompt.question('m', choices=[{'name': 'n', 'value': 'v'}])
    control = list(app.layout.find_all_controls())[1]
    handler = [t[2] for t in control._get_choice_tokens() if len(t) == 3][0]
    event = MouseEvent(None, MouseEventType.MOUSE_DOWN, MouseButton.LEFT, frozenset())
    with mock.patch.object(list_prompt, 'get_app') as get_app:
        handler(event)
    get_app().exit.assert_called_once_with(result='v')


def test_no_selectable_choice():
    with pytest.raises(ValueError, match='selectable'):
        prompt(q('list', choices=[Separator()]))


@pytest.mark.parametrize('type_', ['list', 'checkbox'])
def test_trailing_separator_and_page_size(type_):
    choices = [str(i) for i in range(30)] + [Separator()]
    result = ask(q(type_, choices=choices, pageSize=5, mouse_support=False),
                 keys.UP + ' ' + keys.ENTER)
    assert result['x'] in ('29', ['29'])


def test_checkbox():
    choices = [Separator(), {'name': 'a', 'value': 1},
               {'name': 'b', 'checked': True, 'disabled': 'no'}, 'c',
               {'name': 'd', 'value': 4, 'checked': True}]
    assert ask(q('checkbox', choices=choices), ' ' + keys.ENTER) == {'x': [1, 4]}
    assert ask(q('checkbox', choices=choices), 'i' + keys.ENTER) == {'x': [1, 'c']}
    assert ask(q('checkbox', choices=choices), 'a' + keys.ENTER) == {'x': [1, 'c', 4]}
    assert ask(q('checkbox', choices=choices), 'aa' + keys.ENTER) == {'x': []}


@pytest.mark.parametrize('verdict', [False, None, 'error'])
def test_checkbox_validate(verdict):
    question = q('checkbox', choices=['a', 'b'],
                 validate=lambda answer: len(answer) > 0 or verdict)
    assert ask(question, keys.ENTER + ' ' + keys.ENTER) == {'x': ['a']}


def test_rawlist():
    choices = [Separator()] + [
        {'name': 'n%d' % i, 'value': i * 10} for i in range(1, 10)]
    assert ask(q('rawlist', choices=choices), '3' + keys.ENTER) == {'x': 30}
    assert ask(q('rawlist', choices=choices, default=2), keys.ENTER) == {'x': 20}
    with pytest.raises(ValueError, match='maximum'):
        prompt(q('rawlist', choices=choices + ['b']))


@pytest.mark.parametrize('default, text, expected', [
    ('b', '', 2), (1, '', 2), (None, 'b', 2), (None, keys.ENTER + 'a', 1)])
def test_expand(default, text, expected):
    choices = [{'key': 'a', 'name': 'A', 'value': 1},
               {'key': 'b', 'name': 'B', 'value': 2}]
    assert ask(q('expand', choices=choices, default=default),
               text + keys.ENTER) == {'x': expected}


def test_confirm_ignores_other_keys():
    assert ask(q('confirm'), 'xz' + keys.UP + 'n') == {'x': False}


class IsA(Validator):
    def validate(self, document):
        if document.text != 'a':
            raise ValidationError(
                message='not a', cursor_position=len(document.text))


@pytest.mark.parametrize('type_', ['input', 'password'])
@pytest.mark.parametrize('validate', [
    IsA, IsA(), lambda t: t == 'a', lambda t: t == 'a' or 'msg',
    lambda t: t == 'a' or None])
def test_text_validate(type_, validate):
    text = 'b' + keys.ENTER + keys.BACK + 'a' + keys.ENTER
    assert ask(q(type_, validate=validate), text) == {'x': 'a'}


def test_input_number_default():
    assert ask(q('input', default=12), '3' + keys.ENTER) == {'x': '123'}


def editor_script(tmp_path, text='edited\\n'):
    script = tmp_path / 'editor.sh'
    script.write_text('#!/bin/sh\nprintf "%s" >> "$1"\n' % text)
    script.chmod(0o755)
    return str(script)


def test_editor(tmp_path):
    question = q('editor', default='foo',
                 eargs={'editor': editor_script(tmp_path)},
                 validate=lambda text: text == 'foo\nedited')
    # no confirmation needed
    assert ask(question, '') == {'x': 'foo\nedited'}


@pytest.mark.parametrize('save', [True, False])
@pytest.mark.parametrize('default', ['foo', '', 'foo\n', 'foo\n\n', '\n'])
def test_editor_unchanged(default, save):
    question = q('editor', default=default,
                 eargs={'editor': 'true', 'save': save})
    assert ask(question, '') == {'x': default}


def test_editor_final_newline(tmp_path):
    script = editor_script(tmp_path)
    for default, expected in [('', 'edited'), ('foo', 'foo\nedited'),
                              ('foo\n', 'foo\nedited\n')]:
        question = q('editor', default=default, eargs={'editor': script})
        assert ask(question, '') == {'x': expected}


def test_editor_final_newline_after_editing_again(tmp_path):
    question = q('editor', default='foo\n',
                 eargs={'editor': editor_script(tmp_path)},
                 validate=lambda text: text.count('edited') >= 2)
    assert ask(question, keys.ENTER) == {'x': 'foo\nedited\nedited\n'}


def test_editor_invalid_edits_again(tmp_path):
    question = q('editor', eargs={'editor': editor_script(tmp_path)},
                 validate=lambda text: text.count('edited') >= 2 or 'More!')
    assert ask(question, keys.ENTER) == {'x': 'edited\nedited'}


def test_editor_invalid_cancelled():
    question = q('editor', eargs={'editor': 'true'}, validate=lambda text: False)
    assert ask(question, keys.CONTROLC) == {}


def test_editor_filename(tmp_path):
    path = tmp_path / 'file.txt'
    seen = []
    question = q('editor', eargs={'editor': editor_script(tmp_path),
                                  'filename': str(path)},
                 validate=lambda text: seen.append(text) or True)
    assert ask(question, '') == {'x': str(path)}
    assert seen == ['edited\n'] and path.read_text() == 'edited\n'


def test_editor_multiline_prompt():
    assert ask(q('editor', default='a'), 'b\x1b\r') == {'x': 'ab'}
