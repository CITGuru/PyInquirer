# -*- coding: utf-8 -*-
"""
common prompt functionality
"""
import inspect

from prompt_toolkit.filters import Condition, IsDone
from prompt_toolkit.layout.containers import (
    ConditionalContainer, HSplit, ScrollOffsets, Window)
from prompt_toolkit.layout.controls import FormattedTextControl
from prompt_toolkit.layout.dimension import LayoutDimension as D
from prompt_toolkit.layout import Layout
from prompt_toolkit.mouse_events import MouseEventType
from prompt_toolkit.styles import Style
from prompt_toolkit.validation import Validator, ValidationError

from ..separator import Separator


def if_mousedown(handler):
    def handle_if_mouse_down(mouse_event):
        if mouse_event.event_type == MouseEventType.MOUSE_DOWN:
            return handler(mouse_event)
        else:
            return NotImplemented

    return handle_if_mouse_down


class Choice:
    """Internal representation of a choice (or Separator) of a question."""

    def __init__(self, choice):
        self.separator = choice if isinstance(choice, Separator) else None
        if not isinstance(choice, dict):
            choice = {'name': choice}
        self.name = choice.get('name')
        self.value = choice.get('value', self.name)
        self.short = choice.get('short', self.name)
        self.key = choice.get('key')
        self.description = choice.get('description')
        self.checked = bool(choice.get('checked'))
        self.disabled = choice.get('disabled')
        if self.disabled is True:
            self.disabled = 'Disabled'

    @property
    def selectable(self):
        return self.separator is None and not self.disabled


def build_choices(choices):
    result = [Choice(c) for c in choices]
    if not any(c.selectable for c in result):
        raise ValueError('At least one selectable choice is required')
    return result


def next_selectable(choices, index, step):
    """Index of the next selectable choice, wraps around at the ends."""
    index = (index + step) % len(choices)
    while not choices[index].selectable:
        index = (index + step) % len(choices)
    return index


def default_index(choices, default):
    """Index of the choice for `default`, which is a value, name or index.

    Falls back to the first selectable choice.
    """
    candidates = []
    if default is not None:
        candidates = [i for i, c in enumerate(choices) if c.value == default]
        candidates += [i for i, c in enumerate(choices) if c.name == default]
        if isinstance(default, dict):
            default_choice = Choice(default)
            candidates += [i for i, c in enumerate(choices)
                           if c.value == default_choice.value]
        if isinstance(default, int) and not isinstance(default, bool) and \
                0 <= default < len(choices):
            candidates.append(default)
    for i in candidates:
        if choices[i].selectable:
            return i
    return next_selectable(choices, -1, 1)


def add_abort_bindings(kb):
    # The application has to be left via exit: raising within the handler would
    # not restore the state of the terminal.
    @kb.add('c-q', eager=True)
    @kb.add('c-c', eager=True)
    def _(event):
        event.app.exit(exception=KeyboardInterrupt)


def build_layout(get_prompt_tokens, control, page_size=None,
                 get_error_message=None):
    """Layout with the question, the choices and an optional error line."""
    height = D(max=page_size) if page_size else None
    children = [
        Window(
            content=FormattedTextControl(get_prompt_tokens),
            dont_extend_height=True,
            wrap_lines=True),
        ConditionalContainer(
            Window(
                control,
                height=height,
                wrap_lines=True,
                scroll_offsets=ScrollOffsets(top=1, bottom=1)),
            filter=~IsDone()),
    ]
    if get_error_message:
        def get_error_tokens():
            return [('class:validation-toolbar', get_error_message() or '')]

        children.append(ConditionalContainer(
            Window(
                FormattedTextControl(get_error_tokens),
                dont_extend_height=True,
                wrap_lines=True),
            filter=~IsDone() & Condition(
                lambda: bool(get_error_message()))))
    return Layout(HSplit(children))


def get_error(validate, answer):
    """Run a validate function, return an error message or None."""
    verdict = validate(answer)
    if verdict == True:
        return None
    return verdict if isinstance(verdict, str) and verdict else 'invalid input'


def setup_validator(kwargs):
    # this is an internal helper not meant for public consumption!
    # note this works on a dictionary
    # 'validate' is a Validator class, a Validator instance or a function
    validate = kwargs.pop('validate', None)
    if not validate:
        return
    if inspect.isclass(validate) and issubclass(validate, Validator):
        kwargs['validator'] = validate()
    elif isinstance(validate, Validator):
        kwargs['validator'] = validate
    elif callable(validate):
        class _InputValidator(Validator):
            def validate(self, document):
                error = get_error(validate, document.text)
                if error:
                    raise ValidationError(
                        message=error,
                        cursor_position=len(document.text))
        kwargs['validator'] = _InputValidator()
    else:
        raise ValueError('\'validate\' needs to be a function or a Validator')


def setup_simple_validator(kwargs):
    # this is an internal helper not meant for public consumption!
    # note this works on a dictionary
    # this validates the answer not a buffer, the returned function returns an
    # error message or None
    validate = kwargs.pop('validate', None)
    if validate is None:
        return lambda answer: None
    if inspect.isclass(validate) or not callable(validate):
        raise ValueError('Here a simple validate function is expected, no class')
    return lambda answer: get_error(validate, answer)


# FIXME style defaults on detail level
default_style = Style.from_dict({
    'separator': '#6C6C6C',
    'questionmark': '#5F819D',
    'selected': '',  # default
    'pointer': '#FF9D00 bold',  # AWS orange
    'instruction': '',  # default
    'answer': '#FF9D00 bold',  # AWS orange
    'question': 'bold',
})
