
import pytest
import importlib.resources
from pathlib import Path
from textcorrector.text_corrector import TextCorrector, KeyType, Key

_CUR_DIR:Path = importlib.resources.files(__name__)
_TEST_FILE:Path = _CUR_DIR.joinpath("static/incorrect_text.txt")
_EXPECT_INNER_ALT_TOKENS:dict[Key, set[tuple[str, ...]]] = {
  Key(backward_token="", tokens=("隣",), forward_token=""): {("隣",)},
  Key(backward_token="", tokens=("の",), forward_token=""): {("の",)},
  Key(backward_token="", tokens=("客",), forward_token=""): {("客",)},
  Key(backward_token="", tokens=("は",), forward_token=""): {("は",)},
  Key(backward_token="", tokens=("よく",), forward_token=""): {("よく",)},
  Key(backward_token="", tokens=("柿",), forward_token=""): {("柿",)},
  Key(backward_token="", tokens=("食う",), forward_token=""): {("食う",)},
  Key(backward_token="", tokens=("客",), forward_token=""): {("客",)},
  Key(backward_token="", tokens=("だ",), forward_token=""): {("だ",)},
  Key(backward_token="", tokens=("カキ",), forward_token=""): {("客",)},
  Key(backward_token="", tokens=("キャク",), forward_token=""): {("柿",)},
}

@pytest.mark.parametrize(
  [
    "filelike",
    "expect_inner_alt_tokens",
  ],
  [
    pytest.param(
      _TEST_FILE,
      _EXPECT_INNER_ALT_TOKENS
    ),
    pytest.param(
      _TEST_FILE.as_posix(),
      _EXPECT_INNER_ALT_TOKENS
    ),
    pytest.param(
      open(_TEST_FILE, "r", encoding="utf-8"),
      _EXPECT_INNER_ALT_TOKENS
    ),
  ]
)
def test_text_incorrector_learn_correct_tokens_from_file (
  filelike:"io.TextIOBase|pathlib.Path|str",
  expect_inner_alt_tokens:dict[Key, set[tuple[str, ...]]]):
  text_corrector = TextCorrector(key_type=KeyType.NO_SIDE)
  text_corrector.learn_incorrect_tokens_from_file(filelike)
  assert text_corrector.alt_tokens == expect_inner_alt_tokens
