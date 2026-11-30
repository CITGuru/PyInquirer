# -*- coding: utf-8 -*-
"""
provide colorized output
"""
import sys

from prompt_toolkit.formatted_text import FormattedText
from prompt_toolkit.shortcuts import print_formatted_text


def _print_token_factory(col):
    """Internal helper to provide color names."""
    def _helper(msg):
        if sys.stdout.isatty():
            print_formatted_text(FormattedText([('fg:' + col, msg)]))
        else:
            # workaround if we have no terminal
            print(msg)
    return _helper

# used this for color source:
# http://unix.stackexchange.com/questions/105568/how-can-i-list-the-available-color-names
yellow = _print_token_factory('#dfaf00')
blue = _print_token_factory('#0087ff')
gray = _print_token_factory('#6c6c6c')
black = _print_token_factory('#000000')
red = _print_token_factory('#ff0000')
green = _print_token_factory('#00ff00')
magenta = _print_token_factory('#ff00ff')
cyan = _print_token_factory('#00ffff')
white = _print_token_factory('#ffffff')
