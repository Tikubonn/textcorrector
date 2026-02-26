
import logging
import itertools
from io import TextIOBase
from janome.tokenizer import Tokenizer
from pathlib import Path
from textcorrector import global_
from .key import Key
from .key_type import KeyType
from .token_relation import TokenRelation

LOGGER:logging.Logger = logging.getLogger(__name__)

def _same (btokens:list[str], atokens:list[str]) -> list[tuple[int, int]]:

  """2つの文字列リストから共通部分を抽出します。

  Parameters
  ----------
  btokens : list[str]
    比較対象にする文字列リストの1つです。
  atokens : list[str]
    比較対象にする文字列リストの1つです。

  Returns
  -------
  list[tuple[int, int]]
    2つの文字列リストの共通部分のインデックスをそれぞれ組にしたリストです。
  """

  result = []
  bindex = 0
  aindex = 0
  while bindex < len(btokens) and aindex < len(atokens):
    btoken = btokens[bindex]
    for aindex2 in range(aindex, len(atokens)):
      atoken = atokens[aindex2]
      if atoken == btoken:

        LOGGER.debug("Similar token was detected: {:s}".format(repr(atoken)))

        result.append((bindex, aindex2))
        bindex += 1
        aindex = aindex2 +1
        break
    else:
      bindex += 1
  return result

def _diff (btokens:list[str], atokens:list[str]) -> list[int]:

  """2つの文字列リストから共通・差分部分を抽出します。

  Parameters
  ----------
  btokens : list[str]
    比較対象にする文字列リストの1つです。
  atokens : list[str]
    比較対象にする文字列リストの1つです。

  Returns
  -------
  list[int]
    8の倍数の長さをもつ添え字のリストが返されます。
    リストの内容はそれぞれ `[btokens の差分開始位置, atokens の差分開始位置, btokens の差分終了位置, atokens の差分終了位置, btokens の共通開始位置, atokens の共通開始位置, btokens の共通終了位置, atokens の共通終了位置]` の繰り返しになっています。
  """

  LOGGER.debug("Diff: {:s} -> {:s}".format(repr(btokens), repr(atokens)))

  #btokens, atokens の共通部分を抽出する。

  similar_indexes_list = _same(btokens, atokens)

  #抽出された共通部分 similar_indexes_list に含まれない範囲は変更部分である。
  #そして共通部分のそれぞれの変化量は +1 に制限されているため、それを超過する変化量があれば、その範囲は変更部分であるといえる。

  result = []
  bindex = 0
  aindex = 0
  for i, (bi, ai) in enumerate(similar_indexes_list):
    if (0 < bi or 0 < ai) if i == 0 else (bindex < bi or aindex < ai):

      LOGGER.debug("Different token was detected: {:s} -> {:s}".format(
        repr(btokens[bindex:bi]), 
        repr(atokens[aindex:ai]))
      )

      result.extend((
        (bindex, aindex),
        (bi, ai),
        (bindex, bindex),
        (bindex, bindex),
      ))
    result.extend((
      (bi, ai),
      (bi, ai),
      (bi, ai),
      (bi +1, ai +1),
    ))
    bindex = bi +1
    aindex = ai +1
  if bindex < len(btokens) or aindex < len(atokens):

    LOGGER.debug("Different token was detected: {:s} -> {:s}".format(
      repr(btokens[bindex:len(btokens)]), 
      repr(atokens[aindex:len(atokens)]))
    )

    result.extend((
      (bindex, aindex),
      (len(btokens), len(atokens)),
      (bindex, aindex),
      (bindex, aindex),
    ))
  return result

