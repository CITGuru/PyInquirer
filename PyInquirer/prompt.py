# -*- coding: utf-8 -*-

from contextlib import contextmanager

from prompt_toolkit.application import Application
from prompt_toolkit.patch_stdout import patch_stdout as pt_patch_stdout
from prompt_toolkit.shortcuts import PromptSession

from .prompts import (
    PromptParameterException, checkbox, confirm, editor, expand, input, list,
    password, rawlist)

QUESTION_TYPES = {
    'checkbox': checkbox,
    'confirm': confirm,
    'editor': editor,
    'expand': expand,
    'input': input,
    'list': list,
    'password': password,
    'rawlist': rawlist,
}


def _resolve_choices(choices, answers):
    """Evaluate callables in choices without modifying the question."""
    if callable(choices):
        choices = choices(answers)
    resolved = []
    for choice in choices:
        if isinstance(choice, dict) and callable(choice.get('disabled')):
            choice = dict(choice, disabled=choice['disabled'](answers))
        resolved.append(choice)
    return resolved


def prompt(questions, answers=None, **kwargs):
    if isinstance(questions, dict):
        questions = [questions]
    answers = answers or {}

    patch_stdout = kwargs.pop('patch_stdout', False)
    # accepted for backwards compatibility, without effect
    kwargs.pop('return_asyncio_coroutine', None)
    kwargs.pop('true_color', None)
    kwargs.pop('refresh_interval', None)
    kbi_msg = kwargs.pop('keyboard_interrupt_msg', 'Cancelled by user')
    raise_kbi = kwargs.pop('raise_keyboard_interrupt', False)

    for question in questions:
        for required in ('type', 'name', 'message'):
            if required not in question:
                raise PromptParameterException(required)

        _kwargs = {}
        _kwargs.update(kwargs)
        _kwargs.update(question)
        type_ = _kwargs.pop('type')
        name = _kwargs.pop('name')
        message = _kwargs.pop('message')
        when = _kwargs.pop('when', None)
        filter_ = _kwargs.pop('filter', None)

        if type_ not in QUESTION_TYPES:
            raise ValueError('No question type \'%s\'' % type_)

        try:
            if when is not None:
                if callable(when):
                    try:
                        when = when(answers)
                    except Exception as e:
                        raise ValueError(
                            'Problem in \'when\' check of %s question: %s' %
                            (name, e)) from e
                elif not isinstance(when, bool):
                    raise ValueError('\'when\' needs to be a boolean or a '
                                     'function that accepts a dict argument')
                if not when:
                    continue
            if filter_ and not callable(filter_):
                raise ValueError('\'filter\' needs to be function that '
                                 'accepts an argument')

            if callable(message):
                message = message(answers)
            if _kwargs.get('choices') is not None:
                _kwargs['choices'] = _resolve_choices(
                    _kwargs['choices'], answers)
            if callable(_kwargs.get('default')):
                _kwargs['default'] = _kwargs['default'](answers)

            with pt_patch_stdout() if patch_stdout else _dummy_context_manager():
                result = QUESTION_TYPES[type_].question(message, **_kwargs)

                if isinstance(result, PromptSession):
                    answer = result.prompt()
                elif isinstance(result, Application):
                    answer = result.run()
                else:
                    answer = result

            if answer is not None:
                if filter_:
                    try:
                        answer = filter_(answer)
                    except Exception as e:
                        raise ValueError(
                            'Problem processing \'filter\' of %s question: %s' %
                            (name, e)) from e
                answers[name] = answer
        except KeyboardInterrupt as exc:
            if raise_kbi:
                raise exc from None
            if kbi_msg:
                print('')
                print(kbi_msg)
                print('')
            return {}
    return answers


# `PyInquirer.prompt` used to be this module on the (unreleased) master branch,
# keep `prompt.prompt(...)` working for everybody who installed from there.
prompt.prompt = prompt


@contextmanager
def _dummy_context_manager():
    yield

# TODO:
# Bottom Bar - inquirer.ui.BottomBar
