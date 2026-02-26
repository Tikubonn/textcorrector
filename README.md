
# textcorrector

## Overview

![](https://img.shields.io/badge/Python-3.12-blue)
![](https://img.shields.io/badge/License-AGPLv3-blue)

深層学習に頼らない方法による誤字訂正機能を提供します。

精度は低いものの、機能がライブラリ単体で完結しているため、用途を制限されることなくソフトウェアに組み込んで使用することができます。
ただし、訂正で使用する学習データは自身で用意する必要があります。

本ライブラリはデフォルトの形態素解析処理に `janome` を使用していますが、
適切な設定を行うことで、自由な形態素解析ライブラリを使用することができます。

## Usage

基本的には `textcorrector.text_corrector.TextCorrector` クラスを使用します。

こちらの例では学習元の正誤表となる `sample.txt` を作成し、学習後に誤字訂正を行わせています。

```txt
隣のカキはよくキャク食う客だ
隣の客はよく柿食う客だ
```

```py
from janome.tokenizer import Tokenizer
from textcorrector.text_corrector import TextCorrector

tokenizer = Tokenizer()
tokens = [t.surface for t in tokenizer.tokenize("隣のカキはよくキャク食う客だ")]

text_corrector = TextCorrector()
text_corrector.learn_incorrect_tokens_from_file("./sample.txt")
result = text_corrector.correct_tokens(tokens)
print("".join(result)) #隣の客はよく柿食う客だ
```

### Command

`textcorrector` はこれらのコマンドも提供します。

| コマンド | 概要 |
| --- | --- |
| `textcorrector` | コマンドライン経由での誤字訂正機能を提供します。 |
| `textcorrector-server` | 誤字訂正機能を提供する REST API サーバを起動します。 |

## Install

```shell
pip install .
```

### Test

```shell
pytest .
```

### Document

```py
import textcorrector

help(textcorrector)
```

## Donation

<a href="https://buymeacoffee.com/tikubonn" target="_blank"><img src="doc/img/qr-code.png" width="3000px" height="3000px" style="width:150px;height:auto;"></a>

もし本パッケージがお役立ちになりましたら、少額の寄付で支援することができます。<br>
寄付していただいたお金は書籍の購入費用や日々の支払いに使わせていただきます。
ただし、これは寄付の多寡によって継続的な開発やサポートを保証するものではありません。ご留意ください。

If you found this package useful, you can support it with a small donation.
Donations will be used to cover book purchases and daily expenses.
However, please note that this does not guarantee ongoing development or support based on the amount donated.

## License

© 2026 tikubonn

textcorrector licensed under the [AGPLv3](./LICENSE).
