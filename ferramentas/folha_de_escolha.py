# SPDX-License-Identifier: AGPL-3.0-or-later
"""Folhas para olhar e propor o pictograma de cada palavra: dez palavras em cada uma, com as frases e até dez imagens.

    python ferramentas/folha_de_escolha.py <conferencia/x.json> <fonte.ttf> <pasta de saída>
"""
import json
import pathlib
import sys

from PIL import Image, ImageDraw, ImageFont

HERE = pathlib.Path(__file__).resolve().parent.parent
ROWS, SHOWN = 10, 10


def main() -> None:
    words = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf8"))["palavras"]
    out = pathlib.Path(sys.argv[3])
    out.mkdir(parents=True, exist_ok=True)
    big, small = ImageFont.truetype(sys.argv[2], 19), ImageFont.truetype(sys.argv[2], 13)
    for start in range(0, len(words), ROWS):
        sheet = Image.new("RGB", (1400, ROWS * 118), "white")
        draw = ImageDraw.Draw(sheet)
        for row, word in enumerate(words[start:start + ROWS]):
            y = row * 118
            draw.line((0, y, 1400, y), fill="black")
            draw.text((4, y + 2), f"{start + row}  {word['palavra']}  ({word['classe']})", font=big, fill="black")
            for k, text in enumerate(word["frases"]):
                draw.text((4, y + 30 + k * 27), text[:62], font=small, fill="#234")
            for k, number in enumerate(word["candidatos"][:SHOWN]):
                picture = Image.open(HERE / "pictogramas" / f"{number}.png").convert("RGBA").resize((92, 92))
                sheet.paste(picture, (400 + k * 100, y + 3), picture)
                draw.text((402 + k * 100, y + 97), str(number), font=small, fill="red")
        sheet.save(out / f"{start:04d}.png")


if __name__ == "__main__":
    main()
