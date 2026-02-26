
import pytest
from textcorrector.text_corrector import TokenRelation, KeyType, Key

@pytest.mark.parametrize(
  [
    "replacements",
    "replacement",
    "dup_factor",
    "expect_score",
  ],
  [
    pytest.param(
      [
        (
          ["a", "b", "c", "d"], 
          ["a", "B", "C", "d"],
          (1, 3),
          (1, 3),
        )
      ],
      (
        ["a", "b", "c", "d"], 
        ["a", "B", "C", "d"],
        (1, 3),
        (1, 3),
      ),
      0.5,
      0.75 # a(2.0 => 1.0) + (2.0) = 3.0, 3.0 / 4.0 = 0.75
    ),
    pytest.param(
      [
        (
          ["a", "b", "c", "d"], 
          ["a", "B", "C", "d"],
          (1, 3),
          (1, 3),
        )
      ],
      (
        ["a", "b", "c", "d"], 
        ["a", "B", "C", "d"],
        (1, 3),
        (1, 3),
      ),
      1.0,
      1.0 # a(2.0) + (2.0) = 4.0, 4.0 / 4.0 = 1.0
    ),
    pytest.param(
      [
        (
          ["a", "b", "c", "d"], 
          ["a", "B", "C", "d"],
          (1, 3),
          (1, 3),
        )
      ],
      (
        ["A", "b", "c", "D"], 
        ["A", "B", "C", "D"],
        (1, 3),
        (1, 3),
      ),
      0.5,
      0.0
    )
  ]
)
def test_token_relation_calc_score (
  replacements:list[tuple[list[str], list[str], tuple[int, int], tuple[int, int]]],
  replacement:tuple[list[str], list[str], tuple[int, int], tuple[int, int]],
  dup_factor:float,
  expect_score:float):
  token_relation = TokenRelation()
  for tokens, alt_tokens, range_, alt_range in replacements:
    index, _ = range_
    alt_index, _ = alt_range
    alt_min, alt_max = alt_range
    key = Key.from_tokens(tokens, range_, KeyType.BOTH)
    alt = tuple(alt_tokens[alt_min:alt_max])
    token_relation.learn(key, alt, tokens, alt_tokens, index, alt_index)
  tokens, alt_tokens, range_, alt_range = replacement
  index, _ = range_
  alt_min, alt_max = alt_range
  key = Key.from_tokens(tokens, range_, KeyType.BOTH)
  alt = tuple(alt_tokens[alt_min:alt_max])
  assert token_relation.calc_score(key, alt, tokens, index, dup_factor) == expect_score
