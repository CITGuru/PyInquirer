Changelog
=========

Unreleased
----------

Requirements:

* Requires Python 3.8+ and prompt_toolkit 3 (was pinned to 1.0.14). Works with
  Python 3.10+, where importing PyInquirer failed. (#14, #181, #190, #198)
* ``regex`` is no longer a dependency. (#63)
* The ``examples`` package is no longer installed.

Fixes:

* ``from PyInquirer import prompt`` is the function again; ``prompt.prompt()``,
  as needed on master, still works. (#192)
* Ctrl-C restores the terminal. (#120)
* ``message`` can be a function. (#49, #96)
* ``when`` can be a boolean, ``False`` used to be ignored.
* Callable ``choices`` are evaluated every time a question is asked, questions
  are no longer modified.
* An ``AttributeError`` is no longer reported as unknown question type.
* ``style_from_dict`` accepts ``Token.X`` as well as string keys. (#139)
* ``PyInquirer.PromptParameterException`` is the exception actually raised.
* ``PyInquirer.color_print`` can be imported.
* ``validate`` can be a function for all text prompts, or a ``Validator``
  instance.
* checkbox: ``validate`` is applied. (#46, #161)
* checkbox: choices can be strings and are no longer cut off; the question isn't
  centered; separators and disabled choices can't be selected.
* list: disabled choices can't be selected initially. (#78)
* list: clicking a choice returns its value instead of its name.
* list: choices don't have to be strings.
* rawlist: choices can be dicts, ``default`` is supported. (#18)
* input: ``default`` can be a number. (#155)
* editor: function validators work and the edited text is used. (#70)
* editor: the text isn't shown again and needs no confirmation after closing the
  editor. If it is invalid, the editor can be opened again. (#35)
* expand: ``default`` can be an index.
* confirm: keys other than y, n and enter are ignored.
* Long messages and choices are wrapped. (#166, #177, #186)
* ``short`` is shown after a selection. (#10)
* ``disabled`` can be a function.

Features:

* ``pageSize`` for list and checkbox. (#54, #183)
* ``mouse_support=False`` disables the mouse. (#57, #107)
