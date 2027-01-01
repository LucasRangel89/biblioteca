# Biblioteca do Lucas

Um catálogo só para as duas bibliotecas — a **estante física** e a **biblioteca virtual** (os livros digitais) — e um
painel que mostra as duas juntas ou separadas.

- **Catálogo Mestre** (`catalogo/Biblioteca_Lucas_Catalogo_Mestre.md`): a fonte única. 2.614 linhas — o que tenho e o
  que foi recomendado.
- **Painel**: no ar em <https://lucasrangel89.github.io/biblioteca/>. É um único arquivo HTML
  (`Biblioteca_Lucas_Dashboard.html`), que também abre direto no navegador, sem internet e sem servidor.
- **Roteiro** (`ROTEIRO.md`): o que já foi feito, o que vem pela frente e o que depende de você, em linguagem simples.
- **Guia de pendências** (`PENDENCIAS.md`): só o que depende do dono, por ordem de impacto — cada item abre com a
pergunta, em linguagem corrente, com as respostas prontas e o esforço que dá.
- **Amostragem dos digitais** (`catalogo/AMOSTRAGEM.md`): as 40 linhas sorteadas que o dono usa para medir o erro da
classificação dos 1.910 digitais (gerado por `python tools/amostragem.py`).

| | Livros e quadrinhos |
| --- | ---: |
| Só na estante física | 75 |
| Na estante **e** na biblioteca virtual | 25 |
| Só na biblioteca virtual | 2.024 |
| Recomendações (ainda não tenho) | 490 |
| **Total no catálogo** | **2.614** |

Estante física: 97 volumes. No catálogo são 100 linhas em papel, porque três textos de Lovecraft que estavam entre as
recomendações (*O Chamado de Cthulhu*, *Nas Montanhas da Loucura*, *A Sombra sobre Innsmouth*) estão dentro de um
desses volumes: levam `#tenho-fisico`, e a ficha de cada um diz que não é um volume à parte.

Biblioteca virtual: 2.049 obras — 1.805 livros e 244 quadrinhos — em 2.382 arquivos e 104 pastas de séries de
quadrinhos.

## Como um livro é marcado

No catálogo, a posse é um marcador na linha do livro:

| Marcador | Significa |
| --- | --- |
| `#tenho-fisico` | está na estante, ou dentro de um volume que está nela (antes era `#ja-tenho`) |
| `#tenho-digital` | está na biblioteca virtual |
| os dois | tenho em papel e em arquivo |
| nenhum | é uma recomendação |

- **Seção 0** — a estante física.
- **Seções 1 a 16** — as recomendações, por eixo. As que já tenho em arquivo ganharam `#tenho-digital` e, no painel,
  aparecem no acervo.
- **Seção 17** — o resto da biblioteca virtual, livros e quadrinhos, separado nos mesmos 16 eixos. Esta seção é
  **gerada** a partir do inventário: para mudar título, autor, eixo ou marcadores de uma linha, mude o inventário
  (ver "Corrigir um livro digital"). Postos à mão na linha, só `#lido` e `#top` são preservados.

**Quadrinhos** levam `#HQ`. Uma série é **uma linha só**, sejam quantas forem as edições guardadas. A adaptação de um
livro tem linha própria — *1984 (em quadrinhos)* — e não marca o livro original como `#tenho-digital`.

Além da posse, cada linha leva a **classificação** do livro. A legenda completa está no começo do catálogo.

| Marcadores | Dizem |
| --- | --- |
| `#F` `#NF` `#HQ` `#poesia` `#antologia` | o tipo |
| `#d1` `#d2` `#d3` | a dificuldade: leve, média, exigente |
| `#e1` `#e2` `#e3` | a extensão: até ~250 páginas, de ~250 a ~500, acima de 500 (ou série) |
| `#filosofia`, `#horror`, `#BR`, `#classico`… | temas, gêneros, época e origem |
| `#q-…` `#clima-…` `#papel-…` `#ponte-…` `#cenario-…` | as **camadas**: a pergunta central do livro, o clima da leitura, o papel dele na biblioteca, as áreas que ele cruza e o cenário (só nas seções 0 a 16) |
| `#trilha-…` | o livro faz parte de uma **trilha de leitura** (`catalogo/trilhas.md`) |
| `#top` `#lido` | prioridade sua; já lido |
| `#verificar` `#sem-pt` | pendências: dados a conferir; sem edição em português confirmada |

Todo livro tem tipo, dificuldade e extensão. Os da biblioteca virtual foram classificados na **vistoria** de
10/11/2026 (`catalogo/VISTORIA.md`): a dificuldade e a extensão deles são **estimativas** feitas a partir do título,
do autor e do tipo de obra — nenhum arquivo foi aberto.

## Estrutura

| Caminho | O que é |
| --- | --- |
| `Biblioteca_Lucas_Dashboard.html` | O painel pronto (gerado; não edite à mão). É este arquivo que vai para o site |
| `.github/workflows/publicar-site.yml` | Confere a geração e os testes rápidos, depois publica o painel como site a cada mudança em `main` (ver "O site") |
| `.github/workflows/verificar.yml` | CI rápido de PR e ramos de trabalho: geração em dia, sintaxe JS e testes sem navegador |
| `.github/workflows/buscar-capas.yml` | Procura as capas dos livros na Open Library, Apple Books e Google Books (tudo gratuito; ISBN conferido tem prioridade) e grava `catalogo/capas.tsv`. Só roda quando pedido, pela aba Actions (ver "As capas") |
| `ROTEIRO.md` | As etapas de desenvolvimento e as pendências de cada uma |
| `PENDENCIAS.md` | O guia do dono: tudo o que espera uma decisão ou uma conferida dele, por ordem de impacto, com esforço e lugar |
| `catalogo/AMOSTRAGEM.md` | A amostragem de 40 livros digitais para conferir a classificação (gerada; não edite à mão) |
| `tools/amostragem.py` | Gera `catalogo/AMOSTRAGEM.md` — `--gravar` escreve, `--semente` sorteia outras 40 |
| `catalogo/ANALISE-E-PLANO.md` | Análise independente do projeto, comparação com a especificação enviada e ordem proposta para os próximos PRs |
| `catalogo/Biblioteca_Lucas_Catalogo_Mestre.md` | O Catálogo Mestre |
| `catalogo/renomeados.tsv` | O nome antigo de cada linha da estante ou das recomendações que teve título ou autor corrigido (ver "Corrigir o título ou o autor…") |
| `catalogo/capas.tsv` | A capa de cada livro: o número da imagem na Open Library, o endereço da imagem na Apple Books ou no Google Books, ou vazio quando não foi achada (ver "As capas") |
| `catalogo/isbns.tsv` | Opcional e começa vazio: ISBN conferido no exemplar, com título, autor e fonte da conferência. A busca automática nunca inventa nem aproveita ISBN de outra edição (ver "As capas") |
| `catalogo/trilhas.md` | Trilhas de leitura: nome, marcador, descrição e livros; fonte dos marcadores gerados (ver "Trilhas de leitura") |
| `catalogo/ANALISE-DOS-FILTROS.md` | Análise e meta-análise dos filtros e da categorização, de 11/11/2026: o que cada filtro alcança, quanto confiar em cada dado, o que foi corrigido e o que fica proposto (as propostas 1 a 3 já foram feitas; as notas **[depois]** dizem o que mudou). Os números saem de `tools/analisar_marcadores.py` |
| `catalogo/VISTORIA.md` | Relatório da vistoria dos marcadores de 10/11/2026: o que foi conferido, o que mudou e as dúvidas que ficaram. É um retrato daquela data; não é refeito pelas ferramentas |
| `catalogo/antes-da-vistoria.tsv` | A classificação que 289 linhas tinham antes da vistoria. O painel precisa dela para atualizar os livros de quem já tinha anotações (ver "Quando a classificação muda no catálogo"). **Não apague nem refaça** |
| `catalogo/sinopses.tsv` | As sinopses da ficha e o registro das buscas: uma linha por livro pesquisado, com título, autor, sinopse, fonte e data. Linha sem sinopse é pendência, com o motivo na coluna `fonte` (ver "Sinopses") |
| `biblioteca-virtual/listagens/*.txte` | A lista de arquivos de cada pasta da biblioteca virtual (uma listagem por pasta) |
| `biblioteca-virtual/inventario.tsv` | Uma linha por arquivo (e por subpasta de série de quadrinhos), com título, autor, eixo, gênero e marcadores **revisados** — é aqui que se corrige um livro digital |
| `biblioteca-virtual/RESUMO.md` | Relatório da última importação: o que entrou, o que falta conferir e o que ficou de fora (gerado) |
| `biblioteca-virtual/Biblioteca virtual.md` | A listagem original, como foi enviada (só para consulta; os acentos estão corrompidos) |
| `src/` | Fontes do painel: `index.html`, `styles.css`, `js/00-util.js` … `70-app.js`; `catalog.json`, `capas.json`, `capas-fontes.json`, `trilhas.json`, `antes.json` e `sinopses.json` (gerados) |
| `src/letras/` | As letras dos temas (seis famílias de fontes livres, em dez arquivos WOFF2), com a licença de cada uma e um `LEIAME.md`. Vão dentro do painel (ver "Os temas") |
| `tools/atualizar.py` | Faz tudo de uma vez: importa a biblioteca virtual, converte o catálogo e monta o painel |
| `tools/importar_digital.py` | Listagens + inventário → Catálogo Mestre (seção 17 e `#tenho-digital`) e `RESUMO.md` |
| `tools/gerar_listagens.py` | Pastas reais da biblioteca virtual → `biblioteca-virtual/listagens/*.txte`, no formato do importador. Desce nas subpastas de uma pasta de livro, tem prévia (`--conferir`), não apaga listagem de pasta ausente e não mexe no catálogo/inventário/painel |
| `Gerar listagens.bat` | Atalho de Windows para o gerador único: pede a pasta raiz, mostra a prévia e pergunta antes de gravar |
| `tools/build_catalog.py` | Catálogo Mestre + inventário → `src/catalog.json`; `catalogo/capas.tsv` → `src/capas.json` e `src/capas-fontes.json`; `catalogo/trilhas.md` → `src/trilhas.json`; `catalogo/antes-da-vistoria.tsv` → `src/antes.json`; `catalogo/sinopses.tsv` → `src/sinopses.json` (usa `parse_catalog.py`, `eixos.py` e `capas.py`). O que não bate sai como `AVISO:` |
| `tools/build.py` | `src/` → `Biblioteca_Lucas_Dashboard.html`, com os dados e as letras dos temas (`src/letras`) dentro; confere que não sobrou referência externa |
| `tools/capas.py` | Busca gratuita das capas na Open Library, Apple Books e Google Books → `catalogo/capas.tsv`; ISBN conferido (`catalogo/isbns.tsv`) tem prioridade. Também escolhe à mão (`--candidatos`), roda o piloto só de leitura do Internet Archive (`--piloto`) e faz a auditoria (`--auditar`). No GitHub, quem o roda é o serviço "Buscar capas", que abre um PR |
| `tools/auditar_capas.py` | O retrato das capas e a fila de revisão → `catalogo/capas-revisao.md`. Não precisa de internet (a não ser com `--rede N`) e não mexe no `capas.tsv` |
| `catalogo/capas-revisao.md` | Auditoria das capas: quantos têm capa por parte da biblioteca, eixo, tipo e origem, e a lista do que merece um olhar, com o motivo (gerado) |
| `tools/analisar_marcadores.py` | Mede os filtros e a categorização (alcance de cada grupo, marcadores raros e amplos, pastas × eixos…). Só mostra; não grava nada |
| `tools/qa/` | Testes automatizados |
| `referencias/` | Material guardado só como referência: um painel de inspiração, um protótipo abandonado e `catalogo-v3-enviado-2026-11-10.md`, a "versão 3" do catálogo, de onde vieram as camadas e as trilhas. Nada ativo lê esse diretório; a fronteira e a decisão de guarda estão em `referencias/LEIAME.md` |

