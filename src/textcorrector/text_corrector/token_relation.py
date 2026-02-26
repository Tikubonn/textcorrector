
import itertools

class TokenRelation:

  """任意の置換操作の妥当性を計算する機能を提供します。
  """

  def __init__ (self):

    """インスタンスの初期化を行います。
    """

    self.relation_token_scores = {}

  def learn (
    self,
    key:"textcorrector.text_corrector.key.Key",
    alt:tuple[str, ...],
    tokens:list[str, ...],
    alt_tokens:list[str, ...],
    index:int,
    alt_index:int,
    factor:float=1.0):

    """指定された置換情報から妥当性の計算のための情報を学習します。

    Parameters
    ----------
    key : textcorrector.text_corrector.key.Key
      置換先を想起させるために使用されるオブジェクトです。
    alt : tuple[str, ...]
      置換先となる部分的な文字列リストです。
    tokens : list[str, ...]
      置換元となる文字列リストの全体です。
    alt_tokens : list[str, ...]
      置換先となる文字列リストの全体です。
    index : int
      置換元文字列リストの置換位置を表す整数です。
    alt_index : int
      置換先文字列リストの参照位置を表す整数です。
    """

    for i, token in itertools.chain(
      enumerate(tokens[:index][::-1]),
      enumerate(tokens[index + len(key.tokens):]),
      enumerate(alt_tokens[:alt_index][::-1]),
      enumerate(alt_tokens[alt_index + len(alt):])):
      score = (1.0 / 2.0 ** i) * factor
      self.relation_token_scores.setdefault(key, {})
      self.relation_token_scores[key].setdefault(alt, {})
      self.relation_token_scores[key][alt].setdefault(token, 0.0)
      self.relation_token_scores[key][alt][token] += score

  def calc_score (
    self, 
    key:tuple[str, tuple[str, ...], str], 
    alt:tuple[str, ...], 
    tokens:list[str],
    index:int,
    dup_factor:float=0.5) -> float:

    """これまでの学習内容を基に指定された置換操作の妥当性を計算します。

    Parameters
    ----------
    key : tuple[str, tuple[str, ...], str]
      置換先を想起させるために使用されるオブジェクトです。
    alt : tuple[str, ...]
      置換先となる部分的な文字列リストです。
    tokens : list[str]
      置換元となる文字列リストの全体です。
    index : int
      置換元文字列リストの置換位置を表す整数です。

    Returns
    -------
    float
      置換の妥当性を浮動小数点数で表した数値です。
      この値は上限を持たず、数値の大きさに比例して妥当性も高くなります。
    """

    scores = self.relation_token_scores.get(key, {}).get(alt, {})
    scores = scores.copy()
    for token in tokens[:index]: #重複単語の出現を抑制するための処理
      scores.setdefault(token, 0.0)
      scores[token] *= dup_factor
    key_sum = sum((
      sum(alt_scores.values(), 0.0) for alt_scores in self.relation_token_scores.get(key, {}).values()), 
      0.0
    )
    if 0.0 < key_sum:
      return sum((scores.get(token, 0.0) / key_sum for token in tokens), 0.0)
    else:
      return 0.0