def _gen_key_and_alt_tokens (btokens:list[str], atokens:list[str], key_type:KeyType) -> list[tuple[int, int, Key, tuple[str, ...]]]:

  """2つの文字列リストから置換操作に必要となる情報を抽出します。

  Parameters
  ----------
  btokens : list[str]
    比較対象にする文字列リストの1つです。
  atokens : list[str]
    比較対象にする文字列リストの1つです。
  key_type : KeyType
    textcorrector.text_corrector.key.Key の要件を指定する列挙型です。

  Returns
  -------
  list[tuple[int, int, textcorrector.text_corrector.key.Key, tuple[str, ...]]]
    置換操作に必要となる情報です。
    これらは置換元の添え字・置換先の添え字・textcorrector.text_corrector.key.Key オブジェクト・置換先文字列リストです。
  """

  result = []
  indexes_list = _diff(btokens, atokens)
  for diff_indexes, diff_indexes_to, same_indexes, same_indexes_to in itertools.batched(indexes_list, 4):
    diff_bindex, diff_aindex = diff_indexes
    diff_bindex_to, diff_aindex_to = diff_indexes_to
    if diff_bindex < diff_bindex_to:
      key = Key.from_tokens(btokens, (diff_bindex, diff_bindex_to), key_type)
      result.append((
        diff_bindex, 
        diff_aindex, 
        key, 
        tuple(atokens[diff_aindex:diff_aindex_to]),
      ))
    same_bindex, same_aindex = same_indexes
    same_bindex_to, same_aindex_to = same_indexes_to
    if same_bindex < same_bindex_to:
      key = Key.from_tokens(btokens, (same_bindex, same_bindex_to), key_type)
      result.append((
        same_bindex, 
        same_aindex, 
        key, 
        tuple(atokens[same_aindex:same_aindex_to]),
      ))
  return result

