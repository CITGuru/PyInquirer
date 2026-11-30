# -*- coding: utf-8 -*-
"""
`input` type question
"""
from prompt_toolkit.shortcuts import prompt
from prompt_toolkit.lexers import SimpleLexer

from .common import default_style, setup_validator

# use std prompt-toolkit control


def question(message, **kwargs):
    default = kwargs.pop('default', None)
    default = '' if default is None else str(default)
    setup_validator(kwargs)

    # TODO style defaults on detail level
    kwargs['style'] = kwargs.pop('style', default_style)
    qmark = kwargs.pop('qmark', '?')
    kwargs.setdefault('lexer', SimpleLexer('class:answer'))

    def _get_prompt_tokens():
        result = [
            ('class:questionmark', qmark),
            ('class:question', ' %s  ' % message)
        ]
        if kwargs.get('multiline'):
            result += [
                ('class:instruction', 'Multiline; finish with '),
                ('class:instruction reverse', 'Esc, ↵'),
                ('class:instruction', ' or '),
                ('class:instruction reverse', 'Alt+Enter'),
                ('class:questionmark', '\n> '),
            ]
        return result

    return prompt(
        message=_get_prompt_tokens,
        default=default,
        **kwargs
    )
