# -*- coding: utf-8 -*-
"""
`expand` type question
"""
from prompt_toolkit.application import Application
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout.controls import FormattedTextControl

from . import PromptParameterException
from .common import (
    Choice, add_abort_bindings, build_layout, default_style, if_mousedown)

HELP = '__HELP__'


# custom control based on FormattedTextControl

class InquirerControl(FormattedTextControl):
    def __init__(self, choices, default=None, **kwargs):
        self.answered = False
        self._init_choices(choices, default)
        self._help_active = False  # help is activated via 'h' key
        super().__init__(self._get_choice_tokens, **kwargs)

    def _init_choices(self, choices, default=None):
        self.choices = [Choice(c) for c in choices]
        for choice in self.choices:
            if not choice.separator and not choice.key:
                raise PromptParameterException('key')

        # append the help choice
        self.choices.append(Choice(
            {'key': 'h', 'name': 'Help, list all options', 'value': HELP}))

        # set the default: the key or the index of a choice, otherwise help
        self.pointer_index = len(self.choices) - 1
        for i, choice in enumerate(self.choices):
            if not choice.separator and (
                    choice.key == default or
                    (i == default and not isinstance(default, bool))):
                self.pointer_index = i
        # default key is in uppercase
        selected = self.get_selection()
        selected.key = selected.key.upper()

    @property
    def choice_count(self):
        return len(self.choices)

    def _get_choice_tokens(self):
        tokens = []

        def _append(index, choice):
            if choice.separator:
                tokens.append(('class:separator', '   %s\n' % choice.separator))
            else:
                pointed_at = (index == self.pointer_index)

                @if_mousedown
                def select_item(mouse_event):
                    # bind option with this index to mouse event
                    self.pointer_index = index

                tokens.append(('class:selected' if pointed_at else '',
                               '  %s) %s' % (choice.key, choice.name),
                               select_item))
                tokens.append(('', '\n'))

        if self._help_active:
            # prepare the select choices
            for i, choice in enumerate(self.choices):
                _append(i, choice)
            tokens.append(('', '  Answer: %s' % self.get_selection().key))
        else:
            tokens.append(('class:pointer', '>> '))
            tokens.append(('', str(self.get_selection().name)))
        return tokens

    def get_selection(self):
        return self.choices[self.pointer_index]

    def get_selected_value(self):
        # get value not label
        return self.get_selection().value


def question(message, **kwargs):
    # TODO up, down navigation
    if not 'choices' in kwargs:
        raise PromptParameterException('choices')

    choices = kwargs.pop('choices', None)
    default = kwargs.pop('default', None)
    qmark = kwargs.pop('qmark', '?')
    mouse_support = kwargs.pop('mouse_support', True)
    # TODO style defaults on detail level
    style = kwargs.pop('style', default_style)

    ic = InquirerControl(choices, default)

    def get_prompt_tokens():
        tokens = []

        tokens.append(('class:questionmark', qmark))
        tokens.append(('class:question', ' %s ' % message))
        if not ic.answered:
            tokens.append(('class:instruction', ' (%s)' % ''.join(
                [c.key for c in ic.choices if not c.separator])))
        else:
            tokens.append(('class:answer', ' %s' % ic.get_selected_value()))
        return tokens

    # key bindings
    kb = KeyBindings()
    add_abort_bindings(kb)

    # add key bindings for choices
    for i, c in enumerate(ic.choices):
        if not c.separator:
            def _reg_binding(i, keys):
                # trick out late evaluation with a "function factory":
                # http://stackoverflow.com/questions/3431676/creating-functions-in-a-loop
                @kb.add(keys, eager=True)
                def select_choice(event):
                    ic.pointer_index = i
            if c.key not in ['h', 'H']:
                _reg_binding(i, c.key)
                if c.key.isupper():
                    _reg_binding(i, c.key.lower())

    @kb.add('H', eager=True)
    @kb.add('h', eager=True)
    def help_choice(event):
        ic._help_active = not ic._help_active

    @kb.add('enter', eager=True)
    def set_answer(event):
        selected_value = ic.get_selected_value()
        if selected_value == HELP:
            ic._help_active = True
        else:
            ic.answered = True
            event.app.exit(result=selected_value)

    return Application(
        layout=build_layout(get_prompt_tokens, ic),
        key_bindings=kb,
        mouse_support=mouse_support,
        style=style
    )
