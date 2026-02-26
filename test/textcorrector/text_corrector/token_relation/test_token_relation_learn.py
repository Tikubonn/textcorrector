
import pytest
from textcorrector.text_corrector import TokenRelation, KeyType, Key

@pytest.mark.parametrize(
  [
    "replacements",
    "factor",
    "expect_inner_scores",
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
      1.0,
      {
        Key(backward_token="a", tokens=("b", "c"), forward_token="d"): {
          ("B", "C"): {
            "a": 2.0,
            "d": 2.0,
          }
        }
      }
    ),
    pytest.param(
      [
        (
          ["a", "b", "c", "d"], 
          ["a", "B", "C", "d"],
          (1, 3),
          (1, 3),
        ),
        (
          ["a", "b", "c", "d"], 
          ["A", "B", "C", "D"],
          (1, 3),
          (1, 3),
        ),
      ],
      1.0,
      {
        Key(backward_token="a", tokens=("b", "c"), forward_token="d"): {
          ("B", "C"): {
            "a": 3.0,
            "d": 3.0,
            "A": 1.0,
            "D": 1.0,
          }
        }
      }
    ),
    pytest.param(
      [
        (
          ["a", "b", "c", "d", "e", "f"], 
          ["a", "b", "C", "D", "e", "f", "g"],
          (2, 4),
          (2, 4),
        )
      ],
      1.0,
      {
        Key(backward_token="b", tokens=("c", "d"), forward_token="e"): {
          ("C", "D"): {
            "a": 1.0,
            "b": 2.0,
            "e": 2.0,
            "f": 1.0,
            "g": 0.25,
          }
        }
      }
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
      2.0,
      {
        Key(backward_token="a", tokens=("b", "c"), forward_token="d"): {
          ("B", "C"): {
            "a": 4.0,
            "d": 4.0,
          }
        }
      }
    ),
  ]
)
def test_token_relation_learn (
  replacements:list[tuple[list[str], list[str], tuple[int, int], tuple[int, int]]],
  factor:float,
  expect_inner_scores:dict[tuple[Key, tuple[str, ...]], dict[str, float]]):
  token_relation = TokenRelation()
  for tokens, alt_tokens, range_, alt_range in replacements:
    index, _ = range_
    alt_index, _ = alt_range
    alt_min, alt_max = alt_range
    key = Key.from_tokens(tokens, range_, KeyType.BOTH)
    alt = tuple(alt_tokens[alt_min:alt_max])
    token_relation.learn(key, alt, tokens, alt_tokens, index, alt_index, factor)
  assert token_relation.relation_token_scores == expect_inner_scores
