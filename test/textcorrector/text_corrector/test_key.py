
import pytest
from textcorrector.text_corrector import Key, KeyType

@pytest.mark.parametrize(
  [
    "tokens",
    "range_",
    "key_type",
    "expect_result",
  ],
  [
    pytest.param(
      ["a", "b", "c", "d"],
      (1, 3),
      KeyType.NO_SIDE,
      Key(
        backward_token="",
        tokens=("b", "c"),
        forward_token=""
      )
    ),
    pytest.param(
      ["a", "b", "c", "d"],
      (1, 3),
      KeyType.BACKWARD,
      Key(
        backward_token="a",
        tokens=("b", "c"),
        forward_token=""
      )
    ),
    pytest.param(
      ["a", "b", "c", "d"],
      (1, 3),
      KeyType.FORWARD,
      Key(
        backward_token="",
        tokens=("b", "c"),
        forward_token="d"
      )
    ),
    pytest.param(
      ["a", "b", "c", "d"],
      (1, 3),
      KeyType.BOTH,
      Key(
        backward_token="a",
        tokens=("b", "c"),
        forward_token="d"
      )
    ),
  ]
)
def test_key_from_tokens (
  tokens:list[str],
  range_:tuple[int, int],
  key_type:KeyType,
  expect_result:Key):
  key = Key.from_tokens(tokens, range_, key_type)
  assert key == expect_result
