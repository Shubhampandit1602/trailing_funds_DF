# Validation notes

The public source subset was independently executed with Python 3.13.5, pytest 9.0.2 and openpyxl 3.1.5.

Command (from repository root):

```text
python -m pytest -q
```

```text
..........                                                               [100%]
10 passed in 0.05s
```

The supplied complete research snapshot separately passed 21 tests in the same environment. That larger suite includes synthetic generator tests and is not distributed here. The public subset has only the integrity and parser-registration tests; it must not be described as a 21-test public suite.

The public tests do not establish real bank compatibility, complete source-to-output accuracy, source authenticity or fund-trail matching effectiveness. No normalisation or matching success metrics are reported. The current source modules are retained from the supplied snapshot; aspirational wording in their docstrings should not be interpreted as a guarantee of evidential completeness.