## Dia a dia

Só precisa de Python 3; nenhuma biblioteca extra. Os comandos funcionam de qualquer pasta.

```bash
python tools/atualizar.py              # importa, converte e monta o painel
python tools/atualizar.py --conferir   # só mostra o que a importação mudaria; não grava nada
```

Rodar de novo sem ter mudado nada não altera nenhum arquivo.

### Entraram livros novos na biblioteca virtual

1. **Gere as listagens de uma vez.** No Windows, dê dois cliques em `Gerar listagens.bat`, na pasta do repositório.
   Digite o caminho da pasta raiz da biblioteca virtual (ex.: `D:\Biblioteca`) e aperte Enter. Responda se quer incluir
   também a subpasta de mangás dentro de `HQs`, se existir; leia a prévia e só então responda `S` para gravar. Ele
   cria/atualiza `biblioteca-virtual/listagens/*.txte`, uma por pasta, e não mexe no catálogo, no inventário nem no painel.
   Pasta que não foi encontrada tem a listagem mantida; pasta vazia não apaga listagem antiga sem confirmação explícita.
   Em pasta de **livro**, ele desce nas subpastas: o arquivo de dentro entra com o caminho (`analitica/Livro.epub`), e a
   prévia diz quantos vieram de subpasta (`gravaria: psicologia.txte (23 em subpastas)`). `--sem-subpastas` volta a
   listar só o primeiro nível. Em pasta de quadrinho nada mudou: a subpasta continua sendo a série, contada pelo nome.
   Sem o `.bat`, o mesmo caminho é: `python tools/gerar_listagens.py --origem "D:\Biblioteca" --conferir` e, depois de
   conferir, o mesmo comando sem `--conferir`. Para outra pasta aninhada: `--incluir "HQs/Mangás=Mangás"`.
2. Envie a pasta `biblioteca-virtual/listagens` para o GitHub (**Add file → Upload files**) ou peça para atualizar a
   biblioteca virtual com ela.
3. `python tools/atualizar.py`.
4. Cada arquivo novo entra no inventário com a observação `novo`, e título e autor **deduzidos do nome do arquivo**.
   Abra `biblioteca-virtual/inventario.tsv`, confira essas linhas (título, autor, `eixo` de 2 a 16, `genero` F, NF ou
   poesia), preencha `marcadores` (temas, dificuldade e extensão: `filosofia etica d2 e1`), apague o `novo` e rode de
   novo. Enquanto `marcadores` estiver vazia, a linha do catálogo leva só o marcador padrão da pasta, e a obra aparece
   no `RESUMO.md`, em "Sem dificuldade nem extensão".
5. Arquivo que sumiu da listagem recebe `ausente`: a linha fica no inventário e o livro sai do catálogo.

### Mudou um arquivo de pasta

Arrumar as pastas — pôr livros dentro de uma subpasta da própria estante, ou mover um arquivo para outra estante — não
custa nada conferido, desde que a arrumação seja refeita na ordem de sempre: `Gerar listagens.bat`, `python tools/atualizar.py`.

- **A linha do inventário acompanha o arquivo.** O nome é o mesmo, então o importador remaneja a linha: só a coluna
  `pasta` muda (`poesia` → `poesia/No arquivo`), e título, autor, eixo, gênero, marcadores e a ligação com a linha do
  catálogo ficam como estavam. Nada é reescrito por palpite: se dois arquivos do inventário têm o mesmo nome e nenhum
  deles está na listagem, ele não escolhe um — o arquivo entra como `novo` e as duas linhas antigas ficam `ausentes`.
- **Onde ele conta:** o `RESUMO.md` ganha a seção "Arquivos que mudaram de pasta" (só na execução em que mudaram), e a
  tela mostra `· 4 mudaram de pasta` com cada um dos nomes.
- **O painel não perde as anotações por causa disso**: `reconciliar` religa primeiro pela linha do catálogo e depois por
  título+autor, que não dependem de pasta. Uma pasta por vez, lendo o resumo no fim de cada vez, é como se faz.
- **Renomear é outra coisa**: o nome do arquivo é o que liga o livro ao mapa de capas (`src/digitais.json`); renomeado,
  ele sai do mapa até a próxima geração.

### Entraram quadrinhos novos

O caminho é o mesmo: listagem nova da pasta, `python tools/atualizar.py`. O que muda nas pastas de quadrinhos (`HQs`,
`novashqs`, `novasHQSS` e qualquer listagem com "hq", "mangá", "quadrinho" ou "gibi" no nome):

- **Cada subpasta é uma série** e vira uma linha do inventário, com `formato` = `pasta`. A listagem só traz o nome
  da subpasta: o catálogo sabe que a série existe, não quantas edições há lá dentro.
- **Edição nova de uma série que já está no inventário entra sozinha na série**, sem nada a revisar: o nome da série é
  tirado do nome do arquivo, sem o grupo que digitalizou, o ano e o número da edição (`Coda #08 [Grupo].cbr` → *Coda*).
  Só vale nome igual: `Batman - Ano Um` não entra na série *Batman*.
- **Série nova** entra com `tipo` = `hq`, a observação `novo` e sem eixo; no catálogo, fica em "17.0 A classificar"
  até a linha ser revisada. Se a mesma série tem arquivos soltos e uma subpasta, dê às linhas o mesmo título e o mesmo
  autor: é isso que as junta numa obra só.
- **Livro em prosa guardado numa pasta de quadrinhos** (um romance, um livro de arte): troque o `tipo` para `livro`
  e o `genero` para F ou NF.
- **Adaptação de um livro:** ponha "(em quadrinhos)" no título. Mesmo sem isso, um quadrinho nunca se liga a uma linha
  do catálogo que não tenha `#HQ`.
- **Subpasta que é outra pasta, com listagem própria:** `novas`, dentro de `novashqs`, é a listagem `novasHQSS`
  (informação do dono da biblioteca). Ela não vira série nem linha do inventário; o que há nela entra por essa
  listagem. A relação está em `SUBPASTAS_LISTADAS`, no começo de `tools/importar_digital.py`; se a listagem da
  subpasta for apagada, a subpasta volta a aparecer no inventário, marcada `novo`.

### Corrigir um livro digital

Corrija a linha no inventário e rode `python tools/atualizar.py`. As colunas:

| Coluna | Conteúdo |
| --- | --- |
| `pasta`, `arquivo`, `formato` | de onde veio (não mexa: é como o arquivo é reconhecido). `pasta` é o caminho até o arquivo, com a subpasta quando ele mora numa; `formato` = `pasta` é a subpasta de uma série de quadrinhos |
| `tipo` | `livro` ou `hq` entram no catálogo; `apostila`, `periodico`, `artigo` e `outro` ficam só no inventário |
| `titulo`, `autor` | como devem aparecer. Linhas com o mesmo título e o mesmo autor são a mesma obra (dois formatos de um livro; as edições de uma série) |
| `catalogo` | quando o livro já existe no catálogo com outro título (outra tradução, um volume de série), o título de lá |
| `eixo`, `genero` | eixo temático (2 a 16) e F, NF, poesia ou HQ |
| `marcadores` | a classificação da obra, separada por espaços, com ou sem `#`: temas, `d1`–`d3`, `e1`–`e3`. Posse, `verificar`, `lido` e `top` não vão aqui (os dois últimos são postos à mão na linha do catálogo). Se a obra tem mais de um arquivo, vale a soma do que as linhas dizem |
| `obs` | `novo`, `ausente`, `verificar` |

O painel acompanha a correção: o livro é reconhecido pelo arquivo, então o que você já tiver anotado nele (leitura,
nota) continua no lugar mesmo que o título mude.

### Mudar a classificação de um livro

- **Estante e recomendações (seções 0 a 16):** mude os marcadores na linha do catálogo.
- **Biblioteca virtual (seção 17):** mude a coluna `marcadores` (ou `eixo`, ou `genero`) no inventário.

