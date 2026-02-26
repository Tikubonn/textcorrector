
from typing import NamedTuple
from .key_type import KeyType

class Key (NamedTuple):

  """...

  Attributes
  ----------
  tokens : tuple[str, ...]
  backward_token : str
  forward_token : str
  """

  tokens:tuple[str, ...]
  backward_token:str
  forward_token:str

  @classmethod
  def from_tokens (cls, tokens:list[str], range_:tuple[int, int], key_type:KeyType) -> "typing.Self":

    """...

    Parameters
    ----------
    tokens : list[str]
      ...
    range_ : tuple[int, int]
      ...
    key_type : KeyType
      ...

    Returns
    -------
    typing.Self
      ...
    """

    range_min, range_max = range_
    if (KeyType.BACKWARD in key_type and 0 < range_min < len(tokens)):
      backward_token = tokens[range_min -1]
    else:
      backward_token = ""
    if (KeyType.FORWARD in key_type and 0 < range_max < len(tokens)):
      forward_token = tokens[range_max]
    else:
      forward_token = ""
    tokens = tuple(tokens[range_min:range_max])
    return Key(
      backward_token=backward_token, 
      forward_token=forward_token,
      tokens=tokens
    )
