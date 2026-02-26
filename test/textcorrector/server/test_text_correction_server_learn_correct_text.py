
import pytest
import requests

def test_text_correction_server_learn_correct_text (test_server:"tuple[tuple[str, int], textcorrector.server.TextCorrectionServer]"):
  server_address, _ = test_server
  host, port = server_address

  #...

  response = requests.post(
    "http://{:s}:{:d}/learn-incorrect-text".format(host, port), 
    json={
      "incorrect_text": "総裁特化ヘビーボーガンかっこいいよね",
      "correct_text": "相殺特化ヘビィボウガンかっこいいよね",
    },
    timeout=(3, 6)
  )
  response.raise_for_status()
  assert response.headers.get("Content-Type", "") == "text/plain; charset=utf-8"
  assert response.text == ""

  #...

  response2 = requests.post(
    "http://{:s}:{:d}/learn-correct-text".format(host, port), 
    json={
      "text": "総裁特化ヘビーボーガンかっこいいよね",
    },
    timeout=(3, 6)
  )
  response2.raise_for_status()
  assert response2.headers.get("Content-Type", "") == "text/plain; charset=utf-8"
  assert response2.text == ""

  #...

  response3 = requests.get(
    "http://{:s}:{:d}/correct-text".format(host, port),
    params={
      "text": "総裁特化ヘビーボーガンかっこいいよね"
    },
    timeout=(3, 6)
  )
  response3.raise_for_status()
  assert response3.headers.get("Content-Type", "") == "text/plain; charset=utf-8"
  assert response3.text == "総裁特化ヘビーボーガンかっこいいよね"

@pytest.mark.parametrize(
  [
    "requests_params",
    "expect_status_code",
  ],
  [
    pytest.param(
      {
        "json": {
          "text": "abc"
        }
      },
      200
    ),
    pytest.param(
      {
        "json": {
          "text": "" 
        }
      },
      200
    ),
    pytest.param(
      {
        "json": {}
      },
      400
    ),
    pytest.param(
      {
        "headers": {
          "Content-Type": "application/json; charset=utf-8"
        },
        "data": b""
      },
      400
    ),
    pytest.param(
      {},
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
  response = requests.post(
    "http://{:s}:{:d}/learn-correct-text".format(host, port),
    timeout=(3, 6),
    **requests_params
  )
  assert response.status_code == expect_status_code
