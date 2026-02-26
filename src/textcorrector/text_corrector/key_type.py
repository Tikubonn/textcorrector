
from enum import Flag, unique, auto

@unique
class KeyType (Flag):

  """...

  Attributes
  ----------
  NO_SIDE : Flag
    ...
  BACKWARD : Flag
    ...
  FORWARD : Flag
    ...
  BOTH : Flag
    ...
  """

  NO_SIDE = 0
  BACKWARD = auto()
  FORWARD = auto()
  BOTH = BACKWARD|FORWARD
