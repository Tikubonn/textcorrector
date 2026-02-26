
import json
import urllib.parse
import traceback
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from janome.tokenizer import Tokenizer
from . import global_

class TextCorrectionServer (ThreadingHTTPServer):

  """誤字修正機能を提供する RESTful API サーバです。

  Notes
  -----
  API の詳細に関しては `textcorrector.server._ServerHandler` を参照ください。
  """

  def __init__ (
    self, 
    address:tuple[str, int], 
    text_corrector:"textcorrector.text_corrector.TextCorrector", 
    tokenize_func:"typing.Callable[[str], list[str]]|None"=None):

    """インスタンスの初期化を行います。

    Parameters
    ----------
    address : tuple[str, int]
      サーバの待ち受けアドレスです。
      これはサーバのホスト名もしくはIPアドレスとポート番号の組を指定します。
    text_corrector : textcorrector.text_corrector.TextCorrector
      適切な設定が行われた `textcorrector.text_corrector.TextCorrector` オブジェクトです。
    tokenize_func : typing.Callable[[str], list[str]]|None
      文章から文字列リストへ変換する操作を行う関数です。
      未指定ならば `textcorrector.global_.DEFAULT_TOKENIZE_FUNC` が指定されます。
    """

    self.text_corrector = text_corrector
    if tokenize_func:
      self.tokenize_func = tokenize_func
    else:
      self.tokenize_func = global_.DEFAULT_TOKENIZE_FUNC
    super().__init__(address, _ServerHandler)

class _ServerHandler (BaseHTTPRequestHandler):

  """TextCorrectionServer の実機能を提供します。

  Notes
  -----
  提供される API のエンドポイントは次のとおりです。

  | Path | Method | Content-Type | Data | 概要 |
  | --- | --- | --- | --- | --- |
  | `/correct-text?text=修正する文章` | GET | | | 文章の誤字修正を行います |
  | `/learn-correct-text` | POST | application/json | `{"text": "学習する文章"}` | 1つの文章を学習します。 |
  | `/learn-incorrect-text` | POST | application/json | `{"incorrect-text": "誤り文章", "correct-text": "修正後文章"}` | 正誤表となる1対の文章を学習します。 |
  """

  #GET end points.

  def _do_GET_correct_text (self, queries:dict[str, list[str]]):

    #load and check query params.

    texts = queries.get("text", [])
    if len(texts) == 1:
      text, = texts
    else:
      self.send_error(400)
      self.end_headers()
      return

    #main 

    try:
      tokens = self.server.tokenize_func(text)
      corrected_tokens = self.server.text_corrector.correct_tokens(tokens)
      corrected_text = "".join(corrected_tokens)
      corrected_data = corrected_text.encode("utf-8")
    except:
      traceback.print_exc()
      self.send_error(500)
      self.end_headers()
      return
    self.send_response(200)
    self.send_header("Content-Type", "text/plain; charset=utf-8")
    self.send_header("Content-Length", "{:d}".format(len(corrected_data)))
    self.end_headers()
    self.wfile.write(corrected_data)

  def do_GET (self):
    parsed_url = urllib.parse.urlparse(self.path)
    match parsed_url.path:
      case "/correct-text":
        queries = urllib.parse.parse_qs(parsed_url.query)
        self._do_GET_correct_text(queries)
      case _:
        self.send_error(404)
        self.end_headers()

  #POST end points.

  def _do_POST_learn_correct_text (self):

    #load body as JSON.

    if not self.headers.get("Content-Type", "").startswith("application/json"):
      self.send_error(400)
      self.end_headers()
      return
    content_len_str = self.headers.get("Content-Length", "")
    if not content_len_str:
      self.send_error(400)
      self.end_headers()
      return
    content_len = int(content_len_str)
    content = self.rfile.read(content_len)
    try:
      data = json.loads(content)
    except:
      traceback.print_exc()
      self.send_error(400)
      self.end_headers()
      return

    #load and check request params.

    text = data.get("text", None)
    if text is None:
      self.send_error(400)
      self.end_headers()
      return

    #main

    try:
      tokens = self.server.tokenize_func(text)
      self.server.text_corrector.learn_correct_tokens(tokens)
    except:
      traceback.print_exc()
      self.send_error(500)
      self.end_headers()
      return
    self.send_response(200)
    self.send_header("Content-Type", "text/plain; charset=utf-8")
    self.end_headers()

  def _do_POST_learn_incorrect_text (self):

    #load body as JSON.

    if not self.headers.get("Content-Type", "").startswith("application/json"):
      self.send_error(400)
      self.end_headers()
      return
    content_len_str = self.headers.get("Content-Length", "")
    if not content_len_str:
      self.send_error(400)
      self.end_headers()
      return
    content_len = int(content_len_str)
    content = self.rfile.read(content_len)
    try:
      data = json.loads(content)
    except:
      traceback.print_exc()
      self.send_error(400)
      self.end_headers()
      return

    #load and check request params.

    incorrect_text = data.get("incorrect_text", None)
    if incorrect_text is None:
      self.send_error(400)
      self.end_headers()
      return
    correct_text = data.get("correct_text", None)
    if correct_text is None:
      self.send_error(400)
      self.end_headers()
      return

    #main

    try:
      tokens = self.server.tokenize_func(incorrect_text)
      tokens_to = self.server.tokenize_func(correct_text)
      self.server.text_corrector.learn_incorrect_tokens(tokens, tokens_to)
    except:
      traceback.print_exc()
      self.send_error(500)
      self.end_headers()
      return
    self.send_response(200)
    self.send_header("Content-Type", "text/plain; charset=utf-8")
    self.end_headers()

  def do_POST (self):
    parsed_url = urllib.parse.urlparse(self.path)
    match parsed_url.path:
      case "/learn-correct-text":
        self._do_POST_learn_correct_text()
      case "/learn-incorrect-text":
        self._do_POST_learn_incorrect_text()
      case _:
        self.send_error(404)
        self.end_headers()
