# arasaac-edu

Os pictogramas do **ARASAAC**, com as palavras em português do Brasil, para programas educativos sem fins lucrativos que os
baixam depois de instalados.

> Os símbolos pictográficos usados são propriedade do Governo de Aragão e foram criados por Sergio Palao para ARASAAC
> (http://www.arasaac.org), que os distribui sob uma Licença Creative Commons BY-NC-SA.

- `pictogramas/<número>.png`: a imagem de 500 pixels, tal como o ARASAAC a publica, sem mudança. O número é o do ARASAAC.
- `dados/br.json`: o catálogo do ARASAAC em português do Brasil (palavras, classe, sentidos), tal como a API o entrega.
- `dados/formas.tsv`: palavras que a análise lê errado, e como devem ser lidas ("tomada" não é de "tomar").
- `dados/frases.tsv`: frases inteiras, com o pictograma de cada palavra (`palavra=número`; 0: sem imagem). São dos jogos Montando Frases no Desfile, no Cinema e no Museu (neste, uma imagem para a frase inteira); propostas de Claude, por conferir.
- `conferencia/`: uma página para cada disciplina, para conferir o pictograma de cada palavra.
- `ferramentas/`: os programas, AGPL-3.0-or-later. `baixar.py` baixa o que falta, devagar.

## Conferir as palavras

A conferência é para quem trabalha com CAA (professor de AEE, fonoaudiólogo).

1. Abra `conferencia/ciencias_1_5.html` no navegador; não precisa de internet. Escreva o seu nome.
2. Em cada palavra, toque em CERTA, em NENHUMA ou em outra imagem. As respostas ficam guardadas no navegador.
3. GUARDAR ARQUIVO baixa as respostas; ABRIR ARQUIVO as leva a outro computador.
4. `python -I ferramentas/juntar.py <o arquivo> separoban ciencias` as põe em `dados/palavras.tsv` e `dados/objetivos.tsv`.

As propostas são de Claude, que olhou cada imagem; não é especialista em CAA. Uma palavra sem desenho próprio usa o de uma parente
("enorme", o de "grande"), e a página diz qual. Estão em `dados/palavras.tsv`, com `proposta` na coluna `quem`: **ninguém as conferiu ainda**, e o jogo avisa o professor. A resposta de quem confere toma o lugar delas.

**Uso comercial não é permitido.** O que for feito a partir destas imagens leva o mesmo crédito e a mesma licença. O texto da
licença está em `LICENSE`; os termos do ARASAAC, em https://arasaac.org/terms-of-use.

O catálogo marca alguns pictogramas com `sex` ou `violence`: quem os mostra a crianças deve olhar essas marcas.

Este projeto não é do ARASAAC nem do Governo de Aragão.
