
from janome.tokenizer import Tokenizer

_DEFAULT_JANOME_TOKENIZER:Tokenizer = Tokenizer()

def _DEFAULT_TOKENIZE_FUNC (text:str) -> list[str]:
  return [t.surface for t in _DEFAULT_JANOME_TOKENIZER.tokenize(text)]

DEFAULT_TOKENIZE_FUNC:"typing.Callable[[str], list[str]]" = _DEFAULT_TOKENIZE_FUNC
