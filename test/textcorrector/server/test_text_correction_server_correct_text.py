
import pytest
import requests

def test_text_correction_server_correct_text (
  test_server:"tuple[tuple[str, int], textcorrector.server.TextCorrectionServer]"):
  server_address, server = test_server
  host, port = server_address
  response = requests.get(
    "http://{:s}:{:d}/correct-text".format(host, port), 
    params={
      "text": "隣のカキはよくキャク食う客だ"
    },
    timeout=(3, 6)
  )
  response.raise_for_status()
  assert response.headers.get("Content-Type", "") == "text/plain; charset=utf-8"
  assert response.text == "隣の客はよく柿食う客だ"

@pytest.mark.parametrize(
  [
    "requests_params",
    "expect_status_code",
  ],
  [
    pytest.param(
      {
        "params": {
          "text": "abc"
        }
      },
      200
    ),
    # pytest.param(
    #   {
    #     "params": {
    #       "text": "" #urllib.parse.parse_qs 関数は空文字列を存在しないパラメータとして解釈します
    #     }
    #   },
    #   200
    # ),
    pytest.param(
      {
        "params": {}
      },
      400
    ),
  ]
)
def test_text_correction_server_correct_text_error (
  test_server:"tuple[tuple[str, int], textcorrector.server.TextCorrectionServer]",
  requests_params:"dict[str, typing.Any]",
  expect_status_code:int):
  server_address, _ = test_server
  host, port = server_address
  response = requests.get(
    "http://{:s}:{:d}/correct-text".format(host, port),
    timeout=(3, 6),
    **requests_params
  )
  assert response.status_code == expect_status_code
