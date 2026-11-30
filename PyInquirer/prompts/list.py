# -*- coding: utf-8 -*-
"""
`list` type question
"""
from prompt_toolkit.application import Application, get_app
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout.controls import FormattedTextControl

from . import PromptParameterException
from .common import (
    add_abort_bindings, build_choices, build_layout, default_index,
    default_style, if_mousedown, next_selectable)

# custom control based on FormattedTextControl
# docu here:
# https://github.com/jonathanslenders/python-prompt-toolkit/issues/281
# https://github.com/jonathanslenders/python-prompt-toolkit/blob/master/examples/full-screen-layout.py
# https://github.com/jonathanslenders/python-prompt-toolkit/blob/master/docs/pages/full_screen_apps.rst


class InquirerControl(FormattedTextControl):
    def __init__(self, choices, default, **kwargs):
        self.answered = False
        self.choices = build_choices(choices)
        self.selected_option_index = default_index(self.choices, default)
        super().__init__(self._get_choice_tokens, **kwargs)

    @property
    def choice_count(self):
        return len(self.choices)

    def _get_choice_tokens(self):
        tokens = []

        def append(index, choice):
            selected = (index == self.selected_option_index)

            @if_mousedown
            def select_item(mouse_event):
                # bind option with this index to mouse event
                self.selected_option_index = index
                self.answered = True
                get_app().exit(result=self.get_selection().value)

            if choice.separator:
                tokens.append(('class:separator', '  %s\n' % choice.separator))
                return
            tokens.append(('class:pointer' if selected else '',
                           ' \u276f ' if selected else '   '))
            if selected:
                tokens.append(('[SetCursorPosition]', ''))
            if choice.disabled:
                tokens.append(('', '- %s (%s)' % (choice.name, choice.disabled)))
            else:
                tokens.append(('class:selected' if selected else '',
                               str(choice.name), select_item))
            tokens.append(('', '\n'))

        # prepare the select choices
        for i, choice in enumerate(self.choices):
            append(i, choice)
        if not self.choices[-1].separator:
            tokens.pop()  # Remove last newline.
        return tokens

    def get_selection(self):
        return self.choices[self.selected_option_index]


def question(message, **kwargs):
    if not 'choices' in kwargs:
        raise PromptParameterException('choices')

    choices = kwargs.pop('choices', None)
    default = kwargs.pop('default', None)
    qmark = kwargs.pop('qmark', '?')
    page_size = kwargs.pop('pageSize', None)
    mouse_support = kwargs.pop('mouse_support', True)
    # TODO style defaults on detail level
    style = kwargs.pop('style', default_style)

    ic = InquirerControl(choices, default=default)

    def get_prompt_tokens():
        tokens = []

        tokens.append(('class:questionmark', qmark))
        tokens.append(('class:question', ' %s ' % message))
        if ic.answered:
            tokens.append(('class:answer', ' %s' % ic.get_selection().short))
        else:
            tokens.append(('class:instruction', ' (Use arrow keys)'))
        return tokens

    # key bindings
    kb = KeyBindings()
    add_abort_bindings(kb)

    @kb.add('down', eager=True)
    def move_cursor_down(event):
        ic.selected_option_index = next_selectable(
            ic.choices, ic.selected_option_index, 1)

    @kb.add('up', eager=True)
    def move_cursor_up(event):
        ic.selected_option_index = next_selectable(
            ic.choices, ic.selected_option_index, -1)

    @kb.add('enter', eager=True)
    def set_answer(event):
        ic.answered = True
        event.app.exit(result=ic.get_selection().value)

    return Application(
        layout=build_layout(get_prompt_tokens, ic, page_size),
        key_bindings=kb,
        mouse_support=mouse_support,
        style=style
    )
