# PyInquirer

[![Backers on Open Collective](https://opencollective.com/pyinquirer/backers/badge.svg)](#backers)
[![Sponsors on Open Collective](https://opencollective.com/pyinquirer/sponsors/badge.svg)](#sponsors)

PyInquirer is a collection of common interactive command line prompts for Python, based on [Inquirer.js](https://github.com/SBoudrias/Inquirer.js): lists, checkboxes, confirmations, text and password input, and more.


## Table of Contents

1. [Documentation](#documentation)
   1. [Installation](#installation)
   2. [Quickstart](#quickstart)
   3. [Examples](#examples)
   4. [Question Types](#question-types)
   5. [Question Properties](#question-properties)
   6. [Prompt Options](#prompt-options)
   7. [User Interfaces and Styles](#user-interfaces-and-styles)
2. [Windows Platform](#windows-platform)
3. [Support](#support)
4. [Contribution](#contribution)
5. [License](#license)

## Goal and Philosophy

**PyInquirer** strives to be an easily embeddable and beautiful command line interface for [Python](https://python.org/). **PyInquirer** wants to make it easy for existing Inquirer.js users to write immersive command line applications in Python. We are convinced that its feature-set is the most complete for building immersive CLI applications. We also hope that **PyInquirer** proves itself useful to Python users.

**PyInquirer** should ease the process of

- providing *error feedback*
- *asking questions*
- *parsing* input
- *validating* answers
- managing *hierarchical prompts*

**Note:** **PyInquirer** provides the user interface and the inquiry session flow.

## Documentation

### Installation

Like most Python packages PyInquirer is available on [PyPI](https://pypi.org/project/PyInquirer/). Simply use pip to install the PyInquirer package

```shell
pip install PyInquirer
```

PyInquirer requires Python 3.8 or newer and prompt_toolkit 3.

### Quickstart

Like Inquirer.js, using inquirer is structured into two simple steps:

- you define a **list of questions** and hand them to **prompt**
- prompt returns a **dictionary of answers**, by the `name` of the questions

```python
from PyInquirer import prompt, print_json

questions = [
    {
        'type': 'input',
        'name': 'first_name',
        'message': 'What\'s your first name',
    }
]

answers = prompt(questions)
print_json(answers)  # use the answers as input for your app
```

A good starting point from here is probably the examples section.

### Examples

Most of the examples intend to demonstrate a single question type or feature:

- [editor.py](https://github.com/CITGuru/PyInquirer/blob/master/examples/editor.py)
- [expand.py](https://github.com/CITGuru/PyInquirer/blob/master/examples/expand.py)
- [list.py](https://github.com/CITGuru/PyInquirer/blob/master/examples/list.py)
- [password.py](https://github.com/CITGuru/PyInquirer/blob/master/examples/password.py)
- [when.py](https://github.com/CITGuru/PyInquirer/blob/master/examples/when.py)
- [checkbox.py](https://github.com/CITGuru/PyInquirer/blob/master/examples/checkbox.py)
- [confirm.py](https://github.com/CITGuru/PyInquirer/blob/master/examples/confirm.py)
- [hierarchical.py](https://github.com/CITGuru/PyInquirer/blob/master/examples/hierarchical.py)
- [pizza.py](https://github.com/CITGuru/PyInquirer/blob/master/examples/pizza.py) - demonstrate using different question types
- [input.py](https://github.com/CITGuru/PyInquirer/blob/master/examples/input.py)
- [rawlist.py](https://github.com/CITGuru/PyInquirer/blob/master/examples/rawlist.py)

To launch the examples from a clone of the repository, install the package and run them from the project directory:

```shell
pip install -e .
PYTHONPATH=. python examples/list.py
```

### Question Types

`questions` is a list of questions. Each question has a type.

#### List - `{type: 'list'}`

Take `type`, `name`, `message`, `choices`\[, `default`, `filter`\] properties. (Note that default must be the choice `index` in the array or a choice `value`)

![List prompt](https://raw.githubusercontent.com/citguru/PyInquirer/master/docs/images/list-prompt.png)

---

#### Raw List - `{type: 'rawlist'}`

Take `type`, `name`, `message`, `choices`\[, `default`, `filter`\] properties. (Note that default must be the choice `index` in the array or a choice `value`). At most 9 choices are supported.

![Raw list prompt](https://raw.githubusercontent.com/citguru/PyInquirer/master/docs/images/raw-list.png)

---

#### Expand - `{type: 'expand'}`

Take `type`, `name`, `message`, `choices`\[, `default`\] properties. (Note that default must be the `key` or the `index` of a choice. If `default` key not provided, then `help` will be used as default choice)

Note that the `choices` object will take an extra parameter called `key` for the `expand` prompt. This parameter must be a single (lowercased) character. The `h` option is added by the prompt and shouldn't be defined by the user.

See `examples/expand.py` for a running example.

![Expand prompt closed](https://raw.githubusercontent.com/citguru/PyInquirer/master/docs/images/expand-prompt-1.png) ![Expand prompt expanded](https://raw.githubusercontent.com/citguru/PyInquirer/master/docs/images/expand-prompt-2.png)

---

#### Checkbox - `{type: 'checkbox'}`

Take `type`, `name`, `message`, `choices`\[, `filter`, `validate`\] properties.

Choices marked as `{'checked': True}` will be checked by default.

Choices whose property `disabled` is truthy will be unselectable. If `disabled` is a string, then the string will be outputted next to the disabled choice, otherwise it'll default to `"Disabled"`. The `disabled` property can also be a synchronous function receiving the current answers as argument and returning a boolean or a string.

The `validate` function receives the list of the selected values.

The `pointer_index` kwarg can be used to specify initial pointer position.

![Checkbox prompt](https://raw.githubusercontent.com/citguru/PyInquirer/master/docs/images/checkbox-prompt.png)

---

#### Confirm - `{type: 'confirm'}`

Take `type`, `name`, `message`\[, `default`\] properties. `default` is expected to be a boolean if used.

![Confirm prompt](https://raw.githubusercontent.com/citguru/PyInquirer/master/docs/images/confirm-prompt.png)

---

#### Input - `{type: 'input'}`

Take `type`, `name`, `message`\[, `default`, `filter`, `validate`\] properties.

![Input prompt](https://raw.githubusercontent.com/citguru/PyInquirer/master/docs/images/input-prompt.png)

---

#### Password - `{type: 'password'}`

Take `type`, `name`, `message`\[, `default`, `filter`, `validate`\] properties.

![Password prompt](https://raw.githubusercontent.com/citguru/PyInquirer/master/docs/images/password-prompt.png)

---

#### Editor - `{type: 'editor'}`

Take `type`, `name`, `message`\[, `default`, `filter`, `validate`, `eargs`\] properties

##### Editor Arguments - `eargs`

Opens an empty or edits the default text in the defined editor. If an editor is given (should be the full path to the executable but the regular operating system search path is used for finding the executable) it overrides the detected editor. Optionally, some environment variables can be used. The answer is the text as of closing the editor, without the final newline unless `default` ends with one. If `validate` rejects it, the error is shown and the editor can be opened again. With `filename` the file is edited directly and its content is validated, the answer is the `filename` and `save` and `ext` are ignored. Without `editor` the text is entered in a multiline prompt, finish with escape and enter.

Takes:

- editor: accepts `default` to get the default platform editor. But you can also provide the path to an editor e.g `vi`.
- ext: the extension to tell the editor about. This defaults to `.txt` but changing this might change syntax highlighting e.g ".py"
- save: with `True` the edited text is only used if it has been saved.
- filename: accepts the path of a file you'd like to edit.
- env: accepts any given environment variables to pass to the editor

Launches an instance of the users preferred editor on a temporary file. Once the user exits their editor, the contents of the temporary file are read in as the result. The editor to use is determined by reading the `VISUAL` or `EDITOR` environment variables. If neither of those are present, notepad (on Windows) or the first of vim, nano and vi (Linux or Mac) is used.

### Question Properties

A question is a dictionary containing question related values:

- `type`: (String) Type of the prompt. Possible values: input, confirm, list, rawlist, expand, checkbox, password, editor
- `name`: (String) The name to use when storing the answer in the answers hash.
- `message`: (String|Function) The question to print. If defined as a function, the first parameter will be the current inquirer session answers.
- `default`: (String|Number|Array|Function) Default value(s) to use if nothing is entered, or a function that returns the default value(s). If defined as a function, the first parameter will be the current inquirer session answers.
- `choices`: (Array|Function) Choices array or a function returning a choices array. If defined as a function, the first parameter will be the current inquirer session answers. Array values can be simple strings, or objects containing a name (to display in list), a value (to save in the answers hash) and a short (to display after selection) properties. The choices array can also contain a Separator.
- `validate`: (Function, Validator) Receive the user input and should return true if the value is valid, and an error message (String) otherwise. If false is returned, a default error message is provided. All types with text input also accept a `Validator` of prompt_toolkit.
- `filter`: (Function) Receive the user input and return the filtered value to be used inside the program. The value returned will be added to the Answers hash.
- `when`: (Function, Boolean) Receive the current user answers hash and should return true or false depending on whether or not this question should be asked. The value can also be a simple boolean.
- `pageSize`: (Number) Change the number of lines that will be rendered when using list or checkbox.
- `mouse_support`: (Boolean) Set to `False` to ignore the mouse in list, rawlist, expand and checkbox questions. Defaults to `True`.
- `qmark`: (String) The text in front of the message. Defaults to `?`.

### Prompt Options

`prompt(questions, answers=None, **options)` takes the answers of a previous prompt and the following options:

- `style`: the style to use, see [below](#user-interfaces-and-styles).
- `raise_keyboard_interrupt`: with `True` pressing Ctrl-C raises `KeyboardInterrupt`. By default a message is printed and `prompt` returns an empty dictionary.
- `keyboard_interrupt_msg`: the message for Ctrl-C. Defaults to `Cancelled by user`.
- `patch_stdout`: with `True` output of other threads is printed above the prompt.

### User Interfaces and Styles

The colors are set by a style, which maps the parts of a prompt to [prompt_toolkit styles](https://python-prompt-toolkit.readthedocs.io/en/stable/pages/advanced_topics/styling.html):

```python
from PyInquirer import prompt, style_from_dict

style = style_from_dict({
    'questionmark': '#FF9D00 bold',
    'question': 'bold',
    'instruction': '',
    'pointer': '#FF9D00 bold',
    'selected': '#5F819D',
    'separator': '#6C6C6C',
    'answer': '#5F819D bold',
})

answers = prompt(questions, style=style)
```

## Windows Platform

**PyInquirer** is built on prompt_toolkit which is cross platform, and everything that you build on top should run fine on both Unix and Windows systems. On Windows, it uses a different event loop (WaitForMultipleObjects instead of select), and another input and output system. (Win32 APIs instead of pseudo-terminals and VT100.)

It's worth noting that the implementation is a "best effort of what is possible". Both Unix and Windows terminals have their limitations. But in general, the Unix experience will still be a little better.

For Windows, it's recommended to use either cmder or conemu.

## Support

Most of the questions are probably related to using a question type or feature. Please look up and study the appropriate examples first.

For bugs and feature requests open an [issue on GitHub](https://github.com/CITGuru/PyInquirer/issues). For common Python programming issues [Stack Overflow](https://stackoverflow.com/) might be a good place to search for an answer.

## Contribution

```shell
git clone git@github.com:CITGuru/PyInquirer.git
cd PyInquirer
python -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -e .
pip install pytest ptyprocess
```

With an environment ready you can add a new feature and check that everything works just fine

```shell
python -m pytest tests/
```

That's it, now you can fork a project and submit PR with your change!

## Contributors

This project exists thanks to all the people who contribute!

![Contributors](https://opencollective.com/pyinquirer/contributors.svg?width=890&button=false)

## Backers

Thank you to all our backers! [Become a backer](https://opencollective.com/pyinquirer#backer).

[![Backers](https://opencollective.com/pyinquirer/backers.svg?width=890)](https://opencollective.com/pyinquirer#backers)

## Sponsors

Support us by becoming a sponsor. Your logo will show up here with a link to your website. [Become a sponsor](https://opencollective.com/pyinquirer#sponsor).

[![Sponsor](https://opencollective.com/pyinquirer/sponsor/0/avatar.svg)](https://opencollective.com/pyinquirer/sponsor/0/website)

## License

Copyright (c) 2018 Oyetoke Toby (twitter: @oyetokeT)

Licensed under the MIT license.
