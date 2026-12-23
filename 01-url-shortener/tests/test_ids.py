import random
import pytest
from src.ids import ALPHABET, CodeGenerator, decode, encode


def test_known_values():
    assert encode(0) == "0"
    assert encode(9) == "9"
    assert encode(10) == "A"
    assert encode(61) == "z"
    assert encode(62) == "10"
    assert encode(64) == "12"
    assert encode(125) == "21"
    assert encode(3843) == "zz"


def test_round_trip_small():
    for n in range(20_000):
        assert decode(encode(n)) == n


def test_round_trip_large():
    rng = random.Random(1)
    for _ in range(2_000):
        n = rng.randrange(0, 62**10)
        assert decode(encode(n)) == n


def test_encode_negative_raises():
    with pytest.raises(ValueError):
        encode(-1)


@pytest.mark.parametrize("bad", ["", "ab-c", "a b", "é"])
def test_decode_invalid_raises(bad):
    with pytest.raises(ValueError):
        decode(bad)


def test_generator_codes_are_valid():
    gen = CodeGenerator()
    for _ in range(1_000):
        code = gen.next_code()
        assert code and set(code) <= set(ALPHABET)


def test_generator_one_million_no_collisions():
    gen = CodeGenerator()
    seen = set()
    for _ in range(1_000_000):
        code = gen.next_code()
        assert code not in seen
        seen.add(code)
