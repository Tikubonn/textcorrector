
import pytest
from textcorrector.text_corrector.text_corrector import _gen_key_and_alt_tokens, KeyType, Key

@pytest.mark.parametrize(
  [
    "tokens",
    "alt_tokens",
    "key_type",
    "expect_result",
  ],
  [
    pytest.param(
      ["a", "b", "c", "d"],
      ["a", "B", "C", "d"],
      KeyType.BOTH,
      [
        (0, 0, Key(backward_token="", tokens=("a",), forward_token="b"), ("a",)),
        (1, 1, Key(backward_token="a", tokens=("b", "c"), forward_token="d"), ("B", "C")),
        (3, 3, Key(backward_token="c", tokens=("d",), forward_token=""), ("d",)),
      ]
    ),
    pytest.param(
      ["b", "c", "d"],
      ["a", "B", "C", "d"],
      KeyType.BOTH,
      [
        (0, 0, Key(backward_token="", tokens=("b", "c"), forward_token="d"), ("a", "B", "C")),
        (2, 3, Key(backward_token="c", tokens=("d",), forward_token=""), ("d",)),
      ]
    ),
    pytest.param(
      ["a", "b", "c"],
      ["a", "B", "C", "d"],
      KeyType.BOTH,
      [
        (0, 0, Key(backward_token="", tokens=("a",), forward_token="b"), ("a",)),
        (1, 1, Key(backward_token="a", tokens=("b", "c"), forward_token=""), ("B", "C", "d")),
      ]
    ),
    pytest.param(
      ["a", "b", "c", "d"],
      ["B", "C", "d"],
      KeyType.BOTH,
      [
        (0, 0, Key(backward_token="", tokens=("a", "b", "c"), forward_token="d"), ("B", "C")),
        (3, 2, Key(backward_token="c", tokens=("d",), forward_token=""), ("d",)),
      ]
    ),
    pytest.param(
      ["a", "b", "c", "d"],
      ["a", "B", "C"],
      KeyType.BOTH,
      [
        (0, 0, Key(backward_token="", tokens=("a",), forward_token="b"), ("a",)),
        (1, 1, Key(backward_token="a", tokens=("b", "c", "d"), forward_token=""), ("B", "C")),
      ]
    ),
  ]
)
def test_gen_key_and_alt_tokens (
  tokens:list[str],
  alt_tokens:list[str],
  key_type:KeyType,
  expect_result:list[tuple[int, int, Key, tuple[str, ...]]]):
  result = _gen_key_and_alt_tokens(tokens, alt_tokens, key_type)
  assert result == expect_result
