
import pytest
import requests

@pytest.mark.parametrize(
  [
    "requests_method",
    "requests_url_format",
    "requests_params",
    "expect_status_code"
  ],
  [
    pytest.param(
      "GET",
      "http://{:s}:{:d}/",
      {},
      404
    ),
    pytest.param(
      "GET",
      "http://{:s}:{:d}/not-found",
      {},
      404
    ),
    pytest.param(
      "GET",
      "http://{:s}:{:d}/correct-text",
      {},
      400
    ),
    pytest.param(
      "POST",
      "http://{:s}:{:d}/",
      {},
      404
    ),
    pytest.param(
      "POST",
      "http://{:s}:{:d}/not-found",
      {},
      404
    ),
    pytest.param(
      "POST",
      "http://{:s}:{:d}/learn-correct-text",
      {},
      400
    ),
    pytest.param(
      "POST",
      "http://{:s}:{:d}/learn-incorrect-text",
      {},
      400
    ),
  ]
)
def test_text_correction_server_error (
  test_server:"tuple[tuple[str, int], textcorrector.server.TextCorrectionServer]",
  requests_method:str,
  requests_url_format:str,
  requests_params:"dict[str, typing.Any]",
  expect_status_code:int):
  server_address, _ = test_server
  host, port = server_address
  response = requests.request(
    requests_method,
    requests_url_format.format(host, port),
    timeout=(3, 6),
    **requests_params
  )
  assert response.status_code == expect_status_code
