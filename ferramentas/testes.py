# SPDX-License-Identifier: AGPL-3.0-or-later
"""python -I ferramentas/testes.py"""
import importlib.util
import pathlib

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
    words = [["A", "DET", "a", False], ["roupa", "NOUN", "roupa", False], ["seca", "VERB", "secar", False], ["na", "ADP", "na", False],
             ["sala", "NOUN", "sala", False], ["de", "ADP", "de", False], ["aula", "NOUN", "aula", False], ["seca", "ADJ", "seco", False]]
    assert list(p.do_texto(words, cat)) == [("sala de aula", "expressão", [8]), ("roupa", "substantivo", []), ("secar", "verbo", [4]),
                                            ("seco", "adjetivo", [5])]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
