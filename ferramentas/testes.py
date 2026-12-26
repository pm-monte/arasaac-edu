# SPDX-License-Identifier: AGPL-3.0-or-later
"""python -I ferramentas/testes.py"""
import importlib.util
import json
import pathlib
import tempfile

HERE = pathlib.Path(__file__).resolve().parent


def module(name):
    spec = importlib.util.spec_from_file_location(name, HERE / f"{name}.py")
    made = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(made)
    return made


def entry(number, kind, word, plural="", **more):
    return {"_id": number, "keywords": [{"keyword": word, "plural": plural, "type": kind}], **more}


def test_palavras():
    p = module("palavras")
    cat = p.catalogo([entry(1, 4, "leve"), entry(2, 3, "levar"), entry(3, 2, "pão", "pães"), entry(4, 3, "secar"), entry(5, 4, "seco"),
                      entry(6, 2, "arma", violence=True), entry(7, 3, "levar", aac=True), entry(8, 2, "sala de aula")])
    assert p.candidatos("levar", "Leve", "verbo", cat) == [7, 2], "o verbo, e o de CAA primeiro"
    assert p.candidatos("leve", "leve", "adjetivo", cat) == [1]
    assert "arma" not in cat
    assert p.candidatos("pães", "pães", "substantivo", cat) == [3], "o plural acha o singular"
    cat2 = p.catalogo([entry(1, 2, "plásticos"), entry(2, 4, "limpo")])
    assert p.candidatos("plástico", "plástico", "substantivo", cat2) == [1] and p.candidatos("limpa", "limpa", "adjetivo", cat2) == [2]
    cat3 = p.catalogo([entry(1, 2, "tigre"), entry(2, 4, "molhado"), entry(3, 2, "molhado"), entry(4, 3, "tomar"), entry(5, 2, "tomada")])
    assert p.acertada("tigre", "verbo", "tigre", cat3, {}) == ("tigre", "substantivo", [1])
    assert p.acertada("tigre", "adjetivo", "tigrar", cat3, {}) == ("tigre", "substantivo", [1]), "vale a palavra escrita"
    assert p.acertada("molhado", "verbo", "molhado", cat3, {}) == ("molhado", "adjetivo", [2])
    assert p.acertada("molhada", "verbo", "molhada", cat3, {}) == ("molhado", "adjetivo", [2])
    assert p.acertada("tomada", "verbo", "tomar", cat3, {}) == ("tomar", "verbo", [4])
    assert p.acertada("tomada", "verbo", "tomar", cat3, p.formas()) == ("tomada", "substantivo", [5])
    words = [["A", "DET", "a", False], ["roupa", "NOUN", "roupa", False], ["seca", "VERB", "secar", False], ["na", "ADP", "na", False],
             ["sala", "NOUN", "sala", False], ["de", "ADP", "de", False], ["aula", "NOUN", "aula", False], ["seca", "ADJ", "seco", False]]
    assert list(p.do_texto(words, cat, {("roupa", "substantivo"): ("-", "-")})) == [("sala de aula", "expressão", [8]), ("-", "-", []), ("secar", "verbo", [4]),
                                            ("seco", "adjetivo", [5])]


def test_juntar():
    j = module("juntar")
    line = "palavra\t%s\t%s\t%s\tJosé\t2026-12-%s\n"
    good = j.HEAD + "\n" + line % ("seca", "verbo", "4", "26") + line % ("seca", "adjetivo", "5", "26") + line % ("água", "substantivo", "5", "26")
    good += line % ("água", "substantivo", "-", "27") + line % ("água", "substantivo", "4", "25") + "objetivo\tEF01\t\tlivre\tJosé\t2026-12-26\n"
    words, goals = j.ler(good, {"4", "5"})
    assert len(words) == 3 and words["água", "substantivo"][0] == "-", "a resposta mais nova vale"
    assert goals == {("EF01", ""): ("livre", "José", "2026-12-26")}
    for bad, number in ((line % ("sol", "substantivo", "9", "26"), "linha 8"), ("palavra\tsol\tsubs", "linha 8")):
        try:
            j.ler(good + bad, {"4", "5"})
        except ValueError as error:
            assert number in str(error), error
        else:
            raise AssertionError("aceitou um arquivo ruim")
    with tempfile.TemporaryDirectory() as folder:
        table = pathlib.Path(folder, "t.tsv")
        j.guardar(table, "h", {"a\tx": "a\tx\t1", "b\tx": "b\tx\t1"})
        j.guardar(table, "h", {"b\tx": "b\tx\t2", "c\ty": "c\ty\t3"})
        assert table.read_text(encoding="utf8") == "h\na\tx\t1\nb\tx\t2\nc\ty\t3\n"


def test_propostas():
    j = module("juntar")
    data = {"palavras": [{"palavra": "sol", "classe": "substantivo", "proposta": 4, "porque": ""},
                         {"palavra": "luz", "classe": "substantivo", "proposta": 5, "porque": "Dúvida: mostra lâmpada"},
                         {"palavra": "ter", "classe": "verbo", "proposta": 0, "porque": "Não ajuda"}],
            "objetivos": [{"objetivo": "EF01", "suspeitas": ["som", "luz"]}, {"objetivo": "EF02", "suspeitas": []}]}
    words, goals = j.propostas(data, "2026-12-26")
    assert words == {("sol", "substantivo"): ("4", "proposta", "2026-12-26")}, "só as sem dúvida"
    assert goals == {("EF01", ""): ("som,luz", "proposta", "2026-12-26"), ("EF02", ""): ("livre", "proposta", "2026-12-26")}
    with tempfile.TemporaryDirectory() as folder:
        table = pathlib.Path(folder, "t.tsv")
        j.guardar(table, "h", {"sol\tx": "sol\tx\t-\tAna\t2026-12-20"})
        j.guardar(table, "h", {"sol\tx": "sol\tx\t4\tproposta\t2026-12-26", "mar\tx": "mar\tx\t5\tproposta\t2026-12-26"})
        assert "sol\tx\t-\tAna" in table.read_text(encoding="utf8"), "a proposta não passa por cima de quem conferiu"
        j.guardar(table, "h", {"mar\tx": "mar\tx\t-\tAna\t2026-12-27"})
        assert "proposta" not in table.read_text(encoding="utf8"), "quem conferiu vale mais que a proposta"


def test_conferencias():
    """Cada palavra tem uma proposta possível ou o motivo de não ter, e a página leva os mesmos dados."""
    for path in (HERE.parent / "conferencia").glob("*.json"):
        data = json.loads(path.read_text(encoding="utf8"))
        for word in data["palavras"]:
            assert word["proposta"] in word["candidatos"] if word["proposta"] else word["porque"], (path.name, word["palavra"])
        page = path.with_suffix(".html").read_text(encoding="utf8")
        assert json.dumps(data, ensure_ascii=False).replace("</", "<\\/") in page, f"{path.name}: a página é antiga"


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
