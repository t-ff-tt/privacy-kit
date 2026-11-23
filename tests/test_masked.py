"""The masked value (PLAN.md, 2.12; decision 9)."""
import copy
import pickle

import pytest

from canary import plant, seeded


def test_masked_value_never_prints_its_value():
    value = plant(seeded())
    shown = [repr(value), str(value), format(value), f"{value}", f"{value!r}", "%s" % value]
    assert shown == ["<masked canary>"] * 6


def test_masked_value_is_not_a_str():
    assert [kind.__name__ for kind in type(plant(seeded())).__mro__] == ["MaskedValue", "object"]


def test_reveal_is_the_only_way_out():
    rng = seeded()
    value, same, other = plant(rng), plant(seeded()), plant(rng)
    assert value == same and hash(value) == hash(same) and value != other and value != value.reveal()
    assert value.reveal().startswith("KITCANARY-") and len(value.reveal()) == 22


def test_masked_value_refuses_pickle_and_copy():
    value = plant(seeded())
    for attempt in (pickle.dumps, copy.copy, copy.deepcopy):
        with pytest.raises(TypeError, match="never copied"):
            attempt(value)
