"""The masked value: the type that carries each planted value in the tests (PLAN.md, 2.12; decision 9).

It is not a str, so pytest never uses it as a test's id; its repr and str show only its
kind; it refuses pickle and copy. Its value comes out only through reveal(): search for
".reveal(" to find every place that takes it out.
"""


class MaskedValue:
    def __init__(self, kind, value):
        self.kind = kind
        self._value = value

    def reveal(self):
        return self._value

    def __repr__(self):
        return f"<masked {self.kind}>"

    def __eq__(self, other):
        if not isinstance(other, MaskedValue):
            return NotImplemented
        return (self.kind, self._value) == (other.kind, other._value)

    def __hash__(self):
        return hash((self.kind, self._value))

    def __reduce_ex__(self, protocol):
        raise TypeError("a masked value is never copied nor serialized")