Depois, `python tools/atualizar.py`. No painel, quem já tinha editado o livro não perde o que fez (ver "Quando a
classificação muda no catálogo").

### Trilhas de leitura

Uma trilha é uma lista de livros em ordem, com nome e descrição, em `catalogo/trilhas.md`:

```
## 37. Nome da Trilha

`#trilha-nome-da-trilha`

Uma ou duas frases dizendo o que a trilha percorre.

1. Título do Primeiro Livro | Autor
2. Título do Segundo Livro | Autor
```

A lista é a fonte dos marcadores de trilha: mude somente `trilhas.md`, execute `python tools/atualizar.py --conferir`
para revisar adições e remoções e depois `python tools/atualizar.py` para gerar catálogo, dados e painel. Cada item precisa
corresponder unicamente a título e autor; se não corresponder, a atualização para antes de gravar. O script não altera
as outras tags nem o inventário para aplicar trilhas. Tags de trilha antigas no inventário são ignoradas na geração.

**Lote isolado de 01/01/2027:** devido à divergência anterior das listagens, não execute a importação geral sem revisar
as mudanças. Os 46 arquivos confirmados estão no inventário e relacionados em `biblioteca-virtual/lotes/2027-01-01.tsv`.
Para gerar apenas o lote e as trilhas, use `python tools/atualizar.py --lote biblioteca-virtual/lotes/2027-01-01.tsv --conferir`
e depois, sem `--conferir`, `python tools/atualizar.py --lote biblioteca-virtual/lotes/2027-01-01.tsv`. Esse caminho atualiza
o catálogo e gera os derivados, mas não sincroniza as demais listagens nem o resumo. Nessas listagens há arquivos fora
do lote que ainda exigem revisão. O marcador `confirmado-lote` evita marcar os arquivos como ausentes por causa de uma
listagem antiga; quando aparecerem numa listagem atualizada, o marcador será removido e a detecção normal voltará a valer.
A conferência antiga de publicação continua bloqueada até a divergência ser resolvida; não se deve ignorar o bloqueio.

São 90 trilhas. As 20 primeiras vieram da "versão 3" e foram preservadas, exceto a trilha 8 ampliada a pedido de Lucas
em 01/01/2027; as de 21 a 36 foram montadas a partir do acervo; as posteriores incluem novas propostas, listas curtas,
HQs e alternativas de Roma e cérebro. Uma mesma obra pode
entrar em mais de uma trilha. Para uma revisão somente de leitura, execute
`python tools/revisar_trilhas.py --abaixo-posse 0.67`: o relatório mostra posse, sobreposições, sinopses, saltos de
dificuldade e títulos com volume a conferir. Ele não decide se uma série está completa nem compra ou reordena livros.

### Entraram recomendações novas

Não edite o Catálogo Mestre à mão. Acrescente em `catalogo/recomendacoes-adicionais.tsv` uma linha com título, autor,
seção (1 a 16), tags separadas por espaços e fonte. Use o título da edição brasileira e inclua tipo, temas, dificuldade
e extensão; só use `sem-pt` quando não houver edição em português. Rode `python tools/atualizar.py --conferir` e depois
`python tools/atualizar.py`; para capas, veja "As capas". As novas recomendações são incorporadas ao catálogo gerado.

### Corrigir o título ou o autor de um livro da estante ou de uma recomendação

1. Para livros digitais, corrija o inventário, não o Catálogo Mestre gerado. Para linhas das seções 0–16, inclusive
   recomendações já incorporadas, ainda é necessário um mecanismo de correção de origem: alterar o TSV de
   recomendações adicionais não remove automaticamente a linha antiga. Não edite o catálogo à mão.
2. Acrescente uma linha a `catalogo/renomeados.tsv`, com as quatro colunas separadas por tabulação: título antigo,
   autor antigo, título novo, autor novo — escritos como estavam e como ficaram no catálogo.
3. `python tools/atualizar.py --conferir`, revise o resultado e rode `python tools/atualizar.py`.

O passo 2 existe por causa do que fica guardado no navegador. O painel liga as suas anotações (leitura, nota, preço)
a uma linha do catálogo pelo título e pelo autor; se um dos dois muda, a ligação se perde, e um livro que você já
tinha anotado apareceria **duas vezes**: uma com o nome antigo e as anotações, outra com o nome novo e vazia. Com o
nome antigo registrado, o painel reencontra o livro e só troca o nome. Além disso, a busca continua achando o livro
pelo nome antigo, e a gaveta dele mostra o **título anterior**. Se o nome novo não bater com nenhuma linha do catálogo,
`build_catalog.py` avisa (`AVISO: renomeados.tsv: …`).

As linhas do arquivo não devem ser apagadas depois: alguém pode abrir o painel novo com dados guardados há muito
tempo. Livros da biblioteca virtual não precisam disto — são reconhecidos pelo arquivo.

### Sinopses

A ficha de um livro mostra a sinopse que estiver em `catalogo/sinopses.tsv`. O arquivo tem cinco colunas separadas
por tabulação — `titulo`, `autor`, `sinopse`, `fonte`, `data` — e uma linha por livro **pesquisado**:

- **título e autor** iguais aos do catálogo (o nome antigo de um livro renomeado também é aceito);
- **sinopse**: duas ou três frases, de 140 a 400 caracteres, sem contar o final, escritas para o painel — nunca
  copiadas de editora ou livraria. Aspas, só as curvas (“ ”): as retas confundem planilhas;
- **fonte**: `conhecimento geral`, para obra bem conhecida, ou o endereço consultado (mais de um, separados por ` ; `);
- **data** da pesquisa, `AAAA-MM-DD`.

Livro pesquisado em que não deu para confirmar do que se trata fica **sem sinopse**, com o motivo na coluna `fonte`,
começando por `pendente:`. Assim o arquivo diz o que já foi feito, o que falta e o que não precisa ser buscado de
novo. Depois de mexer, `python tools/atualizar.py`: o que não bate — livro que não está no catálogo, linha repetida,
sinopse longa demais ou de uma frase só, falta de fonte — sai como `AVISO: sinopses.tsv: …`.

O trabalho é feito em lotes; a tabela dos lotes e a lista de pendências estão no `ROTEIRO.md` (etapa 10, parte 3).
Em 18/11/2026 estão prontos os lotes 1 a 7. Os seis primeiros cobriram as seções 1 a 16 — todas as recomendações do
catálogo, **607 livros com linha** (**606 sinopses** e uma pendência) —, e o lote 7 abriu a biblioteca virtual pelos
**81** digitais que já estão em trilhas de leitura, o critério que o dono escolheu. O painel tem **782 sinopses**;
faltam **1.823** linhas na seção 17, e o eixo por onde seguir é pergunta sua. As três pendências de identificação
esperam uma resposta sua, e o guia [`PENDENCIAS.md`](PENDENCIAS.md) reúne tudo o que depende do dono, por ordem de
impacto.

### Chegou um livro na estante

Acrescente a linha na seção 0 do catálogo com `#tenho-fisico` (ou acrescente `#tenho-fisico` a uma recomendação) e
rode `python tools/atualizar.py`. Também dá para marcar pelo painel ("Já tenho" / "Editar"), mas aí a informação fica
só no navegador.

## O painel

Seis guias: **Visão geral**, **Biblioteca**, **Recomendações**, **Finanças**, **Próximas aquisições** e **Preços**.

- **Acervo: Tudo / Física / Virtual / Nas duas** — o filtro vale para todas as guias. O livro que está nas duas
  bibliotecas aparece como "Físico e digital".
- **Tipo: Todos / Ficção / Não ficção / HQ / Outros** — "Outros" são poesia, antologias e o que não tem tipo. A busca
  também acha um quadrinho pelo nome da subpasta ("Marvel Salvat").
- **Mais filtros** reúne prioridade, dificuldade, extensão, marcadores e o **período** (30 dias, 90 dias, 12 meses,
  este ano, tudo, ou datas à escolha). O período vale pela data de aquisição ou de leitura; sem escolha, o painel
  mostra todo o histórico. No celular, os filtros ficam na folha "Filtros".
- **Os marcadores vêm em grupos:** gêneros, temas, psicologia (dez abordagens e áreas, na ordem das pastas do dono),
  época e origem, afinidades, as cinco camadas (perguntas centrais, clima da leitura, papel na biblioteca, pontes
  entre áreas, cenários), trilhas de leitura, pendências e "Suas marcas" (hoje, só "possui análise"). Cada marcador
  está num grupo só. Dificuldade e extensão filtram também a biblioteca virtual.
- **Cada opção de filtro mostra quantos livros tem** — marcador, eixo, dificuldade, extensão e "só prioridades". O
  número é o tamanho que a lista da guia (a tabela, na aba "Todos") teria com a opção ligada, contados os outros
  filtros que já estiverem ligados; a busca da tabela e a aba escolhida não entram na conta. A opção que não
  mostraria nenhum livro fica apagada, pela cor e pelo contorno tracejado, e continua clicável.
- **Como os filtros se combinam.** Opções do mesmo filtro **somam**: dois eixos, duas dificuldades, dois marcadores
  do mesmo grupo mostram os livros de um **ou** de outro. Filtros diferentes **cruzam** — e, entre os marcadores,
  cada grupo é um filtro: "Rússia" ou "Nova Inglaterra", **e** "claustrofóbico". Com dois marcadores ligados num
  grupo aparece, ao lado do nome dele, a chave **qualquer um / todos**; em "todos", o grupo passa a cruzar. A chave
  é de cada grupo e fica guardada com as preferências. Os "Filtros ativos" dizem "ou" e "e". O marcador que não
  está em grupo nenhum (posto à mão num livro e clicado na ficha) conta sozinho.
- **Procurar marcador** acha pelo nome do botão, pelo nome completo ("psicologia social" acha "Social"), pelo
  marcador como é escrito no catálogo e pela explicação que aparece ao passar o mouse ("jung", "skinner").
- **Ocultar** é o contrário de um filtro: tira de todas as guias os livros de uma categoria, e a escolha fica
  guardada. Dá para ocultar pela situação (**já li**, **sem edição em PT**, **a verificar**), pelo tipo, pelo eixo e
  por marcador (achado pela busca do quadro); ao lado de cada opção vai quantos livros ela esconde, no painel
  inteiro. O livro oculto sai das tabelas, das listas, dos gráficos, das contagens e dos números dos filtros. A
  busca do topo ainda o acha, com o aviso "fora das listas", e a ficha dele diz por que está fora. Sob a barra de
  filtros fica, sempre à vista, um aviso com quantos livros estão ocultos e por quê, e os botões "mudar" e "mostrar
  todos". A lista que fica vazia porque o que caberia nela está oculto diz isso. "Limpar tudo" é dos filtros e não
  mexe no que está oculto; "Recomeçar do catálogo original" desfaz.
  **A exceção:** quem saiu só por "já li" continua contando nos números de leitura — leituras concluídas, "Por
  ler", "Adquiridos × lidos", as roscas por situação de leitura — e continua aparecendo nas trilhas de que faz
  parte, com a etiqueta "Lido". O livro some das listas, mas não deixa de ter sido lido; o quadro que faz essa conta
  avisa: "conta os lidos ocultos".
- **Levar uma lista: Imprimir, Copiar e CSV.** Toda tabela tem os três botões, e os três levam **as linhas
  filtradas, todas** — não só a página que está à vista —, na ordem em que estão.
  **Imprimir** monta uma folha limpa e abre a caixa de impressão do navegador, que também salva em PDF: um
  quadradinho para riscar, o título, o autor e até duas colunas da lista (eixo e extensão nas recomendações; formato
  e eixo no acervo; data e valor em Finanças; melhor preço e alvo nas próximas aquisições). O cabeçalho diz o nome
  da lista e da aba, quantos livros são, a ordem, os filtros, a busca e a data. O livro já lido sai com o
  quadradinho marcado e a prioridade com uma estrela — os dois desenhados, para não depender da fonte da máquina. A
  folha é preta no branco em qualquer tema. Valores em reais só vão para o papel com o olho aberto. O que está
  oculto não entra, e a folha diz quantos ficaram de fora e por quê. Antes de imprimir, o painel **mede** a folha
  (montada fora da tela, na largura útil de uma página A4): acima de 8 páginas, diz quantas são e pergunta.
  **Copiar** põe a mesma lista, numerada e em texto simples, na área de transferência, pronta para colar numa
  mensagem; se o navegador não deixar, o painel tenta o comando antigo e, por fim, mostra o texto para copiar à mão.
  Na ficha de uma **trilha**, "imprimir" e "copiar" levam os livros na ordem do roteiro, com a situação de cada um
  (tenho, falta, lido). Quem leva a lista para fora é você: o painel não envia nada.
- **Sinopse na ficha.** Ao abrir um livro, a ficha traz, logo abaixo do título, duas ou três frases sobre ele — do
  que trata, sem contar o final. Só aparece nos livros já pesquisados (`catalogo/sinopses.tsv`; ver "Sinopses"); nos
  outros, a ficha fica como sempre foi, sem espaço vazio. A sinopse vem do catálogo: não é gravada com os seus dados
  nem vai para o backup, e muda sozinha quando o arquivo é corrigido.
- **Temas.** O botão da paleta, no alto, abre o quadro **Aparência**, com uma amostra de cada tema: o padrão —
  **Claro** e **Escuro** — e seis temas: **Lovecraft** (escuro), **Sherlock Holmes**, **Moby Dick**, **Deserto**,
  **Terras antigas** e **Clássico greco-romano** (claros). Um tema troca as cores, a letra dos títulos e da sinopse e,
  no máximo, um ornamento; as telas, os botões e os números ficam onde estão. A página muda na hora, com o quadro
  aberto, para comparar; quando a lista não cabe inteira, ela rola e abre já mostrando a escolha guardada. A escolha
  fica no navegador; sem escolha, vale o claro ou o escuro do sistema. Detalhes em "Os temas".
- **Dinheiro tem lugar próprio.** Visão geral, Biblioteca e Recomendações não mostram valores. **Finanças** reúne o
  que foi investido, o preço médio pago, os gastos por período e por loja e a tabela das compras registradas;
  Próximas aquisições e Preços continuam com a lista de compra e as cotações.
- A gaveta de cada livro digital mostra **onde ele está**: pasta, formato, número de arquivos e, quando for outra
  edição, o título do arquivo. Na de uma série de quadrinhos guardada em pasta própria, o nome da subpasta.
- **Só o título é obrigatório.** Data de aquisição, loja, valor, condição e data de leitura são opcionais em todos os
  formulários ("Novo livro", "Editar", "Já tenho", "Comprei", "Já li"). O que não foi informado aparece como "sem
  data" ou fica fora da conta: um livro sem valor não entra no investimento; uma leitura sem data conta como
  leitura, mas não aparece nos gráficos por mês nem quando há um período escolhido.
- Os arquivos da biblioteca virtual **não têm data nem valor de compra**. Por isso entram nas contagens, mas não nos
  gráficos de evolução e de investimento; no filtro "Virtual", a compra do exemplar físico de um livro que está nas
  duas não é contada.
- **Preços:** o painel não consulta lojas. Cada preço é uma cotação registrada à mão (há atalhos de busca por loja).
  Um arquivo aberto no navegador não tem como ler as páginas das lojas; para acompanhar preços sozinho seria preciso
  um serviço rodando fora do painel (ver `ROTEIRO.md`, etapa 6).

### Suas anotações

Na ficha de cada livro, a parte **Suas anotações** guarda o que é seu sobre ele:

- **Comentários:** um campo de texto de até 5.000 caracteres, salvo sozinho enquanto você escreve.
- **Possui análise:** uma caixa para dizer que você tem resenha, relatório ou fichamento do livro. É marcada sozinha
  quando você anexa um arquivo **seu** (`.txt`, `.md`, `.pdf`…) e pode ser marcada ou desmarcada à mão. Em "Mais
  filtros" → "Suas marcas" → "possui análise", filtra esses livros em qualquer guia. Anexar o **próprio livro digital**
  (`.epub`, `.cbz`, `.cbr`, `.mobi`, `.azw3`, `.djvu`, `.fb2`) não marca nada: é o livro, não uma análise dele.
- **Arquivos:** "Anexar arquivo…" aceita qualquer tipo, até 5 MB cada e até 8 por livro. Os de texto (`.txt`, `.md`,
  `.csv`, `.html`…) abrem ali mesmo; todos podem ser baixados de volta ou removidos.
- **Capa:** "Enviar capa…" põe uma imagem sua no lugar da capa do catálogo (ou do desenho com a inicial). A imagem é
  reduzida para caber em 360 × 540 pixels. "Tirar a capa enviada" volta à anterior.
- **A capa vem de dentro do arquivo:** ao anexar um **EPUB** ou um **CBZ**, o painel abre o pacote ali mesmo, procura a
  imagem da capa que ele costuma trazer e, se o livro estava sem capa nenhuma, essa imagem passa a ser a capa do livro
  (reduzida do mesmo jeito, guardada no navegador e no backup, e "Tirar a capa enviada" também a tira). Nada sai do
  computador, e nada é feito se o arquivo não trouxer capa. PDF fica de fora: não é um pacote assim, e a "capa" de lá
  seria a primeira página.
- **Livro digital grande:** um EPUB ou CBZ acima dos 5 MB não é guardado junto do livro (o limite é do armazenamento,
  não da leitura), mas a capa dele continua sendo lida e aplicada. Só os pedaços do arquivo onde a capa mora são
  abertos, então o tamanho não pesa na tela.

A aba **Com anotações**, nas tabelas da Visão geral e da Biblioteca, lista os livros com comentário, arquivo ou
"possui análise"; nas tabelas, um ícone ao lado do título marca esses livros. O CSV leva as colunas "Possui análise" e
"Comentários".

**Onde isso fica.** No navegador, como o resto: os comentários junto com os livros; os arquivos e as capas, que pesam
mais, no IndexedDB (banco `biblioteca-lucas`, tabela `anexos`). Nada vai para a internet nem para o repositório. O
**backup** (`.json`) leva os anexos junto — pode ficar grande —, e importá-lo troca os anexos guardados pelos do
backup; um backup antigo, sem anexos, não mexe nos que já estão guardados. Limpar os dados de navegação apaga tudo:
vale exportar um backup de vez em quando.

### Camadas, trilhas e ordem de compra

- **Por que ler** (na ficha): as camadas do livro — a pergunta central, o clima, o papel na biblioteca, as pontes e o
  cenário — e as trilhas de que ele faz parte, com a posição nelas. Cada camada é um filtro: um toque mostra os
  outros livros com a mesma marca. O nome de uma trilha abre a trilha.
- **Trilhas de leitura** (guia Recomendações): os roteiros, com posse, leitura e barra de andamento. A ficha mostra
  porta de entrada, dificuldade, tempo aproximado por faixas de extensão, sugestões relacionadas e o próximo livro
  disponível na ordem. O modo “Começar agora” prioriza trilhas cujo primeiro não lido está no acervo. Em coleções de
  escolha livre não há próximo livro obrigatório. A estimativa parte de 30 páginas por dia, permite ajustar o ritmo na
  ficha e não é contagem real; séries podem ser mais longas. "Falta" é o livro que não está no acervo nem foi lido.
- **Temas e camadas** (guia Recomendações): os marcadores mais frequentes de cada grupo, à escolha. Clicar numa
  barra filtra por ela; as outras barras do grupo continuam à vista, porque dentro do grupo os marcadores somam.
- **O que comprar primeiro** (guias Recomendações e Próximas aquisições): as recomendações que você ainda não tem, na
  ordem sugerida, com o motivo ao lado e um botão que põe o livro na lista de compra. A tabela das recomendações tem
  a coluna "Ordem de compra", e a ficha de cada recomendação diz a posição dela.

A ordem de compra é uma **sugestão**, calculada pelo painel com o que o catálogo e as suas anotações dizem — por isso
muda sozinha quando você compra ou lê um livro. Cada recomendação soma pontos:

| Motivo | Pontos |
| --- | ---: |
| prioridade sua (`#top`) | 40 |
| está numa trilha | 8 a 30, conforme o quanto da trilha você já tem ou leu |
| é o único livro que falta para fechar a trilha (ou um dos dois que faltam) | +15 (+8) |
| está em mais de uma trilha | +4 por trilha a mais |
| porta de entrada de uma área (`#papel-porta-de-entrada`) | 12 |
| leitura-relâmpago (`#papel-leitura-relampago`) | 6 |
| leve (`#d1`) ou média (`#d2`) | 6 ou 3 |
| curta (`#e1`) ou média (`#e2`) | 6 ou 3 |
| sem edição em português (`#sem-pt`) | −15 |
| dados a conferir (`#verificar`) | −10 |

No empate, vem antes o livro mais leve e depois o mais curto. **A ordem não olha preços** (o painel não os conhece);
os pesos estão em `ordemDeCompra`, em `src/js/30-state.js`.

### Quando a classificação muda no catálogo

O painel guarda no navegador os livros em que você mexeu ("Editar", "Já li", "Quero comprar"…). Quando chega um
catálogo com outra classificação — como o da vistoria —, cada um desses livros é comparado com a linha nova:

- o que você **não** mudou (eixo, tipo, dificuldade, extensão, cada marcador) passa a seguir o catálogo;
- o que você pôs, tirou ou trocou fica como você deixou;
- leitura, notas, datas, valores, comentários e anexos nunca são tocados.

A última regra vale nos dois sentidos: se o catálogo passa a dizer `#lido` ou `#tenho-fisico` de um livro em que o
usuário já tinha mexido no painel, fica o que está no navegador. Ele acerta pela ficha: "Já tenho", "Já li" (que
existe também para o livro que não está no acervo) ou "Não li".

Para saber o que foi mudado por você, o painel guarda em cada livro editado a classificação que o catálogo dava a ele
naquele momento. Os painéis publicados até 10/11/2026 não guardavam isso; para quem já tinha livros editados antes, a
classificação antiga vem de `catalogo/antes-da-vistoria.tsv` — as 289 linhas em que a vistoria trocou ou tirou alguma
coisa (nas outras ela só acrescentou, e não há o que desfazer). Por isso esse arquivo **não deve ser apagado nem
refeito**: alguém pode abrir o painel novo com dados guardados há muito tempo. Se um livro dele sair do catálogo,
`build_catalog.py` avisa, e a linha desse livro pode ser apagada.

Quando duas linhas do catálogo viram uma só (duas edições da mesma obra, ou a recomendação que era o mesmo livro de um
arquivo), a linha fica com a que você tinha editado. Se tinha editado as duas, a segunda continua no painel como um
livro à parte: nada se perde. Uma recomendação que estava na lista de compra e agora consta como "tenho em digital"
continua na lista de compra, com o aviso de que há o arquivo.

### O que o painel mostra ao abrir

**Só o que é seu:** o catálogo (títulos, autores, marcadores, eixos, a estante e a biblioteca virtual) e o que você
registrar. Nada é inventado: sem compras registradas, Finanças fica zerada e cada gráfico diz o que falta para ele se
preencher.

Os **dados de exemplo** (datas e valores de compra, leituras, notas, lista de próximas aquisições e históricos de
preço simulados, com semente fixa) só entram **a pedido**: botão "Seus dados" → "Ver com dados de exemplo". Enquanto
estão ligados, o painel avisa no alto da tela; saem em "Limpar dados de exemplo", sem mexer no que você registrou.

**Quem usava a versão anterior**, que abria com os exemplos ligados: na primeira abertura do painel novo os exemplos
saem sozinhos, uma única vez, com aviso. Os livros que a pessoa criou ou editou enquanto os exemplos estavam ligados
ficam como estavam — podem trazer datas ou valores de exemplo misturados ao que foi anotado, porque o painel não tem
como separar um do outro. O aviso leva até esses livros (lista "Editados por você"); se eram só testes, "Seus dados" →
"Recomeçar do catálogo original" apaga tudo.

Os dados do usuário ficam no `localStorage` do navegador (chave `biblioteca-lucas:v1`) e, os arquivos anexados e as
capas enviadas, no IndexedDB (banco `biblioteca-lucas`); o backup é pelo botão "Seus dados". **O que já estava salvo
por uma versão anterior é mantido:** os livros que você criou ou editou continuam, e o painel avisa quantos livros
entraram ou saíram com o catálogo novo.

Junto vão as preferências (`cfg.ui`): entre elas, o grupo mostrado em "Temas e camadas" — pelo nome; o painel
anterior guardava a posição na lista, que é convertida ao abrir — e os grupos de marcadores postos em "todos"
(`cruzar`) e o que está oculto (`fora`: listas de situações, tipos, eixos e marcadores; ao abrir, só valem as regras
que existem). Os filtros ligados não são guardados: o painel sempre abre sem filtro. O nome `ocultar`, nas
preferências, é do botão do olho, que esconde os valores em reais.

O arquivo do painel mudou de lugar (saiu de `biblioteca-dashboard/` para a raiz). Se, ao abri-lo no lugar novo, o que
você tinha anotado não aparecer — há navegadores que guardam os dados por caminho de arquivo —, ponha o painel novo no
mesmo lugar e com o mesmo nome do antigo, ou exporte um backup no antigo (botão de dados) e importe no novo: a
importação faz a mesma conciliação.

### As capas

O painel mostra a capa do livro nas listas, nas tabelas, na grade e na ficha. Hoje **1.564 dos 2.614** livros têm capa (61 dos
97 da estante, 494 das 607 linhas de recomendações, 1.009 dos 1.910 da biblioteca virtual); os outros aparecem com um
desenho com a inicial do título. Até 11/11/2026 eram 761, todas da primeira fonte.

- **De onde vêm.** De três catálogos de livros na internet, nesta ordem:
  1. a [Open Library](https://openlibrary.org), um catálogo aberto (784 capas). Tem poucas edições brasileiras;
  2. a **Apple Books**, a loja de livros digitais da Apple, consultada pela busca pública do iTunes na loja do Brasil
     (780 capas). Só é procurada para o que a Open Library não achou. Traz a capa do livro digital em português que
     está à venda: quase sempre a da edição brasileira, às vezes a da edição de Portugal;
  3. o **Google Books**, só para o que as duas primeiras não acharam e só entre livros em português (ainda sem capas
     daqui: entrou em 12/11/2026 e espera uma execução em que responda). Como as outras, é uma consulta de catálogo —
     nenhuma loja é raspada, nenhuma imagem é copiada para o repositório. A chave de API é **opcional e gratuita**:
     se existir o secret `GOOGLE_BOOKS_API_KEY` no GitHub, ela vai no cabeçalho `X-Goog-Api-Key`, nunca na URL, no
     painel ou no registro; sem chave, o script continua tentando a consulta pública. ISBNdb e serviços pagos ficam fora.

  Nenhuma imagem fica no repositório: `catalogo/capas.tsv` guarda só o número da capa (Open Library) ou o endereço
  da imagem (Apple ou Google), e o navegador busca a imagem em `covers.openlibrary.org`, `is…-ssl.mzstatic.com` ou
  `books.google.com` quando ela aparece na tela. São os únicos pedidos que o painel faz à internet; nada do que foi
  anotado vai junto, e o pedido não diz de que página veio. Sem internet, ou se a imagem faltar, fica o desenho.
  Em "Seus dados" há uma chave para desligar as capas.
- **Por que não são todas.** A busca só aceita uma capa quando o título **e** o autor conferem com os do catálogo.
  Fica sem capa o livro que não está em nenhum dos catálogos consultados com esse título — é o caso de muita edição antiga,
  de teses e de quadrinhos —, o livro sem autor certo (ou de "Vários autores") e a adaptação em quadrinhos com um
  autor só: nesses dois últimos casos nem se procura, porque o resultado não seria confiável. Os volumes de uma
  série nunca ficam com a mesma capa. A capa da Apple é a do livro digital à venda hoje: pode não ser a da edição que
  está na sua estante. Na busca de 11/11/2026, 967 livros não foram achados em nenhuma das duas fontes e 83 não foram
  procurados; entre os 245 quadrinhos, só 58 têm capa.
- **ISBN conferido, opcional.** `catalogo/isbns.tsv` começa só com o cabeçalho `titulo · autor · isbn · fonte`.
  Para usar, copie o título e o autor exatamente como estão no catálogo, digite o ISBN que você conferiu no exemplar
  (quarta capa ou página de créditos) e anote a fonte da conferência, por exemplo `exemplar físico`. Nenhum ISBN é
  inferido de outra edição. Quando a linha casa com o catálogo, Open Library e Google procuram esse número primeiro;
  a busca por título/autor só entra depois, e a Apple continua sem busca por ISBN. `python tools/capas.py --conferir`
  valida o arquivo antes de qualquer consulta. Para um livro sem autor certo, o ISBN conferido é o que permite procurar
  a edição exata com segurança.
- **Piloto gratuito do Internet Archive, só para olhar.** `python tools/capas.py --piloto 20` mostra até 20 livros
  sem capa, espalhados pelo catálogo, com candidatos e miniaturas do Internet Archive; `--candidatos "Título" --autor
  "Autor" --arquivo` faz o mesmo para um livro. Nada é escolhido automaticamente, nada entra no `capas.tsv` e nenhuma
  imagem é baixada para o repositório: a miniatura pode ser de outra edição ou nem ser a capa. A ideia é medir o ganho
  numa amostra pequena antes de decidir qualquer expansão. O robô `Buscar capas` não roda esse piloto.
- **Procurar de novo** (depois de entrarem livros, por exemplo): no GitHub, aba **Actions** → **Buscar capas** →
  **Run workflow**. O serviço procura só o que falta — os livros novos, em todas as fontes, e os que ainda não
  tinham passado por alguma delas. Marcando "refazer", tenta de novo os que não foram achados; desmarcando o Google
  Books, fica nas duas primeiras; "limite" corta a execução em N livros; "suíte completa" roda todos os testes.
  A busca da Apple aceita cerca de 20 consultas por minuto: mil livros levam perto de uma hora; se o tempo acabar,
  basta rodar de novo, que ele continua de onde parou.
  **Verde não quer dizer que achou capa.** Quer dizer que a busca e as conferências terminaram sem erro. Se uma fonte
  não responde, a execução fica vermelha e o resumo mostra o motivo, mesmo quando nenhuma capa muda. Nas duas primeiras
  execuções manuais (12/11/2026, [#9](https://github.com/LucasRangel89/biblioteca/actions/runs/43303124412) e
  [#10](https://github.com/LucasRangel89/biblioteca/actions/runs/43305090974)), o botão funcionou, mas o Google Books não
  respondeu: sete consultas falharam em cada uma, 33 livros ficaram para a próxima e nenhuma capa entrou. O catálogo
  continuou com 1.564 capas. O fluxo foi corrigido para não esconder mais esse caso atrás de um verde. A próxima
  conferência segura continua sendo uma busca curta em `main`, com **limite 40**, lendo o motivo no resumo antes de
  repetir ou marcar os 967 como procurados no Google.
- **O robô não publica nada: ele abre um Pull Request.** Depois de procurar, ele confere o `capas.tsv`, pede 40
  imagens de cada fonte, monta o painel (`tools/atualizar.py`), refaz a auditoria, roda os testes
  (`importador`, `busca_capas`, `auditoria_capas`, `capas_painel`, `site`) e põe tudo num ramo `capas/…`, com um PR
  que traz o resumo da busca, a amostra das imagens, o retrato das capas e o resultado dos testes. Se uma fonte ou
  um teste falhar, o PR nasce como rascunho e a execução fica vermelha. Nada entra em `main` — e é só `main` que publica
  o site — sem alguém aprovar. Se não houver nenhuma mudança no arquivo de capas, nenhum PR é aberto; ainda assim, uma
  fonte que falhou deixa a execução vermelha.
  - Para o GitHub deixar o robô abrir o PR: **Settings → Actions → General → Allow GitHub Actions to create and
    approve pull requests**. Se estiver desligado, o ramo fica gravado do mesmo jeito e o aviso na execução traz o
    endereço para abrir o PR à mão.
- **Auditoria e fila de revisão.** `python tools/auditar_capas.py` (ou `python tools/capas.py --auditar`) refaz
  [`catalogo/capas-revisao.md`](catalogo/capas-revisao.md): quantos livros têm capa por parte da biblioteca, por eixo,
  por tipo e por origem, e a lista dos que merecem um olhar — capa repetida, capa que o painel não consegue mostrar,
  capa da obra (que pode ser de outra edição), capa cujo casamento hoje não se faria, autoria e título a conferir.
  Os números vêm do mesmo cruzamento que gera `src/capas.json`, então batem com o painel. Não consulta a internet nem
  mexe no `capas.tsv`; `--conferir` diz se o relatório guardado está em dia e `--rede 40` pede 40 das imagens para ver
  quais ainda abrem (essa parte vai para a tela, nunca para o arquivo). Hoje são **191 livros na fila** e 1.050 sem capa
  (967 já procurados nas duas fontes, 83 sem autor certo).
- **O casamento é por título, autor e volume.** Além de título e autor, o número do volume tem de ser o mesmo:
  "…, Livro 2" não recebe mais a capa de "…" nem a de "…, Livro 1" ("Livro 2", "Vol. 2" e "#2" são o mesmo volume).
  O que o catálogo anota entre parênteses sobre a série não atrapalha: "O Império Final (Mistborn, vol. 1)" casa com
  "O Império Final", porque o título do livro é único.
- **O que a coluna `origem` diz:** `edicao` e `obra`, capa da Open Library (a da edição com o nosso título, ou a da
  obra em outra língua); `apple`, capa da Apple Books; `google`, capa do Google Books; `manual`, posta à mão;
  `nao-achei`, procurada só na Open Library (faltam Apple e Google); `nao-achei-2`, procurada nas duas primeiras
  (falta o Google); `nao-achei-3`, procurada nas três; `sem-autor`, não procurada. Quem já estava `nao-achei-2`
  (967 livros) vai ao Google na próxima execução, sem precisar refazer as duas primeiras.
- **Escolher uma capa à mão, vendo o que há:** `python tools/capas.py --candidatos "Dom Casmurro" --autor "Machado de
  Assis"` mostra o que cada fonte devolve — título, autor, língua, ISBN, o endereço da imagem, se a busca automática
  aceitaria e, quando não, por quê — com a linha pronta para colar no `capas.tsv`. Com `--isbn 978…` (o número da
  edição que está na sua mão) a procura é pelo ISBN, na Open Library e no Google; `--hq` aplica a regra mais dura dos
  quadrinhos; `--arquivo` acrescenta o piloto do Internet Archive, que não oferece linha para colar no `capas.tsv`.
  Nada é gravado. É também o jeito mais rápido de ver se uma fonte está respondendo.
- **Se uma fonte estiver recusando:** `--sem-google` deixa a execução nas duas primeiras; o robô também desiste
  sozinho de uma fonte depois de cinco recusas seguidas, sem estragar o que as outras acharam.
- **Corrigir uma capa errada:** em `catalogo/capas.tsv`, troque o número da linha (ou ponha o endereço `https://…` de
  uma imagem) e escreva `manual` na coluna `origem` — a busca nunca mexe nessas linhas. Para um livro ficar sem
  capa, apague o número e deixe `manual`. Depois, `python tools/atualizar.py`. Para a busca procurar de novo a capa de
  um livro só, apague a linha dele em `catalogo/capas.tsv`: na execução seguinte ele conta como livro novo.
- **Ver a capa maior.** Na ficha do livro, clique na capa: ela abre grande, num quadro por cima. A imagem maior só
  é buscada nesse clique (Open Library no tamanho L; Apple em 600 × 900; para as outras, o endereço que já está lá).
  Sem rede, fica o recado e o retrato pequeno continua na ficha. `Esc` fecha.
- **De onde vem aquela capa.** Embaixo dos marcadores da ficha, uma linha discreta diz a fonte: Open Library (edição
  ou obra), Apple Books, Google Books, escolhida à mão no catálogo ou enviada por você. Quando a capa é da **obra**
  na Open Library, a linha vem com um aviso: *pode ser de outra edição ou língua* — são 32 livros assim, todos
  listados na fila de revisão. A informação vai no painel como uma letra por livro (`src/capas-fontes.json`, gerado
  do `capas.tsv`); nenhuma capa é guardada no navegador por causa disso.
- **Ver como estante (grade).** Nas tabelas "Todos os livros", "Livros do acervo" e "Lista de recomendações" há dois
  botões ao lado de "Imprimir": lista e grade. Na grade, cada livro é um cartão com a capa maior, título, autor e a
  etiqueta da lista (ou da leitura). A busca, as abas, a ordem e a paginação são as mesmas; clicar num cartão abre a
  ficha. A escolha fica guardada neste navegador. Com as capas desligadas, a grade mostra os desenhos com as iniciais.
- **Quando a imagem não vem** (sem rede, capa retirada do ar): nas listas fica o desenho com a inicial; na ficha, o
  desenho continua no lugar, com o recado "A imagem desta capa não carregou agora" e sem o botão de ampliar.
- **Ou envie a capa pelo painel:** na ficha do livro, "Suas anotações" → "Enviar capa…". Essa imagem fica guardada no
  seu navegador (e no backup), vale só para você e aparece mesmo com as capas desligadas — não é pedida à internet.
- **Ou anexe o arquivo do livro:** se for EPUB ou CBZ, a capa que vem dentro dele é lida no seu navegador e usada quando
  o livro não tem capa nenhuma (nem enviada, nem do catálogo). É o caminho mais curto para os livros cuja capa o
  catálogo não tem: não depende de internet, não espera o robô das capas e não põe imagem nenhuma no repositório.
- **Ou varra a pasta inteira:** em "Seus dados" → "Capas dos livros" → **"Buscar capas numa pasta de arquivos…"**, você
  escolhe a pasta onde ficam seus EPUBs e CBZs e o painel percorre todos de uma vez. Ele reconhece cada livro pela
  **lista da sua biblioteca** (`biblioteca-virtual/inventario.tsv`, embutida no painel): o nome do arquivo, por mais
  torto que esteja — truncado, com `(z-library…)`, com sobrenome na frente —, já foi conferido com o catálogo uma vez,
  e é por ele que o arquivo entra no livro certo. Um nome fora dessa lista só é lido se bater **exato** com o título de
  um livro sem capa; o nome da pasta nunca serve de adivinhação, porque as pastas são categorias de prateleira. O
  quadro mostra o andamento e pode ser parado a qualquer momento; no fim, diz em que ponto cada arquivo parou — capa
  achada, pacote que não traz capa dentro, pacote que não abriu, livro que já tinha capa, mais de um livro com esse nome,
  nenhum livro com esse nome — e lista os nomes que não soubemos ligar a um livro, para a lista ser corrigida. Nada é
  adivinhado e nada é trocado: um arquivo sem correspondência limpa fica em paz. A pasta é percorrida inteira; o teto é de leitura — 400 livros
  por execução, e o resumo diz quantos ficaram para a próxima (basta rodar de novo).
  Nada é enviado à internet, nenhum arquivo é movido ou alterado, e o que foi aproveitado entra em "Suas anotações"
  como uma capa enviada (exporte o backup para levar junto).

### Os temas

| Tema | Clima | Cores | Letra dos títulos | Ornamento |
| --- | --- | --- | --- | --- |
| Claro, Escuro | um de cada | o padrão de sempre | a serifada do sistema (Palatino e parentes) | nenhum |
| Lovecraft | escuro | verde-abissal, osso e violeta | IM Fell English, de livro antigo | um céu de poucas estrelas atrás da página |
| Sherlock Holmes | claro | papel de jornal, tinta, vinho e latão | Libre Baskerville | o fio duplo dos jornais, sob o título da página |
| Moby Dick | claro | névoa do mar, azul-profundo e cobre | Old Standard, dos livros do século XIX | uma linha de ondas, no mesmo lugar |
| Deserto | claro | areia, especiarias e ocre | Marcellus | duas linhas como um sulco na areia, sob o título da página |
| Terras antigas | claro | folhas, musgo e caminhos da floresta | Cormorant Garamond | uma linha de folhas, no mesmo lugar |
| Clássico greco-romano | claro | mármore, azul egeu e terracota | Cinzel, inspirada em inscrições romanas | um pequeno meandro, no mesmo lugar |

- **Como é feito.** Todo o painel é pintado com variáveis (`--bg`, `--ink`, `--accent`…). Um tema é um bloco dessas
  variáveis em `src/styles.css`, sob `[data-tema="id"]`, mais uma linha em `TEMAS` (`src/js/30-state.js`: nome, frase,
  clima e a cor do fundo) e o id na lista do começo de `src/index.html`, que aplica o tema guardado **antes** de a
  página aparecer — sem piscar no tema errado. Os três lugares têm de dizer o mesmo; o teste `temas` confere.
- **A letra** só troca nos títulos e na sinopse: `--serif`, com o peso (`--tit-peso`), a escala (`--tit-esc`), o
  aperto entre as letras (`--tit-esp`) e a altura da linha do título da página (`--tit-alt`). O texto corrido, os
  botões e os números continuam na letra de sempre: as larguras medidas pelos testes não mudam.
- **As letras vão dentro do painel.** São seis famílias de fontes livres (SIL Open Font License), em dez arquivos
  guardados em `src/letras` com as licenças; `tools/build.py` as embute. O tema fica igual em qualquer aparelho e nada
  é buscado na internet. Custo: uns 311 KB a mais no arquivo. Só o alfabeto latino foi incluído; um sinal que a letra
  não tenha sai na letra seguinte da lista, que é do sistema.
- **Contraste.** Todo tema passa pelo mesmo teste do padrão: texto com contraste AA (4,5) em todas as telas, fichas e
  caixas (`a11y`), e par a par nas variáveis (`temas`). Tema que não passa não entra.
- **No papel.** A folha das listas ("Imprimir") é sempre preta no branco, na letra do padrão. Imprimir a página
  inteira num tema escuro usa o padrão claro, para não sair letra clara em papel branco.
- **Para criar outro tema:** copie um dos blocos em `src/styles.css`, troque as cores e, se quiser, a letra (ver
  `src/letras/LEIAME.md`); acrescente a linha em `TEMAS` e o id em `src/index.html`; rode `python tools/build.py` e
  `python tools/qa/tudo.py temas a11y`. Os que estão combinados, e a ordem, estão no `ROTEIRO.md` (etapa 10, parte 4).

### O site

O painel está publicado em <https://lucasrangel89.github.io/biblioteca/> (GitHub Pages). É o mesmo arquivo, sem nada a
mais: `.github/workflows/publicar-site.yml` confere que o HTML versionado ainda é o que as fontes geram, roda os testes
rápidos e só então copia `Biblioteca_Lucas_Dashboard.html` para a página inicial do site.

- **Quando o site muda.** A cada mudança em `main`, depois de passar pela conferência, sozinho. O navegador pode
  mostrar a versão anterior por mais alguns minutos; recarregar a página resolve. Para publicar de novo à mão: no
  GitHub, aba **Actions** → **Publicar o site** → **Run workflow**, escolhendo `main`. Se a conferência falhar, a
  publicação não acontece.
- **O site mostra o painel que está no repositório**, não o catálogo. Mudar o catálogo sem rodar
  `python tools/atualizar.py` não muda o site.
- **Divergência anterior de listagens.** Na versão `7a586ac`, a importação tentava alterar o inventário e o catálogo,
  enquanto alguns testes do importador e das capas já falhavam. Até uma revisão separada resolver isso, a publicação
  compara a divergência e as falhas com aquela versão, avisa expressamente nos registros e não importa novos arquivos.
  Qualquer alteração nos dados ou falha diferente bloqueia essa exceção. Os arquivos do painel ainda são reconstruídos
  e conferidos. Não rode a importação para valer sem antes rever a saída de `python tools/atualizar.py --conferir`.
- **Os dados continuam no navegador**, e cada endereço tem os seus: o que foi anotado no arquivo aberto do computador
  não aparece no site, nem o do computador no celular. Para levar de um para o outro: botão "Seus dados" →
  "Exportar backup (.json)" num, "Importar backup…" no outro.
- **O endereço é público.** Quem o tiver vê o catálogo — o mesmo que já está neste repositório. Leituras, notas e
  preços não saem do navegador de quem os anotou. A página pede aos buscadores que não a listem (`noindex`).
- **O site vem inteiro num arquivo só.** Depois de aberto, a única coisa que ele pede à internet são as imagens das
  capas (ver "As capas"); o pedido não diz de que página veio.
- **Para mostrar o painel a alguém com os gráficos cheios:** o endereço terminado em `?exemplo=1` abre com os dados de
  exemplo. Só vale num navegador que ainda não tem nada salvo — no seu, os exemplos nunca se misturam ao que é seu
  sem você pedir.

Módulos: `00-util` (datas, formatos) · `10-data` (livros, posse, marcadores, trilhas, conciliação com o catálogo,
exemplos, armazenamento) · `20-charts` (gráficos SVG) · `30-state` (filtros, "ocultar", período, contexto, andamento
das trilhas, ordem de compra) · `40-panels` (indicadores e painéis) · `50-table` (tabelas e CSV) · `52-listas` (a
folha para imprimir e a lista em texto) · `54-capa-digital` (abrir EPUB e CBZ no navegador para tirar a capa de dentro)
· `55-anexos` (comentários, capa enviada, arquivos anexados, backup com anexos) · `56-lote-capas` (percorrer uma pasta de arquivos e aproveitar as capas deles) · `60-drawer` (gaveta do livro,
formulários, cotações, importação) · `70-app` (navegação, inicialização).

## Testes

```bash
python tools/qa/tudo.py importador gerar_listagens busca_capas auditoria_capas fluxo_capas capa_digital fluxo_ci   # os que não precisam de navegador
pip install playwright pillow
python -m playwright install chromium   # no Linux, se faltarem bibliotecas: python -m playwright install-deps chromium
python tools/qa/tudo.py                 # os 40 testes, ~35 min; termina com "TUDO CERTO"
python tools/qa/tudo.py posse func6     # só alguns
```

**No GitHub.** O workflow `Verificar` roda os sete testes sem navegador em cada PR e em ramos de trabalho (exceto
`main`), depois de conferir a geração e a sintaxe JavaScript. Falhas idênticas às já existentes em `7a586ac` são
registradas como avisos, não como testes aprovados, e só são aceitas enquanto os dados e testes correspondentes não
mudarem; falhas novas bloqueiam. Há ainda testes da integridade das trilhas e da própria comparação. A publicação também
passa por essa conferência. Para o
GitHub recusar o merge quando ela falhar, é preciso marcar **Rápido (sem navegador)** como verificação obrigatória na
proteção de `main`; o workflow sozinho não muda essa configuração. A suíte completa continua sendo uma conferência
separada antes da aprovação humana.

Os testes de navegador abrem o HTML final por `file://` (o `site` também o serve por HTTP, como no GitHub Pages).
Para darem sempre o mesmo resultado, `relogio.py` fixa o relógio em 09/11/2026 — os dados de exemplo são gerados a
partir da data de hoje — e responde aos pedidos de capa ali mesmo, sem ir à internet. A maioria abre o painel com
`?exemplo=1`, para ter números a conferir; `limpo`, `inicio`, `opcionais`, `anotacoes`, `trilhas`, `vistoria`,
`capas_painel` e `financas` abrem-no como ele é. Capturas e registros vão para a pasta temporária do sistema
(`biblioteca-qa/`) ou para onde a variável `BIBLIOTECA_QA_TMP` indicar. Só foram rodados no Chromium.

**A fonte da máquina muda as medidas.** Os testes de largura no celular (`posse`, `financas`) conferem que os nomes da
barra de baixo e os botões do filtro Tipo cabem em telas de 320 a 412 px. Foram calibrados com Open Sans. Numa máquina
em que o navegador de teste só encontra uma letra bem mais larga — DejaVu Sans, a única instalada em muito Linux —,
esses dois testes acusam estouro sem que o painel tenha mudado; a linha `FALHA` mostra a fonte usada
(`relogio.fonte_usada`). Nenhum celular de verdade foi medido: o que os testes garantem é a largura com Open Sans.

`posse`, `inicio` e `vistoria` tiram painéis antigos do histórico do Git. Numa cópia do repositório sem o histórico
inteiro, essas partes são puladas: o teste não falha, mas o `tudo.py` marca a linha dele com "[partes puladas: N]" e
avisa no fim, em vez de dar o teste por completo. `git fetch --unshallow` traz o histórico que falta.

| Script | Cobre |
| --- | --- |
| `importador` | Leitura das listagens, arquivo novo e ausente, casamento com o catálogo, seção 17, execução repetida sem mudanças; a classificação que vem da coluna `marcadores` do inventário (e o inventário antigo, sem ela); a pasta e o nome do arquivo de cada item a verificar, no resumo; quadrinhos (subpasta de série, edição nova de série conhecida, série nova, adaptação com o título de um livro, subpasta com listagem própria); o arquivo que muda de pasta levando a linha conferida do inventário junto (subpasta, outra estante, e o caminho de volta); `src/catalog.json` em dia com o catálogo; `renomeados.tsv`; as trilhas (`trilhas.md` × marcadores das linhas, com os avisos; um livro da biblioteca virtual numa trilha); `antes-da-vistoria.tsv`; o HTML pronto em dia com `src/`; `analisar_marcadores.py` roda e conta o catálogo inteiro |
| `gerar_listagens` | O gerador único de listagens (`tools/gerar_listagens.py`), sem tocar no catálogo/inventário/painel: pastas fictícias, contrato do `dir /b` e do importador, CP850/CRLF (UTF-8 quando o nome exige), subpastas de série de HQ, `novashqs/novas` → `novasHQSS`, pasta aninhada extra (`HQs/Mangás`), descida em subpasta de pasta de livro (com o caminho na listagem, e só o que é livro: pasta de sistema e escondida ficam de fora), prévia sem gravar, repetição sem mudança, pasta ausente preservada, pasta vazia protegida, origem errada recusada, `--sem-subpastas`, wrapper de Windows e fronteira de `referencias/` |
| `posse` | Físico × digital × nos dois: indicadores, gaveta, formulário, filtros, cartão no celular; quadrinhos (filtro "HQ", gaveta de uma série guardada em subpasta, busca pelo nome da subpasta, os cinco botões do filtro Tipo no celular); **migração do que o painel anterior salvou** no navegador e de um backup exportado por ele; livro anotado no painel e depois corrigido no catálogo ou no inventário (os painéis antigos são tirados do histórico do Git) |
| `busca_capas` | A busca de capas (`tools/capas.py`), sem internet. Open Library: a consulta feita para cada livro, a capa escolhida (edição em português antes da capa da obra), a segunda tentativa só pelo título. Apple Books: a consulta, o resultado que serve (título e autor conferem; caixa, trilogia, resumo e audiolivro não), o endereço da imagem, a espera quando a busca recusa por excesso de consultas. As três em ordem: livro novo passa pelas três; quem já tinha passado por alguma vai só às que faltam; uma fonte fora do ar não atrapalha as outras. O `capas.tsv` (retomar de onde parou, não mexer no que foi posto à mão, a mesma capa em volumes de uma série), a amostra de `--testar` nas fontes; o volume certo em cada casamento; o ISBN (conta de conferência e procura por ele); o Google Books (consulta, imagem em https, língua, caixa e resumo recusados, recusas e desistência); `--sem-google`; o modo `--candidatos` com o motivo de cada recusa; `src/capas.json` e `src/capas-fontes.json` em dia com `catalogo/capas.tsv` |
| `auditoria_capas` | A auditoria das capas (`tools/auditar_capas.py`), sem internet: os números saem do mesmo cruzamento que gera `src/capas.json`; cada problema da fila (capa que o painel não mostra, capa repetida em volumes, capa da obra, casamento que hoje não se faria, autoria e título a conferir, linha que falta, linha órfã) e o que não é problema; a conferência das imagens por amostra (`--rede`); o relatório sempre igual para o mesmo catálogo, sem data nem hora e sem nada que dependa da rede; `--resumo`, `--conferir` e o `--auditar` do `capas.py`; `catalogo/capas-revisao.md` em dia |
| `fluxo_capas` | O robô das capas (`.github/workflows/buscar-capas.yml`), lido como arquivo: só roda quando alguém manda; nunca grava no ramo em que rodou (cria `capas/…` e abre PR); a ordem buscar → conferir → amostrar → montar → auditar → testar → PR → conferência final; fonte ou teste falhando vira PR em rascunho e execução vermelha, mesmo sem mudança no `capas.tsv`; a saída da busca fica no resumo; nenhum merge automático; o site continua publicando só de `main` e o HTML versionado; os comandos e opções citados existem. Não executa o GitHub Actions: confere o desenho do fluxo |
| `capa_digital` | A capa que vem dentro do arquivo digital, sem navegador: EPUBs e CBZs de verdade montados pelo teste (índice do pacote, `properties="cover-image"`, `<meta name="cover">` por id e por nome de arquivo, caminhos com `../`, `%20` e acento) e o JavaScript do painel rodando no Node — a capa anunciada escolhida, a primeira imagem do miolo recusada, o SVG e o endereço externo ignorados, o pacote truncado ou em ZIP64 devolvendo nada, e a leitura por fatias conferida (num EPUB de 5,6 MB são lidos poucos KB, nunca o arquivo inteiro); o fluxo da ficha inteiro (a capa só entra em livro sem capa nenhuma, passa pelo reduzidor de 360 × 540, é gravada como capa enviada, e anexar o próprio livro não marca "possui análise"); e a varredura de pasta (o nome sujo reconhecido pelo mapa do inventário, o título exato valendo, a pasta-categoria não casando com nada, e ambíguos e livros já com capa deixados em paz, uma capa por livro e nenhum arquivo anexado); os motivos ditos um a um — "sem capa dentro", "pacote ilegível", "capa fora do pacote", "imagem que não abriu" — e os <guide> e pacotes de uma imagem só do mundo real. Nada de internet, nada de tela de verdade |
| `fluxo_ci` | O CI rápido (`.github/workflows/verificar.yml`) e a publicação condicionada (`.github/workflows/publicar-site.yml`), lidos como arquivo: PR e ramos de trabalho passam pela conferência; geração determinística, sintaxe JS e sete testes sem navegador; só o job de publicação tem permissão de publicar, depois da conferência e apenas em `main`; `runner.temp` fica no passo, não no env do job. Não executa o GitHub Actions nem substitui a validação do YAML |
| `inicio` | Como o painel abre e os dados de exemplo: primeira abertura só com o catálogo; "Ver com dados de exemplo", "Limpar dados de exemplo" e "Recomeçar"; o endereço com `?exemplo=1`; **a saída dos exemplos de fábrica** para quem usava o painel anterior — sem edições, com um e com três livros editados, no computador e no celular, e com o painel que estava no ar antes da mudança (tirado do histórico do Git) |
| `leitura_de_fora` | "Já li" para o livro que não está no acervo (emprestado, de biblioteca, perdido): a ficha da recomendação e a do item da lista de compra oferecem o botão; a leitura conta como "de fora", o livro sai da fila de recomendações e da ordem de compra e a trilha o dá por feito; data e nota opcionais; "Não li" desfaz, também no livro que o catálogo traz como lido; a recomendação lida que vai para a lista de compra e é comprada continua lida; os botões da ficha na largura do celular |
| `opcionais` | Só o título é obrigatório: "Novo livro", "Já tenho", "Comprei", "Já li" e "Terminei hoje" sem data, loja ou valor; o que a ficha, os indicadores, Finanças, o CSV e o backup mostram nesses casos; data futura e valor ilegível recusados |
| `anotacoes` | "Suas anotações" na ficha: comentário (salvo sozinho, limite de tamanho), "possui análise" (à mão e ao anexar; o filtro e a aba "Com anotações"), arquivos (anexar, abrir, baixar, remover; limites de tamanho e de quantidade), capa enviada (reduzida, vale com as capas desligadas, tirar); o que fica no `localStorage` e no IndexedDB; backup com anexos (exportar, importar noutro navegador, backup antigo sem anexos); CSV; celular; página em sandbox |
| `trilhas` | Camadas e trilhas: os grupos de marcadores nos filtros; "Por que ler" na ficha; o painel das trilhas e a ficha de uma trilha (o que tenho, o que li, o que falta); "O que comprar primeiro" e a coluna "Ordem de compra" (a ordem, os motivos, o botão para a lista de compra; a ordem se refaz quando um livro é comprado); "Temas e camadas"; celular |
| `filtros` | Os filtros por marcador, com o que se espera contado direto de `src/catalog.json`: os treze grupos, cada marcador num só, e as dez portas da psicologia; o número de cada botão contra o catálogo, na Visão geral, na Biblioteca e nas Recomendações; o botão apagado (cor e contorno, não transparência) que continua clicável; a soma dentro do grupo e o cruzamento entre grupos, com "ou" e "e" nos filtros ativos; a chave "qualquer um / todos", guardada e mantida ao recarregar; o quadro "Temas e camadas" (as barras não somem; a barra ligada sem livros fica, com zero); a busca de marcador pelo nome completo e pela explicação; **o número do botão contra a lista**, em seis guias com os dados de exemplo — 119 botões clicados, também com um período escolhido; preferências guardadas pelo painel anterior ou estragadas; a chave na folha de filtros do celular; contraste AA do que é novo, nos dois temas |
| `ocultar` | "Ocultar", com o que se espera contado direto de `src/catalog.json` e `src/trilhas.json`: o número de cada opção (3 situações, 4 tipos, 16 eixos e o marcador achado pela busca); o livro oculto fora das tabelas, das abas, dos números dos filtros, da fila, da ordem de compra e das trilhas; o aviso sob a barra, o rodapé, a busca do topo e a ficha; a lista vazia que explica; guardado e resistente à recarga, nas seis guias; "já li" some das listas e continua nos números e gráficos de leitura; regras juntas escondem a união; "mostrar todos", "Limpar tudo" (não mexe) e "Recomeçar" (desfaz); a barra numa linha só em 1366 px e o quadro dentro da janela; o celular; o que veio guardado errado; contraste AA nos dois temas |
| `sinopses` | A sinopse na ficha. Sem navegador: `catalogo/sinopses.tsv` inteiro (cabeçalho, cinco campos, cada linha achada no catálogo, sem repetição); cada sinopse como combinado (duas ou três frases, 140 a 400 caracteres, fonte e data; as duas amostras aprovadas, idênticas); pendência sem sinopse, com o motivo e listada no `ROTEIRO.md`; os lotes 1 a 7 completos (estante, `#top`, recomendações não adquiridas das seções 1 a 5, seções 1 a 16 do catálogo e os 81 digitais citados nas trilhas); o leitor do arquivo avisando de cada erro; `src/sinopses.json` e o painel em dia. Na ficha: a seção no alto, com o texto idêntico ao do arquivo; nada no lugar em livro sem sinopse; a sinopse continua depois de mexer no livro e recarregar, e não é gravada com os dados; contraste nos dois temas e largura no celular |
| `amostragem` | A amostragem dos digitais. O arquivo `catalogo/AMOSTRAGEM.md`: 40 linhas, todas da seção 17 e sem repetição; tema, dificuldade e tamanho idênticos aos do catálogo; todo arquivo citado existe no inventário; o gerador reproduz a tabela com a mesma semente |
| `temas` | Os temas visuais Sem navegador: os três lugares que listam os temas dizem o mesmo e todo tema define as mesmas variáveis do padrão; contraste AA par a par nas variáveis de cada tema; as letras no painel, idênticas aos arquivos de `src/letras`, cada uma com a licença, e nada buscado fora. No navegador: sem escolha, o padrão do sistema, igual ao que era; o quadro "Aparência" com uma amostra fiel de cada tema; escolher troca cores, letra dos títulos (com a fonte de fato carregada) e a cor da barra do navegador; a escolha fica guardada e vale antes de a página aparecer; teclado (setas, Esc, Tab), clique fora e um quadro aberto por vez; o ornamento de cada tema; a rolagem da paleta e a escolha guardada visível no celular; nas seis telas e na ficha, no computador e no celular, nada estoura a largura; a folha de impressão não muda com o tema; tema guardado que não existe; pré-visualização isolada |
| `listas` | "Imprimir" e "Copiar", nas tabelas e nas trilhas: os três botões nas seis tabelas; a folha com as mesmas linhas da tabela (todas as páginas), na mesma ordem, e o cabeçalho com lista, aba, quantidade, ordem, filtros, busca e data; no papel (mídia de impressão emulada) só a folha aparece, preta no branco nos dois temas, com o cabeçalho da tabela repetido e sem linha cortada; **PDF de verdade** gerado pelo navegador: o número de páginas confere com o que o painel estimou, também com a página travada por uma caixa aberta; a página volta ao normal depois (com e sem o aviso do navegador); lista longa pergunta antes; lista vazia só avisa; quadradinho marcado nos lidos e estrela nas prioridades, desenhados; valores só com o olho aberto; ocultos fora, com a nota; a área de transferência recebe o texto esperado, e os dois caminhos de reserva; a folha e o texto de uma trilha; o celular; a pré-visualização isolada (sem imprimir e sem erro) |
| `vistoria` | O catálogo revisto no painel (todo livro com tipo, eixo, dificuldade e extensão; os marcadores novos nos filtros) e **o que acontece com quem já tinha livros editados**: com o painel anterior, tirado do Git, edita oito livros e abre o painel novo — o que não foi mexido acompanha a vistoria, o que foi mexido fica; duas edições que viraram uma linha; a recomendação que mudou de título. Depois, o catálogo muda de novo em quatro livros (só no catálogo, só no painel, nos dois, em nada) |
| `capas_painel` | As capas no painel, com uma lista de capas conhecida: tabela, listas, grade e ficha; capa da Open Library, da Apple Books e posta à mão; imagem que falta (nas duas fontes); a frase que diz a origem e o aviso de outra edição; a capa maior só depois do clique, no tamanho de cada fonte; a grade (a escolha guardada, o cartão que abre a ficha, o que fica salvo); o que o navegador pede, e quando; a chave "Mostrar as capas"; a capa do catálogo não é guardada nem aceita de um backup; endereços inválidos; celular |
| `financas` | A guia Finanças e a navegação: nenhum valor em reais em Visão geral, Biblioteca e Recomendações; indicadores, cartões e tabela de Finanças, com e sem compras; ocultar valores; as seis guias numa linha só no celular (412 a 320 px) e nenhuma guia estourando a largura da tela |
| `func3` … `func8` | Cotações, novo livro, limpar/restaurar exemplos, exportar/importar, períodos (dentro de "Mais filtros"), filtros, Finanças, CSV, dados corrompidos |
| `valores`, `resto` | Valores digitados; excluir livro; período invertido; importação com registros ilegíveis |
| `limpo` | Painel só com o catálogo, sem exemplos — depois de "Limpar dados de exemplo" e como ele abre: indicadores, legendas e estados vazios de todas as guias; a guia Preços sem nenhum livro para cotar (o quadro "Registrar cotação" explica como começar e só vira formulário quando há o que cotar) |
| `foco`, `a11y` | Foco e Tab nas camadas; ids duplicados, nomes acessíveis, rótulos, contraste AA e alvos de toque no celular — em todas as guias, fichas e diálogos. O contraste é medido com a tela assentada, depois do fim das animações de entrada. O tema padrão (claro e escuro) é auditado com os dados de exemplo e só com o catálogo (é onde aparecem os estados vazios e as abas zeradas), no computador e no celular; cada um dos outros temas, no computador com os exemplos e no celular só com o catálogo. Tema novo entra na auditoria sozinho |
| `janela_baixa` | As caixas de diálogo em janela baixa (a de qualquer notebook) e no celular: em oito tamanhos de janela, de 1536 × 745 ao celular deitado, cada caixa — novo livro, editar, seus dados, trilha, cotação, compra — fica inteira na janela, com os botões do rodapé e o X à vista e recebendo o clique, e rola pelo miolo quando o conteúdo não cabe; o mesmo para os botões da ficha, os quadros "Eixo" e "Mais filtros" e a folha de filtros do celular; numa janela de 1366 × 650, adiciona e edita um livro clicando com o mouse |
| `varredura` | Clica em tudo, em todas as visões, no claro, no escuro e no celular, à procura de erros |
| `sandbox` | Página dentro de um iframe isolado (sem `localStorage`): funciona em memória |
| `site` | O painel servido por HTTP, de dentro de uma pasta, como no site: vem inteiro numa única requisição (de fora, só as imagens das capas, pedidas sem dizer de que página vieram), abre sem exemplos — e com eles pelo endereço `?exemplo=1` —, guarda os dados, exporta o backup e importa o que foi feito no arquivo |
| `medir3`, `tabs`, `largo` | Larguras de 2560 a 820 px: colunas das tabelas, quebras e estouros |
| `run1`, `run5` … `run13` | Capturas de tela para conferência visual (só `run7` e `run9` entram no `tudo.py`) |

**Depois de mudar o catálogo, alguns testes precisam de números novos.** `func6`, `limpo`, `posse`, `inicio`,
`opcionais`, `leitura_de_fora`, `financas`, `capas_painel`, `trilhas`, `filtros` e `vistoria` comparam o painel com
contagens do catálogo atual (2.124 livros no acervo, 487 recomendações na fila, 461 com os dados de exemplo etc.).
Quando entrarem livros, rode-os, confira os valores impressos nas linhas `FALHA` e atualize os literais. Os dados de
exemplo são sorteados a partir do catálogo: mudar a dificuldade ou a extensão de um livro da estante muda também os
valores em reais que `func6`, `financas`, `inicio` e `limpo` esperam.

## O que ainda pede conferência

A lista do que só o dono da biblioteca pode responder está em `ROTEIRO.md` (etapas 1, 2 e 4), com a pasta e o nome
exato do arquivo a abrir em cada caso. A mesma lista, sempre em dia, sai em `biblioteca-virtual/RESUMO.md`, na parte
"A verificar". Em resumo:

- **27 linhas com `verificar`** no inventário — 12 arquivos de livros (eram 36) e 15 linhas das pastas de quadrinhos:
  o nome do arquivo não diz o autor, ou é vago demais para identificar a obra sem abri-la. **15 obras continuam sem
  autor** (10 livros que já estavam, mais 1 livro e 4 quadrinhos).
- **A classificação da biblioteca virtual é estimada.** Dificuldade, extensão e temas das 1.910 linhas da seção 17
  saíram do título, do autor e do tipo de obra; nenhum arquivo foi aberto. Pede uma conferência por amostragem.
- **Dúvidas da vistoria** (`catalogo/VISTORIA.md`): dois arquivos de Rafael B. Correa que parecem ser o mesmo livro;
  e em qual dos dois livros de Lovecraft da estante (*Contos* ou *Lovecraft: Medo Clássico*) estão *O Chamado de
  Cthulhu*, *Nas Montanhas da Loucura* e *A Sombra sobre Innsmouth* — e se *O Horror de Dunwich* e *Um Sussurro nas
  Trevas*, que continuam como recomendações, também estão nele.
- **A categorização ainda não foi conferida pelo dono.** `catalogo/ANALISE-DOS-FILTROS.md` diz quanto confiar em cada
  dado e propõe uma conferência por amostragem de 40 livros.
- **3 livros da estante** com `#verificar`: *Noite do Sul* (Érico Veríssimo), *A Arte de Envelhecer* (na prateleira
  consta Irvin D. Yalom) e *Coraline* (HQ ou romance ilustrado?). E **3 recomendações** marcadas desde antes da
  biblioteca virtual.
- As ligações de um arquivo com um livro do catálogo de título diferente (outra tradução, um volume de série) foram
  conferidas; estão listadas no `RESUMO.md`, em "Edições com título diferente do catálogo". Seis recomendações que
  estavam com um título traduzido ao pé da letra passaram a ter o da edição brasileira (ver `catalogo/renomeados.tsv`).
- **Quadrinhos:** as três listagens de HQs foram importadas: 243 quadrinhos e 20 livros em prosa que estavam nas
  mesmas pastas. Onze deles levam `#verificar` (a lista está no `ROTEIRO.md`, etapa 2). O 244º quadrinho é
  *Blackbird*, que estava numa pasta de livros.
- **O que ficou de fora dos quadrinhos:** as edições dentro das 104 pastas de séries (a listagem só traz o nome da
  pasta); a subpasta `Mangás` (em `HQs`), que não tem listagem; quatro arquivos compactados com o nome cortado
  (`BTN - Si______ra`, em três partes, e `Lo_____d - Mo_____no`); duas revistas *Heavy Metal*.
- **Subpastas vazias** (informação do dono da biblioteca): `Revistas` (dentro de `pasta livros`), `Didáticos` e
  `Psicologia Aplicada e Popularização` (dentro de `psicologia`). Aparecem nas listagens como pastas; não há o que
  importar delas.
- **Não são livros** (ficam só no inventário): 12 apostilas, 13 periódicos, 3 artigos e 8 outros (entre eles os quatro
  arquivos compactados e a subpasta sem listagem).
