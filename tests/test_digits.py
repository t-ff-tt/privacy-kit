"""The check digits and the facts of PLAN.md, 2.2, by the generators' own code (P1; decision 14).

Each known answer is the expectation's, summed by hand there (K1 to K7): the base and its
two digits are written apart, never the whole number.
"""
from evaluation import digits


def test_cpf_known_answers():
    assert [digits.cpf_digits(base) for base in ("123456789", "987654321", "111444777")] == ["09", "00", "35"]


def test_cnpj_known_answers():
    bases = ("112223330001", "000000010003", "000000020001", "12ABC34501DE")
    assert [digits.cnpj_digits(base) for base in bases] == ["81", "06", "80", "35"]


def test_ddds_are_the_67_of_the_plan():
    plan = [*range(11, 20), 21, 22, 24, 27, 28, *range(31, 36), 37, 38, *range(41, 50), 51, *range(53, 56),
            *range(61, 70), 71, *range(73, 76), 77, 79, *range(81, 90), *range(91, 100)]
    valid = [number for number in range(100) if digits.ddd_valid(f"{number:02d}") is True]
    assert valid == plan and len(valid) == 67


def test_phone_first_digits():
    eight = [digits.phone_valid("11", first + "1234567") for first in "1234567"]
    nine = [digits.phone_valid("11", first + "12345678") for first in "56789"]
    assert eight == [False, True, True, True, True, True, False]
    assert nine == [False, True, True, True, True]
    assert [digits.phone_valid("20", "9" + "12345678"), digits.phone_valid("99", "9" * 9)] == [False, False]


def test_datetime_shape():
    shapes = [("2026", "1123", "040506"), ("2026", "1323", "040506"), ("2024", "0230", "120000"),
              ("2024", "1123", "240000"), ("1969", "1231", "235959"), ("1970", "0101", "000000"),
              ("2099", "1231", "235959"), ("2100", "0101", "000000")]
    assert [digits.is_datetime("".join(parts)) for parts in shapes] == [True, False, False, False, False, True, True, False]


def test_is_cpf_and_is_cnpj_refuse():
    right = [digits.is_cpf("123456789" + "09"), digits.is_cnpj("112223330001" + "81"), digits.is_cnpj("12ABC34501DE" + "35")]
    wrong = [digits.is_cpf("123456789" + "08"), digits.is_cnpj("112223330001" + "82"), digits.is_cnpj("12ABC34501DE" + "36")]
    equal = [digits.is_cpf("1" * 11), digits.is_cnpj("0" * 14)]
    shape = [digits.is_cnpj("12abc34501DE" + "35"), digits.is_cnpj("12ABC34501DE" + "3A")]
    assert right == [True, True, True] and wrong + equal + shape == [False] * 7
    assert [digits.equal("7" * 11), digits.equal("7" * 10 + "8"), digits.equal("0" * 14)] == [True, False, True]


def test_phone_shaped_needs_a_ddd_and_nine():
    shaped = [digits.phone_shaped(ddd + third + "12345678") for ddd, third in (("11", "9"), ("20", "9"), ("11", "8"))]
    assert shaped + [digits.phone_shaped("9" * 11)] == [True, False, False, False]


def test_edge_free():
    k7 = "12ABC34501DE" + "35"
    texts = ["dale a" + "1" * 11 + " miro", "dale " + "2" * 14 + " miro", "dale " + "3" * 12 + " miro",
             "XY" + k7 + "Z", "XY" + "12ABC34501DE" + "36" + "Z", "dale miro"]
    assert [digits.edge_free(text) for text in texts] == [False, False, True, False, True, True]
