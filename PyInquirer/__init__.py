# -*- coding: utf-8 -*-

import os

from prompt_toolkit.styles import Style
from prompt_toolkit.validation import Validator, ValidationError
from pygments.token import Token

from .utils import print_json, format_json
from .separator import Separator
from .prompts import PromptParameterException
from .prompts.common import default_style
from .prompt import prompt

__version__ = '1.0.2'

__all__ = [
    'PromptParameterException',
    'Separator',
    'Style',
    'Token',
    'ValidationError',
    'Validator',
    'default_style',
    'format_json',
    'print_json',
    'prompt',
    'style_from_dict',
]


def here(p):
    # TODO: Is this being used externally or deprecate?
    return os.path.abspath(os.path.join(os.path.dirname(__file__), p))


def style_from_dict(style_dict):
    """Create a Style from a dict with `Token.X` or plain string keys.

    Kept for backwards compatibility, `Style.from_dict` can be used as well.
    """
    def class_name(key):
        # pygments tokens are tuples of strings
        return (key if isinstance(key, str) else '.'.join(key)).lower()

    return Style.from_dict(
        {class_name(key): value for key, value in style_dict.items()})