class TextCorrector:

  """複数単語単位での校正機能を提供します。
  """

  def __init__ (self, key_type:KeyType=KeyType.BOTH):

    """インスタンスの初期化を行います。

    Parameters
    ----------
    key_type : KeyType
      本オブジェクトにより作成される Key オブジェクトの要件を指定します。
      未指定ならば KeyType.BOTH が指定されます。
    """

    self.key_type = key_type
    self.alt_tokens = {}
    self.token_relation = TokenRelation()

  def learn_correct_tokens (self, tokens:list[str]):

    """単体の文章を学習させます。

    Notes
    -----
    これは誤りのない文章を学習させることで誤変換を減らす目的で使用することができます。

    Parameters
    ----------
    tokens : list[str]
      学習元となる文章を表す文字列リストです。
    """

    LOGGER.debug("Learn correct tokens: {:s}".format(repr(tokens))) #log.

    for index in range(0, len(tokens)):
      key = Key.from_tokens(tokens, (index, index +1), self.key_type)
      self.alt_tokens.setdefault(key, set())
      self.alt_tokens[key].add(key.tokens)
      self.token_relation.learn(key, key.tokens, tokens, tokens, index, index, factor=2.0)

  def learn_incorrect_tokens (self, tokens:list[str], alt_tokens:list[str]):

    """正誤表となる2つの文章を学習させます。

    Parameters
    ----------
    tokens : list[str]
      学習元となる誤りを含んだ文字列リストです。
    alt_tokens : list[str]
      学習元となる修正された文字列リストです。
    """

    LOGGER.debug("Learn incorrect tokens: {:s} -> {:s}".format(repr(tokens), repr(alt_tokens))) #log.

    for index, alt_index, key, alt in _gen_key_and_alt_tokens(tokens, alt_tokens, self.key_type):
      self.alt_tokens.setdefault(key, set())
      self.alt_tokens[key].add(alt)
      self.token_relation.learn(key, alt, tokens, alt_tokens, index, alt_index, factor=1.0)
    self.learn_correct_tokens(alt_tokens)

  def correct_tokens (self, tokens:list[str]) -> list[str]:

    """これまでの学習内容に基づいて文章の修正を行います。

    Parameters
    ----------
    tokens : list[str]
      修正を行う文字列リストです。

    Returns
    -------
    list[str]
      修正後の文字列リストです。
    """

    LOGGER.debug("Correct tokens: {:s}".format(repr(tokens))) #log.

    ts = [""] + tokens + [""]
    max_key_len = max((len(key.tokens) for key in self.alt_tokens.keys()), default=0)
    index = 0
    while index < len(ts):
      candidates = []
      for len_ in range(max_key_len, 0, -1):
        key = Key.from_tokens(ts, (index, index + len_), self.key_type)
        candidates.extend(((key, alt, self.token_relation.calc_score(key, alt, tokens, index)) for alt in self.alt_tokens.get(key, ())))
      candidates.sort(key=lambda kas: (kas[2], len(kas[1])), reverse=True)

      LOGGER.debug("Alternation candidates: {:s}".format(repr(candidates))) #log.

      if candidates:
        key, alt, _ = candidates[0]
        ts = ts[:index] + list(alt) + ts[index + len(key.tokens):]
        index += len(alt)
      else:
        index += 1

    LOGGER.debug("Text correction was completed: {:s}".format(repr(ts))) #log.

    return [t for t in ts if t]

  def learn_correct_tokens_from_file (self, file:TextIOBase|Path|str, tokenize_func:"typing.Callable[[str], list[str]]|None"=None):

    """指定されたテキストファイルから文章を学習させます。
    
    Notes
    -----
    テキストファイルの内容は1行ずつ読み込まれ `learn_correct_tokens` メソッドにより学習が行われます。

    Parameters
    ----------
    file : TextIOBase|Path|str
      学習元となるテキストファイルです。
      file-like オブジェクト・パス・パス文字列のいずれかを指定することができます。
    tokenize_func : typing.Callable[[str], list[str]]|None
      文章から文字列リストへ変換する操作を行う関数です。
      未指定ならば `textcorrector.global_.DEFAULT_TOKENIZE_FUNC` が指定されます。
    """

    if not tokenize_func:
      tokenize_func = global_.DEFAULT_TOKENIZE_FUNC
    if isinstance(file, TextIOBase):
      
      LOGGER.info("Load correct tokens from stream.") #log.

      for line in file:
        ln = line.strip()
        if ln:
          tokens = tokenize_func(ln)
        self.learn_correct_tokens(tokens)

    elif isinstance(file, (Path, str)):

      LOGGER.info("Load correct tokens from file: {:s}".format(Path(file).as_posix())) #log.

      with open(file, "r", encoding="utf-8") as f:
        self.learn_correct_tokens_from_file(f, tokenize_func)
    else:
      raise ValueError(file) #tmp.

  def learn_incorrect_tokens_from_file (self, file:TextIOBase|Path|str, tokenize_func:"typing.Callable[[str], list[str]]|None"=None):

    """指定されたテキストファイルから文章を学習させます。
    
    Notes
    -----
    テキストファイルの内容は2行ずつ読み込まれ `learn_incorrect_tokens` メソッドにより学習が行われます。
    奇数行が誤り文章、偶数行が修正後文章として学習されます。

    Parameters
    ----------
    file : TextIOBase|Path|str
      学習元となるテキストファイルです。
      file-like オブジェクト・パス・パス文字列のいずれかを指定することができます。
    tokenize_func : typing.Callable[[str], list[str]]|None
      文章から文字列リストへ変換する操作を行う関数です。
      未指定ならば `textcorrector.global_.DEFAULT_TOKENIZE_FUNC` が指定されます。
    """

    if not tokenize_func:
      tokenize_func = global_.DEFAULT_TOKENIZE_FUNC
    if isinstance(file, TextIOBase):

      LOGGER.info("Load incorrect tokens from stream.") #log.

      for iandc in itertools.batched(file.readlines(), 2):
        if len(iandc) == 2:
          ln, ln_to = map(str.strip, iandc)
          if ln and ln_to:
            tokens = tokenize_func(ln)
            alt_tokens = tokenize_func(ln_to)
            self.learn_incorrect_tokens(tokens, alt_tokens)

    elif isinstance(file, (Path, str)):

      LOGGER.info("Load incorrect tokens from file: {:s}".format(Path(file).as_posix())) #log.

      with open(file, "r", encoding="utf-8") as f:
        self.learn_incorrect_tokens_from_file(f, tokenize_func)
    else:
      raise ValueError(file) #tmp.
