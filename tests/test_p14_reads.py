"""A read that no other part of the password's rule answers by itself (the expectation of P14, A): in a URL's password, whose rule asks the reads' own expression, and in `.netrc`, which asks what a key holds. Each is the case
of a mutant that lived since P12, whose older case passes by the reader that P12 brought, whatever that expression says."""
import pytest

from test_p12_rules import searched  # noqa: F401

READS = {"a variable": ("a.py", 'DB = "postgres://app:${DB_PASSWORD}@db.internal/app"'), "a command": ("a.py", 'DB = "postgres://app:$(get-password)@db.internal/app"'),
         "a workflow's expression": ("a.py", 'DB = "postgres://app:${{secrets.DB_PASSWORD}}@db.internal/app"'), "a template's expression": ("a.py", 'DB = "postgres://app:{{db_password}}@db.internal/app"'),
         "a variable in .netrc": (".netrc", "machine db.internal login app password ${DB_PASSWORD}")}


@pytest.mark.parametrize("case", READS)
def test_a_read_alone_passes(searched, case):  # noqa: F811
    assert searched(case, *READS[case]) == set()
