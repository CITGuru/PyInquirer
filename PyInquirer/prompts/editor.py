# -*- coding: utf-8 -*-
"""
`editor` type question
"""
import os
import sys
from prompt_toolkit.document import Document
from prompt_toolkit.formatted_text import FormattedText
from prompt_toolkit.shortcuts import PromptSession, print_formatted_text
from prompt_toolkit.validation import ValidationError
from prompt_toolkit.lexers import SimpleLexer

from .common import default_style, setup_validator


# use std prompt-toolkit control

WIN = sys.platform.startswith('win')

class EditorArgumentsError(Exception):
    pass

class Editor:

    def __init__(self, editor=None, env=None, require_save=True, extension='.txt'):
        self.editor = editor
        self.env = env
        self.require_save = require_save
        self.extension = extension

    def get_editor(self):
        if self.editor is not None and self.editor.lower() != "default":
            return self.editor
        for key in 'VISUAL', 'EDITOR':
            rv = os.environ.get(key)
            if rv:
                return rv
        if WIN:
            return 'notepad'
        for editor in 'vim', 'nano':
            if os.system('which %s >/dev/null 2>&1' % editor) == 0:
                return editor
        return 'vi'

    def edit_file(self, filename):
        import subprocess
        editor = self.get_editor()
        if self.env:
            environ = os.environ.copy()
            environ.update(self.env)
        else:
            environ = None
        try:
            c = subprocess.Popen('%s "%s"' % (editor, filename),
                                 env=environ, shell=True)
            exit_code = c.wait()
            if exit_code != 0:
                raise Exception('%s: Editing failed!' % editor)
        except OSError as e:
            raise Exception('%s: Editing failed: %s' % (editor, e))

    def edit(self, text):
        import tempfile

        text = text or ''
        if text and not text.endswith('\n'):
            text += '\n'

        fd, name = tempfile.mkstemp(prefix='editor-', suffix=self.extension)
        try:
            if WIN:
                encoding = 'utf-8-sig'
                text = text.replace('\n', '\r\n')
            else:
                encoding = 'utf-8'
            text = text.encode(encoding)

            f = os.fdopen(fd, 'wb')
            f.write(text)
            f.close()
            timestamp = os.path.getmtime(name)

            self.edit_file(name)

            if self.require_save \
               and os.path.getmtime(name) == timestamp:
                return None

            f = open(name, 'rb')
            try:
                rv = f.read()
            finally:
                f.close()
            return rv.decode('utf-8-sig').replace('\r\n', '\n')
        finally:
            os.unlink(name)

def edit(text=None, editor=None, env=None, require_save=True,
         extension='.txt', filename=None):
    r"""Edits the given text in the defined editor.  If an editor is given
    (should be the full path to the executable but the regular operating
    system search path is used for finding the executable) it overrides
    the detected editor.  Optionally, some environment variables can be
    used.  If the editor is closed without changes, `None` is returned.  In
    case a file is edited directly the return value is always `None` and
    `require_save` and `extension` are ignored.

    If the editor cannot be opened a :exc:`UsageError` is raised.

    Note for Windows: to simplify cross-platform usage, the newlines are
    automatically converted from POSIX to Windows and vice versa.  As such,
    the message here will have ``\n`` as newline markers.

    :param text: the text to edit.
    :param editor: optionally the editor to use.  Defaults to automatic
                   detection.
    :param env: environment variables to forward to the editor.
    :param require_save: if this is true, then not saving in the editor
                         will make the return value become `None`.
    :param extension: the extension to tell the editor about.  This defaults
                      to `.txt` but changing this might change syntax
                      highlighting.
    :param filename: if provided it will edit this file instead of the
                     provided text contents.  It will not use a temporary
                     file as an indirection in that case.
    """

    editor = Editor(editor=editor, env=env, require_save=require_save,
                    extension=extension)
    if filename is None:
        return editor.edit(text)
    editor.edit_file(filename)

class EditorSession(PromptSession):
    """PromptSession which starts with the given text."""

    def __init__(self, default_text='', **kwargs):
        self.default_text = default_text
        super().__init__(**kwargs)

    def prompt(self, *args, **kwargs):
        kwargs.setdefault('default', self.default_text)
        return super().prompt(*args, **kwargs)


def _edit_text(text, **editor_args):
    """Let the user edit `text`, return it unchanged if it wasn't saved."""
    edited = edit(text=text, **editor_args)
    if edited is None:
        return text
    # files end with a newline, which is only part of the answer if the text
    # ended with a newline before
    if edited.endswith('\n') and not text.endswith('\n'):
        edited = edited[:-1]
    return edited


def _read_file(filename):
    if not os.path.exists(filename):
        return ''
    with open(filename, encoding='utf-8-sig') as f:
        return f.read()


def _ask_in_editor(prompt_tokens, text, filename, validator, style,
                   **editor_args):
    """Open the editor until the text is valid, return the answer.

    The answer is the text, or `filename` if that file is edited.
    """
    while True:
        if filename:
            edit(filename=filename, **editor_args)
            text = _read_file(filename)
        else:
            text = _edit_text(text, **editor_args)

        try:
            if validator:
                validator.validate(Document(text))
        except ValidationError as e:
            # the error stays visible until the editor is opened again
            PromptSession(
                message=[
                    ('class:validation-toolbar', e.message),
                    ('class:instruction', ' Press <enter> to edit again '),
                ],
                style=style,
                erase_when_done=True,
            ).prompt()
            continue

        print_formatted_text(
            FormattedText(prompt_tokens + [('class:answer', 'Received')]),
            style=style)
        return filename or text


def question(message, **kwargs):
    default = kwargs.pop('default', None)
    default = '' if default is None else str(default)
    eargs = kwargs.pop('eargs', {})
    setup_validator(kwargs)

    for k, v in eargs.items():
        if v == "" or v == " ":
            raise EditorArgumentsError(
                "Args '{}' value should not be empty".format(k)
            )
    
    editor = eargs.get("editor", None)
    ext = eargs.get("ext", ".txt")
    env = eargs.get("env", None)
    filename = eargs.get("filename", None)
    save = eargs.get("save", None)

    # TODO style defaults on detail level
    kwargs['style'] = kwargs.pop('style', default_style)
    qmark = kwargs.pop('qmark', '?')
    
    def _get_prompt_tokens():
        return [
            ('class:questionmark', qmark),
            ('class:question', ' %s  ' % message)
        ]

    if editor:
        return _ask_in_editor(
            _get_prompt_tokens(), default, filename, kwargs.get('validator'),
            kwargs['style'], editor=editor, extension=ext, env=env,
            require_save=save)

    return EditorSession(
        default_text=default,
        message=_get_prompt_tokens,
        lexer=SimpleLexer('class:answer'),
        multiline=True,
        enable_open_in_editor=True,
        vi_mode=True,
        **kwargs
    )
