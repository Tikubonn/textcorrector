
import pytest
from textcorrector.text_corrector import TextCorrector

@pytest.mark.parametrize(
  [
    "correct_tokens",
    "incorrect_tokens",
    "tokens",
    "expect_result",
  ],
  [
    pytest.param(
      [],
      [
        (
          ["a", "b", "c", "d"],
          ["a", "B", "C", "d"],
        )
      ],
      ["a", "b", "c", "d"],
      ["a", "B", "C", "d"]
    ),
    pytest.param(
      [
        ["a", "b", "c", "d"],
      ],
      [
        (
          ["a", "b", "c", "d"],
          ["a", "B", "C", "d"],
        )
      ],
      ["a", "b", "c", "d"],
      ["a", "b", "c", "d"]
    ),
  ]
)
def test_text_corrector_correct_text (
  correct_tokens:list[list[str]],
  incorrect_tokens:list[tuple[list[str], list[str]]],
  tokens:list[str],
  expect_result:list[str]):
  text_corrector = TextCorrector()
  for ts in correct_tokens:
    text_corrector.learn_correct_tokens(ts)
  for ts, alt_ts in incorrect_tokens:
    text_corrector.learn_incorrect_tokens(ts, alt_ts)
  assert text_corrector.correct_tokens(tokens) == expect_result
