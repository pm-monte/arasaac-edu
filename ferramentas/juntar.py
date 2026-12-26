# SPDX-License-Identifier: AGPL-3.0-or-later
"""Das respostas da página para as tabelas que o jogo usa: dados/palavras.tsv e dados/objetivos.tsv.

    python -I ferramentas/juntar.py <conferencia-....tsv> separoban ciencias
"""
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent.parent
HEAD = "tipo\tchave\tclasse\tresposta\tquem\tdata"


def ler(text: str, pictures: set) -> tuple:
    """(palavras, objetivos): {(chave, classe): (resposta, quem, data)}; a resposta mais nova vale."""
    lines = text.replace("\r", "").rstrip("\n").split("\n")
    if lines[0] != HEAD:
        raise ValueError("linha 1: não é um arquivo da conferência")
    found = {"palavra": {}, "objetivo": {}}
    for number, line in enumerate(lines[1:], 2):
        cells = line.split("\t")
        if len(cells) != 6 or cells[0] not in found or not cells[1] or not cells[3] or not cells[5]:
            raise ValueError(f"linha {number}: faltam partes")
        kind, key, word_class, answer, who, date = cells
        if kind == "palavra" and answer != "-" and answer not in pictures:
            raise ValueError(f"linha {number}: não há o pictograma {answer}")
        if found[kind].get((key, word_class), ("", "", ""))[2] <= date:
            found[kind][key, word_class] = (answer, who, date)
    return found["palavra"], found["objetivo"]


def guardar(path: pathlib.Path, head: str, rows: dict) -> int:
    """Põe `rows` {começo da linha: linha inteira} na tabela, no lugar das de mesmo começo."""
    old = path.read_text(encoding="utf8").splitlines()[1:] if path.exists() else []
    size = len(next(iter(rows)).split("\t")) if rows else 0
    kept = {"\t".join(line.split("\t")[:size]): line for line in old} if size else {}
    if rows:
        path.write_text("\n".join([head, *(line for _, line in sorted({**kept, **rows}.items()))]) + "\n", encoding="utf8", newline="\n")
    return len(rows)


def main() -> None:
    source, game, subject = sys.argv[1:4]
    words, goals = ler(pathlib.Path(source).read_text(encoding="utf8"), {p.stem for p in (HERE / "pictogramas").glob("*.png")})
    a = guardar(HERE / "dados" / "palavras.tsv", "palavra\tclasse\tdisciplina\tpictograma\tquem\tdata",
                {f"{w}\t{c}\t{subject}": f"{w}\t{c}\t{subject}\t{r}\t{who}\t{date}" for (w, c), (r, who, date) in words.items()})
    b = guardar(HERE / "dados" / "objetivos.tsv", "jogo\tobjetivo\tmodo\tpalavras\tquem\tdata",
                {f"{game}\t{g}": "\t".join([game, g, r if r in ("livre", "desligada") else "escondidas", "" if r in ("livre", "desligada") else r, who, date])
                 for (g, _), (r, who, date) in goals.items()})
    print(a, "palavras e", b, "objetivos guardados")


if __name__ == "__main__":
    main()
