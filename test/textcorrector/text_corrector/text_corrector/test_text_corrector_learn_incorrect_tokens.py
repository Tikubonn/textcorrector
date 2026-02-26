
import pytest
from textcorrector.text_corrector import TextCorrector, Key, KeyType

def test_text_corrector_learn_incorrect_tokens ():
  text_corrector = TextCorrector(KeyType.BOTH)
  text_corrector.learn_incorrect_tokens(["a", "b", "c", "d"], ["a", "B", "C", "d"])
  assert text_corrector.alt_tokens == {
    Key(backward_token="", tokens=("a",), forward_token="b"): {("a",)},
    Key(backward_token="a", tokens=("b", "c"), forward_token="d"): {("B", "C")},
    Key(backward_token="c", tokens=("d",), forward_token=""): {("d",)},
    Key(backward_token="", tokens=("a",), forward_token="B"): {("a",)},
    Key(backward_token="a", tokens=("B",), forward_token="C"): {("B",)},
    Key(backward_token="B", tokens=("C",), forward_token="d"): {("C",)},
    Key(backward_token="C", tokens=("d",), forward_token=""): {("d",)},
  }
