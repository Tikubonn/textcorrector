
import sys
import argparse
from textcorrector.text_corrector import TextCorrector
from textcorrector.server import TextCorrectionServer
from . import global_

def main (argv:list[str]|None=None):
  parser = argparse.ArgumentParser()
  parser.add_argument("host", type=str, default=global_.DEFAULT_HOST)
  parser.add_argument("-p", "--port", type=int, default=global_.DEFAULT_PORT)
  parser.add_argument("-c", "--correct-text-file", type=str, default=[], action="append")
  parser.add_argument("-i", "--incorrect-text-file", type=str, default=[], action="append")
  args = parser.parse_args(argv)
  text_corrector = TextCorrector()
  for file in args.correct_text_file:
    text_corrector.learn_correct_tokens_from_file(file)
  for file in args.incorrect_text_file:
    text_corrector.learn_incorrect_tokens_from_file(file)
  address = (args.host, args.port)
  server = TextCorrectionServer(address, text_corrector)
  try:
    server.serve_forever()
  except KeyboardInterrupt:
    pass
