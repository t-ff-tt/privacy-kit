"""Check digits and number rules of the plan's 2.2, computed by this code."""

import datetime


def _span(a, b):
    return list(range(a, b + 1))


# The 67 DDDs of 2.2, as ranges and single values.
DDDS = frozenset(
    _span(11, 19) + [21, 22, 24, 27, 28] + _span(31, 35) + [37, 38]
    + _span(41, 49) + [51] + _span(53, 55) + _span(61, 69) + [71]
    + _span(73, 75) + [77, 79] + _span(81, 89) + _span(91, 99)
)
# Two-digit area codes outside the 67, with a first digit from 2 to 9.
NOT_DDDS = tuple(n for n in range(20, 100) if n not in DDDS)


def all_equal(digits):
    return len(set(digits)) == 1


def cpf_digit(values):
    """One CPF check digit: weights 9, 8, 7, ... from the units digit."""
    total = 0
    weight = 9
    for v in reversed(values):
        total += v * weight
        weight -= 1
    r = total % 11
    return 0 if r == 10 else r


def cpf_check(base9):
    vals = [int(c) for c in base9]
    d1 = cpf_digit(vals)
    d2 = cpf_digit(vals + [d1])
    return "%d%d" % (d1, d2)


def cpf_check_other(base9):
    """The same digits by the other usual statement (weights 10 to 2)."""
    vals = [int(c) for c in base9]
    out = []
    for n in (9, 10):
        ws = list(range(n + 1, 1, -1))
        s = sum(v * w for v, w in zip(vals, ws))
        r = s % 11
        d = 0 if r < 2 else 11 - r
        vals.append(d)
        out.append(d)
    return "%d%d" % tuple(out)


def cpf_valid(s11):
    """True when the 11 digits carry a valid check digit (equal digits too)."""
    if len(s11) != 11 or not s11.isdigit():
        return False
    return cpf_check(s11[:9]) == s11[9:]


W1 = [5, 4, 3, 2] + list(range(9, 1, -1))
W2 = [6] + W1


def cnpj_value(c):
    return ord(c) - 48


def cnpj_check(base12):
    vals = [cnpj_value(c) for c in base12]

    def one(vs, ws):
        r = sum(v * w for v, w in zip(vs, ws)) % 11
        return 0 if r < 2 else 11 - r

    d1 = one(vals, W1)
    d2 = one(vals + [d1], W2)
    return "%d%d" % (d1, d2)


def cnpj_valid(s14):
    """Numeric or alphanumeric: 12 of [0-9A-Z], then two check digits."""
    if len(s14) != 14:
        return False
    head, tail = s14[:12], s14[12:]
    if not tail.isdigit():
        return False
    if any(not (c.isdigit() or "A" <= c <= "Z") for c in head):
        return False
    return cnpj_check(head) == tail


def is_datetime14(s, second_max=59):
    """14 digits that form YYYYMMDDhhmmss, from 1970 to 2099."""
    if len(s) != 14 or not s.isdigit():
        return False
    y, mo, d = int(s[0:4]), int(s[4:6]), int(s[6:8])
    h, mi, se = int(s[8:10]), int(s[10:12]), int(s[12:14])
    if not 1970 <= y <= 2099:
        return False
    try:
        datetime.date(y, mo, d)
    except ValueError:
        return False
    return h <= 23 and mi <= 59 and se <= second_max


def phone_number_ok(number):
    if len(number) == 8:
        return number[0] in "23456"
    if len(number) == 9:
        return number[0] in "6789"
    return False


def phone_ok(ddd, number):
    """A formatted phone that blocks: a valid DDD and a valid first digit."""
    if int(ddd) not in DDDS:
        return False
    if not phone_number_ok(number):
        return False
    return not all_equal(ddd + number)


def bare11_labels(s):
    """The labels of 11 bare digits: cpf, phone, both or neither."""
    labels = set()
    if all_equal(s):
        return labels
    if cpf_valid(s):
        labels.add("cpf")
    if int(s[:2]) in DDDS and s[2] == "9":
        labels.add("phone")
    return labels


def max_digit_run(s):
    best = run = 0
    for c in s:
        if c.isdigit():
            run += 1
            best = max(best, run)
        else:
            run = 0
    return best


CLOSED = True
