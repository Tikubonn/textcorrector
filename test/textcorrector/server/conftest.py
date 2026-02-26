
import time
import pytest
import importlib.resources
from threading import Thread
from textcorrector.server import TextCorrectionServer
from textcorrector.text_corrector import TextCorrector

_CUR_DIR:"pathlib.Path" = importlib.resources.files(__name__)
_CORRECT_TEXT_FILE:"pathlib.Path" = _CUR_DIR.joinpath("static/correct_text.txt")
_INCORRECT_TEXT_FILE:"pathlib.Path" = _CUR_DIR.joinpath("static/incorrect_text.txt")
_SERVER_ADDRESS:tuple[str, int] = ("127.0.0.1", 8080)
_SLEEP_SECONDS_BEFORE_LISTEN = 3

@pytest.fixture
def test_server () -> "typing.Generator[tuple[tuple[str, int], textcorrector.server.TextCorrectionServer], None, None]":
  time.sleep(_SLEEP_SECONDS_BEFORE_LISTEN)
  text_corrector = TextCorrector()
  text_corrector.learn_correct_tokens_from_file(_CORRECT_TEXT_FILE)
  text_corrector.learn_incorrect_tokens_from_file(_INCORRECT_TEXT_FILE)
  server = TextCorrectionServer(_SERVER_ADDRESS, text_corrector)
  thread = Thread(target=server.serve_forever)
  thread.start()
  yield _SERVER_ADDRESS, server
  server.shutdown()
  server.server_close()
  thread.join()
