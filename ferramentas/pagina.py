# SPDX-License-Identifier: AGPL-3.0-or-later
"""A página de conferência, com os dados dentro: abre no navegador sem internet.

    python -I ferramentas/pagina.py conferencia/ciencias_1_5.json "Ciências, 1º ao 5º ano"
"""
import json
import pathlib
import sys


def main() -> None:
    source = pathlib.Path(sys.argv[1])
    data = json.dumps(json.loads(source.read_text(encoding="utf8")), ensure_ascii=False).replace("</", "<\\/")
    page = pathlib.Path(__file__).with_name("pagina.html").read_text(encoding="utf8")
    page = page.replace("@NOME@", source.stem).replace("@TITULO@", sys.argv[2]).replace("@DADOS@", data)
    source.with_suffix(".html").write_text(page, encoding="utf8", newline="\n")


if __name__ == "__main__":
    main()
