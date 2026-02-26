
import pytest
from textcorrector.text_corrector.text_corrector import _same

@pytest.mark.parametrize(
  [
    "tokens",
    "alt_tokens",
    "expect_indexes_list",
  ],
  [
    pytest.param(
      ["a", "b", "c", "d"],
      ["a", "B", "C", "d"],
      [(0, 0), (3, 3)]
    ),
    pytest.param(
      ["b", "c", "d"],
      ["a", "B", "C", "d"],
      [(2, 3)]
    ),
    pytest.param(
      ["a", "b", "c"],
      ["a", "B", "C", "d"],
      [(0, 0)]
    ),
    pytest.param(
      ["b", "c"],
      ["a", "B", "C", "d"],
      []
    ),
    pytest.param(
      ['隣', 'の', 'カキ', 'は', 'よく', 'キャク', '食う', '客', 'だ'],
      ['隣', 'の', '客', 'は', 'よく', '柿', '食う', '客', 'だ'],
      [(0, 0), (1, 1), (3, 3), (4, 4), (6, 6), (7, 7), (8, 8)]
    ),
  ]
)
def test_same (
  tokens:list[str], 
  alt_tokens:list[str], 
  expect_indexes_list:list[tuple[int, int]]):
  assert _same(tokens, alt_tokens) == expect_indexes_list
