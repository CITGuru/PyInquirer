# -*- coding: utf-8 -*-
"""
`checkbox` type question
"""
from prompt_toolkit.application import Application
from prompt_toolkit.key_binding import KeyBindings
from prompt_toolkit.layout.controls import FormattedTextControl

from . import PromptParameterException
from .common import (
    add_abort_bindings, build_choices, build_layout, default_style,
    if_mousedown, next_selectable, setup_simple_validator)


# custom control based on FormattedTextControl


class InquirerControl(FormattedTextControl):
    def __init__(self, choices, pointer_index, **kwargs):
        self.pointer_sign = kwargs.pop("pointer_sign", "\u276f")
        self.selected_sign = kwargs.pop("selected_sign", "\u25cf")
        self.unselected_sign = kwargs.pop("unselected_sign", "\u25cb")
        self.answered = False
        self.error_message = None
        self.choices = build_choices(choices)
        # first selectable choice at or after the requested position
        self.pointer_index = next_selectable(self.choices, pointer_index - 1, 1)
        # list of values
        self.selected_options = [
            c.value for c in self.choices if c.selectable and c.checked]
        super().__init__(self._get_choice_tokens, **kwargs)

    @property
    def choice_count(self):
        return len(self.choices)

    def toggle(self, index):
        value = self.choices[index].value
        self.error_message = None
        if value in self.selected_options:
            self.selected_options.remove(value)
        else:
            self.selected_options.append(value)

    def _get_choice_tokens(self):
        tokens = []

        def append(index, choice):
            if choice.separator:
                tokens.append(('class:separator', '  %s\n' % choice.separator))
                return

            selected = (choice.value in self.selected_options)  # use value to check if option has been selected
            pointed_at = (index == self.pointer_index)

            @if_mousedown
            def select_item(mouse_event):
                # bind option with this index to mouse event
                self.toggle(index)

            if pointed_at:
                tokens.append(('class:pointer', ' {}'.format(self.pointer_sign), select_item))  # ' >'
            else:
                tokens.append(('', '  '))
            # 'o ' - FISHEYE
            if choice.disabled:
                tokens.append(('', '- %s (%s)' % (choice.name, choice.disabled)))
            else:
                if selected:
                    tokens.append(('class:selected', '{} '.format(self.selected_sign), select_item))
                else:
                    tokens.append(('', '{} '.format(self.unselected_sign), select_item))

                if pointed_at:
                    tokens.append(('[SetCursorPosition]', ''))

                label = str(choice.name)
                if choice.description:
                    label = '%s - %s' % (label, choice.description)
                tokens.append(('', label, select_item))
            tokens.append(('', '\n'))

        # prepare the select choices
        for i, choice in enumerate(self.choices):
            append(i, choice)
        if not self.choices[-1].separator:
            tokens.pop()  # Remove last newline.
        return tokens

    def get_selected_choices(self):
        return [c for c in self.choices
                if c.selectable and c.value in self.selected_options]

    def get_selected_values(self):
        # get values not labels
        return [c.value for c in self.get_selected_choices()]

    @property
    def line_count(self):
        return len(self.choices)


def question(message, **kwargs):
    # TODO add bottom-bar (Move up and down to reveal more choices)
    if not 'choices' in kwargs:
        raise PromptParameterException('choices')
    # this does not implement default, use checked...
    if 'default' in kwargs:
        raise ValueError('Checkbox does not implement \'default\' '
                         'use \'checked\':True\' in choice!')

    choices = kwargs.pop('choices', None)
    get_error = setup_simple_validator(kwargs)

    # TODO style defaults on detail level
    style = kwargs.pop('style', default_style)

    page_size = kwargs.pop('pageSize', None)
    mouse_support = kwargs.pop('mouse_support', True)
    pointer_index = kwargs.pop('pointer_index', 0)
    additional_parameters = dict()
    additional_parameters.update({"pointer_sign": kwargs.pop('pointer_sign', '\u276f')})
    additional_parameters.update({"selected_sign": kwargs.pop('selected_sign', '\u25cf')})
    additional_parameters.update({"unselected_sign": kwargs.pop('unselected_sign', '\u25cb')})

    ic = InquirerControl(choices, pointer_index, **additional_parameters)
    qmark = kwargs.pop('qmark', '?')

    def get_prompt_tokens():
        tokens = []

        tokens.append(('class:questionmark', qmark))
        tokens.append(('class:question', ' %s ' % message))
        if ic.answered:
            selected = ic.get_selected_choices()
            if len(selected) == 0:
                tokens.append(('class:answer', ' done'))
            elif len(selected) == 1:
                tokens.append(('class:answer', ' [%s]' % selected[0].short))
            else:
                tokens.append(('class:answer',
                               ' done (%d selections)' % len(selected)))
        else:
            tokens.append(('class:instruction',
                           ' (<up,k>, <down,j> to move, <space> to select, <a> '
                           'to toggle, <i> to invert)'))
        return tokens

    # key bindings
    kb = KeyBindings()
    add_abort_bindings(kb)

    @kb.add(' ', eager=True)
    def toggle(event):
        ic.toggle(ic.pointer_index)

    @kb.add('i', eager=True)
    def invert(event):
        ic.error_message = None
        ic.selected_options = [c.value for c in ic.choices if c.selectable and
                               c.value not in ic.selected_options]

    @kb.add('a', eager=True)
    def toggle_all(event):
        ic.error_message = None
        missing = [c.value for c in ic.choices if c.selectable and
                   c.value not in ic.selected_options]
        if missing:
            ic.selected_options.extend(missing)
        else:  # all choices have been selected
            ic.selected_options = []

    @kb.add('down', eager=True)
    @kb.add('j', eager=True)
    def move_cursor_down(event):
        ic.pointer_index = next_selectable(ic.choices, ic.pointer_index, 1)

    @kb.add('up', eager=True)
    @kb.add('k', eager=True)
    def move_cursor_up(event):
        ic.pointer_index = next_selectable(ic.choices, ic.pointer_index, -1)

    @kb.add('enter', eager=True)
    def set_answer(event):
        answer = ic.get_selected_values()
        ic.error_message = get_error(answer)
        if ic.error_message is None:
            ic.answered = True
            event.app.exit(result=answer)

    return Application(
        layout=build_layout(
            get_prompt_tokens, ic, page_size, lambda: ic.error_message),
        key_bindings=kb,
        mouse_support=mouse_support,
        style=style
    )
