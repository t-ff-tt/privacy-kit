"""The check digits and the facts of PLAN.md, 2.2, by the generators' own code (decision 14).

The planted and the clean generators compute every check digit here, never with the
kit's code, which P4 to P6 write apart, in src/. Each function takes a value already
isolated; none of them looks for a value in a text, except edge_free, which tells the
generators when a drawn text would sit at an edge that a doubt of PLAN.md, 4.4 leaves open.
"""
import datetime
import re

DDDS = tuple(f"{n}" for n in (*range(11, 20), 21, 22, 24, 27, 28, *range(31, 36), 37, 38, *range(41, 50), 51,
                               *range(53, 56), *range(61, 70), 71, *range(73, 76), 77, 79, *range(81, 90), *range(91, 100)))
FIRST_OF_EIGHT, FIRST_OF_NINE = "23456", "6789"  # Resolution 749/2022, and 777/2025 from 2027-03-01
CNPJ_WEIGHTS = (5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2)
KEYS = ("senha", "password", "passwd", "pwd", "token", "secret", "api_key", "apikey", "client_secret", "aws_secret_access_key")
PHONE_WORDS = ("tel", "telefone", "fone", "celular", "cel", "whatsapp", "whats", "zap", "phone", "mobile", "cell")
RUN = re.compile(r"(?<![0-9])(?:[0-9]{11}|[0-9]{14})(?![0-9])")
CAPITALS_AND_DIGITS = re.compile(r"[0-9A-Z]{14,}")


def cpf_digits(base):
    """The CPF's two digits, as the Receita's manual writes them: each digit times 9, 8, 7 and
    on, from the units digit; the sum's remainder by 11, 10 counted as 0; the second over the
    base with the first in it."""
    found = ""
    for _ in range(2):
        body = base + found
        remainder = sum(int(digit) * weight for digit, weight in zip(reversed(body), range(9, -1, -1))) % 11
        found += str(0 if remainder == 10 else remainder)
    return found


def cnpj_digits(base):
    """The CNPJ's two digits, numeric or alphanumeric: each character worth its ASCII code
    minus 48; the weights 5, 4, 3, 2, 9 to 2, then 6 and the same; a remainder of 0 or 1 gives 0."""
    found = ""
    for weights in (CNPJ_WEIGHTS, (6,) + CNPJ_WEIGHTS):
        remainder = sum((ord(char) - 48) * weight for char, weight in zip(base + found, weights)) % 11
        found += "0" if remainder < 2 else str(11 - remainder)
    return found


def equal(text):
    return len(set(text)) == 1


def ddd_valid(ddd):
    return ddd in DDDS


def phone_valid(ddd, number):
    """A formatted phone of 2.2: a valid DDD, eight digits starting 2 to 6 or nine starting 6 to
    9, and not one repeated digit, with the DDD or without it."""
    first = {8: FIRST_OF_EIGHT, 9: FIRST_OF_NINE}.get(len(number), "")
    return (ddd_valid(ddd) and number.isdigit() and number[:1] in tuple(first)
            and not equal(number) and not equal(ddd + number))


def is_datetime(text):
    """14 digits that form a date and time, YYYYMMDDhhmmss, from 1970 to 2099."""
    if len(text) != 14 or not text.isdigit() or not 1970 <= int(text[:4]) <= 2099:
        return False
    try:
        datetime.datetime(*(int(text[at:at + size]) for at, size in ((0, 4), (4, 2), (6, 2), (8, 2), (10, 2), (12, 2))))
    except ValueError:
        return False
    return True


def is_cpf(text):
    return len(text) == 11 and text.isdigit() and not equal(text) and cpf_digits(text[:9]) == text[9:]


def is_cnpj(text):
    """A CNPJ, numeric or alphanumeric: 12 capitals or digits, then two digits, valid, not equal."""
    return (re.fullmatch(r"[0-9A-Z]{12}[0-9]{2}", text) is not None and not equal(text)
            and cnpj_digits(text[:12]) == text[12:])


def phone_shaped(text):
    """The label phone of the 11 bare digits: a valid DDD followed by 9, not one repeated digit."""
    return len(text) == 11 and text.isdigit() and ddd_valid(text[:2]) and text[2] == "9" and not equal(text)


def edge_free(text):
    """No run of exactly 11 or 14 digits, and no 14 capitals and digits with a valid check digit
    inside a run of them (doubt 3: which neighbours make a value bare)."""
    if RUN.search(text):
        return False
    for run in CAPITALS_AND_DIGITS.findall(text):
        if any(not window.isdigit() and is_cnpj(window) for window in (run[at:at + 14] for at in range(len(run) - 13))):
            return False
    return True
