
import pytest
from textcorrector.text_corrector import TextCorrector, Key, KeyType

def test_text_corrector_learn_correct_tokens ():
  text_corrector = TextCorrector(KeyType.BOTH)
  text_corrector.learn_correct_tokens(["a", "b", "c", "d"])
  assert text_corrector.alt_tokens == {
    Key(backward_token="", tokens=("a",), forward_token="b"): {("a",)},
    Key(backward_token="a", tokens=("b",), forward_token="c"): {("b",)},
    Key(backward_token="b", tokens=("c",), forward_token="d"): {("c",)},
    Key(backward_token="c", tokens=("d",), forward_token=""): {("d",)},
  }
