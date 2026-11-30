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

    def _get_prompt_tokens():
        return [
            ('class:questionmark', qmark),
            ('class:question', ' %s  ' % message)
        ]

    return prompt(
        message=_get_prompt_tokens,
        lexer=SimpleLexer('class:answer'),
        default=default,
        **kwargs
    )
