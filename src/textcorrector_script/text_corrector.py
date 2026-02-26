
import sys
import argparse
import opensafer
from io import TextIOWrapper
from janome.tokenizer import Tokenizer
from textcorrector.text_corrector import TextCorrector

def main (argv:list[str]|None=None):
  parser = argparse.ArgumentParser()
  parser.add_argument("file", nargs="?", type=str, default="")
  parser.add_argument("-o", "--output-file", type=str, default="")
  parser.add_argument("-c", "--correct-text-file", type=str, default=[], action="append")
  parser.add_argument("-i", "--incorrect-text-file", type=str, default=[], action="append")
  args = parser.parse_args(argv)
  if args.file:
    input_file = opensafer.open_safer(args.file, "r", encoding="utf-8")
  else:
    input_file = TextIOWrapper(sys.stdin.buffer, encoding="utf-8") #force encoding to utf-8.
  if args.output_file:
    output_file = opensafer.open_safer(args.output_file, "w", encoding="utf-8")
  else:
    output_file = TextIOWrapper(sys.stdout.buffer, encoding="utf-8") #force encoding to utf-8.
  text_corrector = TextCorrector()
  for file in args.correct_text_file:
    text_corrector.learn_correct_tokens_from_file(file)
  for file in args.incorrect_text_file:
    text_corrector.learn_incorrect_tokens_from_file(file)
  tokenizer = Tokenizer()
  try:
    with output_file:
      with input_file:
        for line in input_file:
          tokens = [t.surface for t in tokenizer.tokenize(line)]
          corrected_tokens = text_corrector.correct_tokens(tokens)
          print("".join(corrected_tokens), file=output_file)
  except KeyboardInterrupt:
    pass
