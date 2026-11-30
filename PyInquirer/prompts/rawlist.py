# -*- coding: utf-8 -*-
"""
`rawlist` type question
"""
from prompt_toolkit.application import Application
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout.controls import FormattedTextControl

from . import PromptParameterException
from .common import (
    add_abort_bindings, build_choices, build_layout, default_index,
    default_style, if_mousedown)


# custom control based on FormattedTextControl

class InquirerControl(FormattedTextControl):
    def __init__(self, choices, default=None, **kwargs):
        self.answered = False
        self.choices = build_choices(choices)
        key = 1  # used for numeric keys
        for choice in self.choices:
            if choice.selectable:
                choice.key = key
                key += 1
        if key > 10:
            raise ValueError('rawlist supports only a maximum of 9 choices!')
        self.pointer_index = default_index(self.choices, default)
        super().__init__(self._get_choice_tokens, **kwargs)

    @property
    def choice_count(self):
        return len(self.choices)

    def _get_choice_tokens(self):
        tokens = []

        def _append(index, choice):
            if choice.separator:
                tokens.append(('class:separator', '   %s\n' % choice.separator))
            elif choice.disabled:
                tokens.append(('', '  -  %s (%s)\n' % (choice.name,
                                                       choice.disabled)))
            else:
                pointed_at = (index == self.pointer_index)

                @if_mousedown
                def select_item(mouse_event):
                    # bind option with this index to mouse event
                    self.pointer_index = index

                tokens.append(('class:selected' if pointed_at else '',
                               '  %d) %s' % (choice.key, choice.name),
                               select_item))
                tokens.append(('', '\n'))

        # prepare the select choices
        for i, choice in enumerate(self.choices):
            _append(i, choice)
        tokens.append(('', '  Answer: %d' % self.get_selection().key))
        return tokens

    def get_selection(self):
        return self.choices[self.pointer_index]

    def get_selected_value(self):
        # get value not label
        return self.get_selection().value


def question(message, **kwargs):
    if not 'choices' in kwargs:
        raise PromptParameterException('choices')
    qmark = kwargs.pop('qmark', '?')
    choices = kwargs.pop('choices', None)
    default = kwargs.pop('default', None)
    mouse_support = kwargs.pop('mouse_support', True)

    # TODO style defaults on detail level
    style = kwargs.pop('style', default_style)

    ic = InquirerControl(choices, default)

    def get_prompt_tokens():
        tokens = []

        tokens.append(('class:questionmark', qmark))
        tokens.append(('class:question', ' %s ' % message))
        if ic.answered:
            tokens.append(('class:answer', ' %s' % ic.get_selection().short))
        return tokens

    # key bindings
    kb = KeyBindings()
    add_abort_bindings(kb)

    # add key bindings for choices
    for i, c in enumerate(ic.choices):
        if c.selectable:
            def _reg_binding(i, keys):
                # trick out late evaluation with a "function factory":
                # http://stackoverflow.com/questions/3431676/creating-functions-in-a-loop
                @kb.add(keys, eager=True)
                def select_choice(event):
                    ic.pointer_index = i
            _reg_binding(i, '%d' % c.key)

    @kb.add('enter', eager=True)
    def set_answer(event):
        ic.answered = True
        event.app.exit(result=ic.get_selected_value())

    return Application(
        layout=build_layout(get_prompt_tokens, ic),
        key_bindings=kb,
        mouse_support=mouse_support,
        style=style
    )
