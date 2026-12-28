# arasaac-edu

Os 13.947 pictogramas do [ARASAAC](https://arasaac.org), mais uma tabela com **um pictograma para cada palavra** de textos escolares
em português do Brasil.

## O problema que isto resolve

Pictogramas são desenhos simples, usados por quem ainda não lê ou não fala. O ARASAAC tem um catálogo enorme, mas um programa
que troca palavras por desenhos esbarra logo em perguntas que o catálogo não responde:

- "banco" tem nove desenhos: o de sentar ou o de dinheiro?
- "enorme" não tem desenho. Serve o de "grande"?
- "a colher serve para tomar sopa": sem cuidado, o programa mostra alguém colhendo frutas.

Alguém precisa olhar e escolher. Este repositório guarda essas escolhas em arquivos de texto, para que ninguém tenha de fazê-las
de novo.

## Quando não usar a tabela

"Água" tem vários desenhos: uma torneira aberta, uma garrafa com um copo. **Eles não são repetidos, e nenhum é "o certo".** Quem se
comunica por pictogramas escolhe o que combina com o que está pensando: a água da torneira não é a água da garrafa.

- **A pessoa está se expressando** (uma prancha de comunicação, por exemplo): não use a tabela. Mostre todos os desenhos da palavra
  e deixe a pessoa escolher o dela. Eles estão em `dados/br.json`: são todos os pictogramas que têm a palavra em `keywords`.
- **A pessoa está lendo um texto que outra escreveu** (a instrução de um jogo, por exemplo): o programa precisa mostrar algum desenho
  sem perguntar. É para isso que a tabela serve. O desenho dela é um ponto de partida, tirado das frases de onde a palavra veio.
  Se puder, deixe a pessoa trocá-lo pelo que reconhece melhor.

## Usar no seu programa

**Só as imagens:** `pictogramas/2349.png` é o pictograma de número 2349 do ARASAAC, em 500 pixels.

**A imagem de uma palavra:** procure em `dados/palavras.tsv`, um texto com colunas separadas por tabulação:

| palavra | classe | disciplina | pictograma | quem | data |
|---|---|---|---|---|---|
| abelha | substantivo | ciencias | 2239 | proposta | 2026-12-26 |

- `palavra`: na forma do dicionário. Para "comeu", procure "comer".
- `classe`: `substantivo`, `verbo`, `adjetivo`, `advérbio`, `expressão` ou `palavrinha` (como "sem" e "nem").
- `disciplina`: onde a escolha vale, porque o sentido muda com o assunto. Vazia, vale para todas.
- `pictograma`: o número da imagem. `-` quer dizer "olhamos, e nenhuma serve": mostre só a palavra escrita.
- `quem`: quem conferiu. **`proposta` quer dizer que ninguém conferiu ainda.**

Por enquanto há só palavras de Ciências do 1º ao 5º ano.

**Um pacote pequeno**, com as tabelas e só as imagens que elas usam, em 300 pixels: baixe
[pictogramas.zip](https://github.com/pm-monte/arasaac-edu/releases/latest/download/pictogramas.zip). É ele que os jogos
escolares deste projeto baixam. Nele, `palavras.tsv` tem uma coluna a mais, `outros`: os pictogramas do mesmo sentido, para quem lê
pôr no lugar do da tabela o que reconhece melhor. Um programa os acha pelo código de sentido que o ARASAAC dá a cada pictograma
(`synsets`, em `dados/br.json`); ninguém os conferiu.

## Melhorar as escolhas

As escolhas de hoje são **propostas feitas por uma inteligência artificial** (Claude), que olhou cada imagem. Nenhum especialista
em comunicação alternativa as conferiu. Corrigir é bem-vindo.

**Uma correção só existe quando entra em `dados/` por um commit.** Por isso esta parte é para quem programa. Se você conhece
pictogramas mas não programa, faça junto com alguém que cuide dos passos de `git`.

### Poucas palavras

1. Faça um fork e um clone (uns 300 MB).
2. Em `dados/palavras.tsv`, troque o número da coluna `pictograma`, ponha o seu nome em `quem` e a data em `data`. Para achar o
   número certo, procure em [arasaac.org](https://arasaac.org/pictograms/search).
3. Faça o commit e abra um pull request.

### Muitas palavras

Há uma página que mostra as palavras uma a uma, com frases de exemplo e as imagens possíveis. Você clica na que
diz o mesmo que aquelas frases, e um programa grava tudo na tabela. É preciso ter Python 3.12.

1. Faça um fork e um clone.
2. Abra `conferencia/ciencias_1_5.html` no navegador, a partir do clone: ela usa as imagens da pasta ao lado.
3. Escreva o seu nome no fim da página: ele vai para a coluna `quem`.
4. Em cada palavra, clique em **CERTA**, em **NENHUMA** ou em outra imagem. Não precisa fazer as 1.480: o que você não responder
   continua como está. O navegador lembra onde você parou.
5. Clique em **GUARDAR ARQUIVO**. Ele baixa `conferencia-ciencias_1_5.tsv`. **Até aqui, nada foi gravado no repositório.**
6. Grave as respostas nas tabelas, com o caminho do arquivo que você baixou:

   ```
   python ferramentas/juntar.py CAMINHO/conferencia-ciencias_1_5.tsv separoban ciencias
   ```

   `separoban` é o jogo de onde vieram as frases, e `ciencias`, a disciplina.
7. Veja o que mudou com `git diff dados/`, faça o commit de `dados/` e abra um pull request.

A sua resposta toma o lugar da proposta da máquina, e uma proposta nova nunca passa por cima dela. Para continuar em outro
computador, leve o arquivo do passo 5 e use **ABRIR ARQUIVO** na página.

No fim da página há 18 atividades dos jogos. Nelas a pergunta é outra: a imagem de quais palavras entregaria a resposta ao aluno?

## O que há em cada pasta

| Onde | O quê |
|---|---|
| `pictogramas/` | as imagens, sem mudança; o nome é o número do ARASAAC |
| `dados/palavras.tsv` | a imagem de cada palavra (explicada acima) |
| `dados/frases.tsv` | frases inteiras já resolvidas: `gato=7114` é a palavra e a sua imagem; `O=0`, uma palavra sem imagem |
| `dados/formas.tsv` | palavras que um analisador automático lê errado: "tomada" não vem de "tomar" |
| `dados/objetivos.tsv` | em cada atividade dos jogos, as palavras cuja imagem entregaria a resposta |
| `dados/br.json` | o catálogo do ARASAAC em português do Brasil, como o site deles o entrega |
| `conferencia/` | a página de conferir e os dados dela |
| `ferramentas/` | os programas em Python |
| `rascunhos/` | telas dos jogos que usam as imagens |

Os programas que você pode querer rodar, além do `juntar.py`:

- `python ferramentas/baixar.py` traz do ARASAAC as imagens do catálogo que faltarem aqui.
- `python ferramentas/empacotar.py` faz o `pictogramas.zip` em `pacote/`. Precisa de Pillow (`pip install pillow`).
- `python ferramentas/testes.py` confere os programas e a página. Também precisa de Pillow.

Os outros (`palavras.py`, `separar_palavras.gd`, `folha_de_escolha.py`, `pagina.py`) montam uma página de conferência nova a partir dos
textos dos jogos. Dependem do projeto dos jogos, que não está aqui.

## Licença

Os pictogramas e as tabelas são [CC BY-NC-SA 4.0](LICENSE): **uso comercial não é permitido**, e o que você fizer com eles leva o
mesmo crédito e a mesma licença. Os programas de `ferramentas/` são AGPL-3.0-or-later.

O crédito que o ARASAAC [pede](https://arasaac.org/terms-of-use), e que deve acompanhar as imagens:

> Os símbolos pictográficos usados são propriedade do Governo de Aragão e foram criados por Sergio Palao para ARASAAC
> (http://www.arasaac.org), que os distribui sob uma Licença Creative Commons BY-NC-SA.

O catálogo tem alguns pictogramas de sexo e de violência, marcados com `sex` e `violence` em `dados/br.json`. Olhe essas marcas antes
de mostrar as imagens a crianças.

Este projeto não é do ARASAAC nem do Governo de Aragão.
