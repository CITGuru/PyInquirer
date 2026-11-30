from setuptools import setup, find_packages
from io import open
from os import path

here = path.abspath(path.dirname(__file__))

# get the dependencies
with open(path.join(here, 'requirements.txt'), encoding='utf-8') as f:
    all_reqs = f.read().split('\n')

install_requires = [x.strip() for x in all_reqs if x.strip() and (
    not x.startswith('#')) and (not x.startswith('-'))]

with open(path.join(here, 'README.md'), encoding='utf-8') as f:
    long_description = f.read()

setup(
    name='PyInquirer',
    version='1.0.3',
    description=(
          'Interactive command line prompts for Python: lists, checkboxes, '
          'confirmations, passwords and more, based on Inquirer.js'
    ),
    long_description=long_description,
    long_description_content_type='text/markdown',
    license='MIT',
    url='https://github.com/CITGuru/PyInquirer/',
    project_urls={
        'Source': 'https://github.com/CITGuru/PyInquirer',
        'Issues': 'https://github.com/CITGuru/PyInquirer/issues',
        'Changelog': 'https://github.com/CITGuru/PyInquirer/blob/master/CHANGELOG.md',
    },
    python_requires=">=3.8",
    classifiers=[
        'Development Status :: 4 - Beta',
        'Natural Language :: English',
        'Programming Language :: Python :: 3',
        'Environment :: Console',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
        'Topic :: Software Development :: User Interfaces',
        'Topic :: Software Development :: '
        'Libraries :: Application Frameworks',
    ],
    keywords='click, prompt-toolkit, cli, command-line, commandline, command-line-interface, python-inquiry, inquirer',
    packages=find_packages(include=['PyInquirer', 'PyInquirer.*']),
    include_package_data=True,
    author='Oyetoke Toby',
    download_url='https://github.com/CITGuru/PyInquirer/archive/1.0.3.tar.gz',
    install_requires=install_requires,
    author_email='oyetoketoby80@gmail.com',
)
