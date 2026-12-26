# SPDX-License-Identifier: AGPL-3.0-or-later
extends SceneTree
## Separa as palavras de cada texto e diz a classe e a forma básica, com o addon `glosa` do jogo. Roda num projeto de Godot que
## tenha `addons/glosa`, já importado:
##   godot --headless --path <projeto> --script <este arquivo> -- <textos.json: uma lista> <saída.json>


func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var look := GlosaConsulta.new()
	var tell := GlosaClassificador.new(look)
	var out := {}
	for text: String in JSON.parse_string(FileAccess.get_file_as_string(args[0])):
		var words: Array = tell.tell(look.whole(GlosaLimpeza.ready(text)))
		var rules := GlosaRegras.new(look)
		rules._words = words
		rules._said.assign(words.map(func(w: Dictionary) -> String: return w["text"]))
		for i in words.size():
			rules._basic(i)
			rules._command(i)
		for i in words.size():
			rules._one(i)
		out[text] = range(words.size()).map(func(i: int) -> Array: return [words[i]["text"], words[i]["tag"], rules._said[i], bool(words[i]["ent"])])
	FileAccess.open(args[1], FileAccess.WRITE).store_string(JSON.stringify(out))
	print("ok ", out.size())
	quit()
