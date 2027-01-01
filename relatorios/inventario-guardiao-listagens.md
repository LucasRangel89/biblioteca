# Inventário da divergência listagens ↔ inventário (o que trava o guardião)

**Sessão:** branch `arena/9e09c748-biblioteca`, criada de `main` em `195c81c`.
**Data da conferência:** 01/01/2027.
**Regra desta sessão:** nada foi importado, nada foi apagado, nada foi movido. O Google Drive foi usado
só para leitura de presença. Nenhum PR foi mergeado; o #35 continua *draft* e intacto.

Anexos item a item em [`dados/`](dados/), gerados por [`gerar-inventario.py`](gerar-inventario.py).

---

## 0. Resumo para decisão

1. **A divergência não é de 482 livros.** As 482 propostas da `main` são **480 arquivos que já estão
   no inventário** (o importador os trata como novos porque a listagem da pasta ainda usa o nome
   antigo) mais **2 avisos de listagem obsoleta** lidos como se fossem pastas de série de HQ.
   **Nenhum livro novo, nenhuma edição nova.** Anexo `dados/propostas-482.tsv`.

2. **Renomear as 8 listagens antigas não resolve — piora.** Ao passar a valer a listagem com o nome
   canônico, **119 linhas do inventário** deixariam de constar nela e o importador as marcaria
   `ausente`, tirando-as do catálogo. Isso **quebra trilhas**: foi assim que o #34 parou em
   `5. Hamnet | Maggie O'Farrell (0 encontrados)`. Testado em cópia isolada.

3. **A única via não inventiva é regerar as listagens a partir das pastas reais**
   (`python tools/gerar_listagens.py --origem …`, ou `Gerar listagens.bat`), na máquina onde a
   biblioteca vive. É o que remove as três causas de uma vez (§3). Isso é trabalho de Lucas.

4. **O guardião está correto e não foi enfraquecido.** Nesta branch ele se comporta **exatamente como
   na `main`**: passa com o aviso conhecido, e as mesmas 5 falhas antigas continuam nomeadas como
   antigas (§12). Nenhuma verificação foi apagada.

5. **Bloqueio de publicação continua de pé** — e deve continuar, enquanto a divergência existir.

---

## 1. O que o guardião compara

Arquivo: `tools/qa/conferencia_publicacao.py`. Dois modos, os dois rodados pela CI
(`verificar.yml` em PR/ramo e `publicar-site.yml` antes de publicar).

### 1.1 Modo `gerados`

1. Copia o repositório atual para uma pasta temporária (`atual`).
2. Extrai do histórico o commit de referência **`7a586ac0ced6704d0a8ae910a0f8a3017aa6d8e5`**
   (o merge do PR #32, "Trilhas de HQs e híbridas") para `base`.
3. Tira o hash SHA-256 de cada arquivo de **fontes e derivados** nas duas cópias. A lista é fixa:
   - `catalogo/**` — Catálogo Mestre, `trilhas.md`, `capas.tsv`, `sinopses.tsv`, `antes-da-vistoria.tsv`, etc.
   - `biblioteca-virtual/**` — `inventario.tsv`, `listagens/*.txte`, `RESUMO.md`, etc.
   - `src/*.json` — `catalog.json`, `trilhas.json`, `capas.json`, `digitais.json`, …
   - `tools/*.py` — só o primeiro nível (o importador e os geradores; **`tools/qa/` não entra**).
4. Roda `tools/atualizar.py` nas duas cópias (que roda `importar_digital.py` → `build_catalog.py` → `build.py`).
5. Compara o que a importação **mudaria** em cada lado (`db` na referência, `da` no atual).
6. Decide:

| Situação | Resultado |
| --- | --- |
| a importação não muda nada no atual | ✅ `Importação conferida: nenhum dado mudaria.` |
| muda, e o atual é **idêntico** à referência | ⚠️ aviso conhecido, segue |
| muda, e o atual **difere** da referência | ⛔ **bloqueia** |
| muda de forma **diferente** da referência | ⛔ **bloqueia** |

7. Só depois disso reconstrói os derivados (`build_catalog.py`, `build.py`) no repositório real, e a
   CI roda `git diff --exit-code` para exigir que os gerados versionados estejam em dia.

**Em uma frase:** enquanto existir divergência entre listagens e inventário, *qualquer* mudança de
dado é bloqueada — porque o guardião não tem como distinguir "mudança legítima" de "mudança causada
pela divergência".

### 1.2 Modo `testes`

Roda cada teste rápido pedido na CI. Um teste que falha **não bloqueia só por falhar**: ele bloqueia se
a falha for *nova ou diferente*. A falha é aceita como conhecida só quando, ao mesmo tempo:

- os dados (`catalogo/`, `biblioteca-virtual/`, `src/*.json`) são **idênticos** aos de `7a586ac`;
- os auxiliares de `tools/qa/` são idênticos;
- o próprio arquivo do teste é idêntico;
- a execução na referência **também falha**;
- a assinatura da falha (código de saída + linhas de falha) é **exatamente a mesma**.

O aviso imprime `Não é uma verificação aprovada.` — ou seja: a falha é tolerada, não absolvida.

> Consequência importante: como a cláusula "dados idênticos" é falsa em qualquer branch que mexa em
> dados, **todo teste que já falhava na base passa a contar como falha nova**. É por isso que o #34 e
> o #35 aparecem com as 5 falhas antigas "reprovadas" (§12).

---

## 2. Ponto de partida desta sessão (Passo 0)

### 2.1 Branch

```
$ git status -sb
## arena/9e09c748-biblioteca
$ git log --oneline -1
195c81c Merge pull request #33 from LucasRangel89/arena/bc8c29d2-biblioteca
```

Branch nova, criada de `main` (`195c81c`). **Não** é a branch do #35 (`arena/399fb28b-biblioteca`).
Os PRs #34 (`faxina-2026-12-23`, head `17efdd5`) e #35 (`arena/399fb28b-biblioteca`, head `e393100`)
foram lidos apenas por `git fetch`/`git show` e por clones isolados em `/tmp` — nenhum checkout,
nenhum commit, nenhuma alteração.

Ressalva registrada: o clone inicial era **raso** e não continha `7a586ac`; foi feito
`git fetch origin main --depth=500` para que o guardião pudesse localizar a referência. Sem isso o
guardião aborta com *"Não foi possível ler o commit de referência."*

### 2.2 Google Drive

**Conectado e validado** (`validate_credential` → sucesso). Usado só para leitura de presença:
listagem de pastas e busca por nome. **Nada foi movido, apagado ou renomeado no Drive.**

Estrutura real observada no Drive:

```
Biblioteca
├── Ficção e Literatura
│   ├── Clássicos & Épicos            ├── Poesia
│   ├── Contos & Crônicas             ├── Suspense & Thriller
│   ├── Fantasia                      ├── Terror & Horror
│   ├── Ficção Científica             └── Literatura Contemporânea & Estrangeira
│   └── Ficção de Guerra & Histórica
├── HQs e Graphic Novels
├── Não Ficção            (13 pastas: Artes e Cultura, Autoconhecimento…, Biografias…, Ciências,
│                          Filosofia, História, Negócios…, Psicologia, Religião…,
│                          Sobrevivencialismo, Sociedade e Política, Sociologia e Antropologia,
│                          Tecnologia e Informação)
├── Revistas
└── Tecnologia e Informação
```

**Não existe nenhuma pasta com "revisar" no nome.** Isso é decisivo para os números históricos (§5).

### 2.3 Resultado exato na `main`, sem alterar nada

```
$ python3 tools/qa/conferencia_publicacao.py gerados
AVISO CONHECIDO: O importador já modificaria o inventário e o catálogo em 7a586ac.
                 A divergência é idêntica; a publicação usará os dados atuais, sem importar.
2654 livros -> src/catalog.json …
Biblioteca_Lucas_Dashboard.html  1669 KB  (2654 livros, 1582 capas, …)
EXIT=0
```

`git status --porcelain` vazio antes e depois → os gerados versionados estão em dia.

### 2.4 Comparação com os PRs (sem tocar neles)

| | `main` `195c81c` | PR #34 `17efdd5` | PR #35 `e393100` |
| --- | --- | --- | --- |
| `conferencia_publicacao.py gerados` | ✅ 0 (aviso conhecido) | ⛔ 1 — `Trilhas inválidas; nenhum arquivo foi gravado: item sem correspondência única no catálogo: 5. Hamnet \| Maggie O'Farrell (0 encontrados)` | ⛔ 1 — `A importação produziria mudanças novas ou os dados mudaram desde a referência` |
| `conferencia_publicacao.py testes …` | ✅ 0 (5 falhas conhecidas) | ⛔ 1 (6 conjuntos) | ⛔ 1 (5 conjuntos) |

Reprodução fiel do relato: **o #34 não falha por dado divergente apenas — ele nem consegue rodar o
importador**, porque a faxina mexe nas listagens `(revisar)` e derruba o `Hamnet`, que é item da
trilha 38. O #35 falha pelo motivo "puro": mudou dado e a divergência de 482 continua lá.

---

## 3. A causa raiz, em três componentes independentes

### Componente A — 8 listagens com o nome de pasta anterior à reorganização

O inventário da `main` usa o nome **novo** da pasta (o do Drive, pós-PR #31). A listagem da mesma
pasta ainda tem o nome **antigo** (o da pasta no PC, de onde `gerar_listagens.py` copia). O importador
casa linha por *par (pasta, arquivo)*; como a pasta não bate, ele vê **todo arquivo daquela pasta como
novo** e propõe reinseri-lo:

| Listagem (nome antigo) | Pasta no inventário | linhas na listagem | linhas no inventário |
| --- | --- | ---: | ---: |
| `HQs.txte` | `HQs e Graphic Novels` | 242 | 342 |
| `Contos e cronicas.txte` | `Contos & Crônicas` | 105 | 108 |
| `ficcao de guerra e historica.txte` | `Ficção de Guerra & Histórica` | 47 | 58 |
| `suspense e thriller.txte` | `Suspense & Thriller` | 35 | 37 |
| `Terror e horror.txte` | `Terror & Horror` | 20 | 20 |
| `fisica e astronomia.txte` | `Física & Astronomia` | 21 | 24 |
| `behaviorismo.txte` | `Behaviorismo` | 5 | 5 |
| `poesia.txte` | `Poesia` | 5 | 5 |

O importador reporta essas 8 pastas como *"Atenção: sem listagem para Behaviorismo, Contos & Crônicas,
Ficção de Guerra & Histórica, Física & Astronomia, HQs e Graphic Novels, Poesia, Suspense & Thriller,
Terror & Horror."* — e, como "pasta sem listagem não empresta nem pede linha", as 119 linhas a mais
ficam invisíveis: não viram `ausente`, e o problema não aparece como erro.

### Componente B — 2 listagens obsoletas dentro de nomes de pasta de HQ

`novashqs.txte` e `novasHQSS.txte` têm 109 bytes, só o aviso de obsolescência. Como `novashqs` e
`novasHQSS` estão em `PASTAS_HQ`, o importador trata cada linha (o próprio aviso) como **nome de
subpasta de série** e cria duas séries fantasma:

```
| 2026). Substituída Pelas Listagens Novas; Pode Ser Apagada. | (autor não informado) | #HQ … |
```

É o par que o relato anterior identificou como "2 avisos interpretados incorretamente como pastas de HQ".
Confirmado: é exatamente isso, e são só esses dois.

### Componente C — conteúdo desatualizado e pastas que já não existem

- Das 8 pastas do componente A, **119 linhas do inventário não estão na listagem** (§6).
- As 3 pastas `…(revisar)` do inventário **não existem mais no Drive**, e concentram **201 linhas** (§7).
- O Drive tem arquivos duplicados de nome no mesmo diretório (ex.: `Bohr e a Teoria Quantica em 90  -
  Paul Strathern.pdf` aparece duas vezes em `Física & Astronomia`). Nome de arquivo **não é chave única**
  no Drive — o que explica a existência de linhas `duplicada` no vocabulário do importador.

---

## 4. As 482 propostas, classificadas

Anexo: [`dados/propostas-482.tsv`](dados/propostas-482.tsv) — uma linha por proposta, com pasta da
listagem, caminho completo do arquivo, a pasta onde o inventário já descreve o mesmo arquivo e o
título/ autor deduzidos.

| Classe | Quantas |
| --- | ---: |
| **Duplicata** — o arquivo já está no inventário, com outro nome de pasta (componente A) | **480** |
| **Aviso de listagem obsoleta lido como pasta de HQ** (componente B) — não é arquivo | **2** |
| Livro distinto ainda não catalogado | **0** |
| Edição diferente da mesma obra | **0** |
| Arquivo fora de escopo | **0** |
| Dúvida que precisa de decisão de Lucas | **0** |

Distribuição das 480 duplicatas pelo mapa de renomeação:

| Pasta onde o inventário já tem o arquivo | Pasta que a listagem declara | Arquivos |
| --- | --- | ---: |
| `HQs e Graphic Novels` | `HQs` | 242 |
| `Contos & Crônicas` | `Contos e cronicas` | 104 |
| `Ficção de Guerra & Histórica` | `ficcao de guerra e historica` | 47 |
| `Suspense & Thriller` | `suspense e thriller` | 35 |
| `Física & Astronomia` | `fisica e astronomia` | 21 |
| `Terror & Horror` | `Terror e horror` | 20 |
| `Behaviorismo` | `behaviorismo` | 5 |
| `Poesia` | `poesia` | 5 |
| `Autoconhecimento & Desenvolvimento Pessoal` | `Contos e cronicas` | 1 |

**Verificação de escopo:** nenhum dos 480 é livro novo. A prova é que o par (título, autor) de cada um
já resolve para uma linha existente do catálogo — por isso, se as 482 fossem importadas, o catálogo
passaria de 2.654 para 2.743 itens, mas **as 480 duplicatas não acrescentariam obra alguma**: só
repetiriam linhas de arquivo no inventário. Não importamos nada (§13).

**Verificação negativa exigida pelo pedido:** os 4 arquivos fora do lote —
*Quarto de Despejo*, *Stonehenge*, *Antropologia e Imagem* e *Os Números* — **não aparecem entre as
482**. `Stonehenge`, `Antropologia e Imagem` e *Os Números Não Mentem* já têm linha no inventário; o
caso de *Antropologia e Imagem* está detalhado em §9.

---

## 5. Reconciliação dos números históricos

Todos os números nasceram de conferências e commits diferentes. Nenhum é "erro": eles contam coisas
diferentes.

| Número | De onde nasceu | O que conta exatamente | Por que difere dos outros |
| --- | --- | --- | --- |
| **102** | `FAXINA-2026-12-23.md` (PR #34), trava 3 | Livros **que estão no Drive e não estão no catálogo**, na conferência de 21/12/2026. Quebra: Sobrevivencialismo 39, Gnose 21, RAMATIS 10, Sociologia e Antropologia 7, Sedução e Relacionamentos 5, raiz 3, demais 17 | É o único número **de livros fora do catálogo**. Os outros contam linhas de inventário, arquivos ou propostas |
| **109** | Mensagem do commit `17efdd5` do #34 | Arquivos **efetivamente acrescentados às listagens** naquela branch ("exclui plano polícia penal HTML; poesia pendente") | 102 era a estimativa da conferência; 109 é o que foi para as listagens depois de excluir o HTML e resolver pendências |
| **111** | `FAXINA-2026-12-23.md`, e conferido no inventário do #34 | Linhas de inventário marcadas `faltante` | 111 linhas → **109 pares** (`pasta, arquivo`), porque o box Kingsbridge são 3 linhas apontando 1 arquivo (−2) |
| **109 pares** | idem | Pares `(pasta, arquivo)` distintos entre as 111 linhas | 111 − 2 (Kingsbridge 3 linhas → 1 par) = 109 |
| **2 duplicada** | idem | `Sono - Haruki Murakami.epub` e `Um Conto às Avessas de A Bela e a Fera - Liz Braswell.epub` | Já havia linha classificada do mesmo arquivo na pasta de destino; a linha antiga sai do catálogo |
| **482** | `importar_digital.py --conferir` na `main` | Propostas **do importador** | 480 duplicatas de nome de pasta + 2 avisos lidos como pasta de HQ. **Nada disso é livro novo** |
| **606** | Simulação em memória do #34 | Propostas do importador **na branch do #34** | 606 = 495 duplicatas de nome de pasta + 111 arquivos que a branch de fato acrescentou às listagens. Não inclui as 2 fantasma (a branch mexeu nas listagens) |
| **607** | idem, com a mudança de pasta | 606 + **1 movido** | `Sono - Haruki Murakami.epub` mudou de `Ficção e Literatura (revisar)` para `Contos e cronicas`. É a "possível mudança de pasta" do relato — e é o mesmo arquivo que virou `duplicada` |
| **28** | `find -size 109c` | Arquivos em `biblioteca-virtual/listagens/` com 109 bytes, todos com o mesmo SHA-256 | Nenhum tem zero bytes. Cada um contém só o aviso de obsolescência (§11) |
| **201** | inventário da `main` | Linhas cuja pasta tem "revisar" no nome: `Livros (revisar)` 170 + `Não Ficção (revisar)` 23 + `Ficção e Literatura (revisar)` 8 | É o universo que o #34 chamou de "201 linhas resolvidas": 88 reclassificadas + 2 `duplicada` + 111 `faltante` = 201. Bate exatamente |
| **119** | esta sessão | Linhas do inventário nas 8 pastas canônicas que **a listagem de mesmo nome não contém** | Número novo. Não existia antes porque, sem a listagem com o nome certo, essas linhas não eram conferidas de modo algum (§6) |

### 5.1 Como 606 e 482 se relacionam

```
main  ......482 = 480 duplicatas de nome de pasta + 2 avisos fantasma
#34   ......606 = 495 duplicatas de nome de pasta + 111 arquivos novos de verdade
                   (495 = 480 + 15, porque o #34 também acrescentou 15 linhas às listagens de nome antigo)
             +607 com 1 mudança de pasta (Sono)
```

---

## 6. Os 119 pares que faltam nas listagens — e o estado no Drive

Anexo: [`dados/faltantes-listagem-119.tsv`](dados/faltantes-listagem-119.tsv).

Para cada pasta canônica, comparamos os pares `(pasta, arquivo)` do inventário com os que a listagem
de mesmo nome produziria:

| Pasta | Linhas na listagem | Linhas no inventário | Fora da listagem |
| --- | ---: | ---: | ---: |
| `HQs e Graphic Novels` | 242 | 342 | **100** |
| `Ficção de Guerra & Histórica` | 47 | 58 | **11** |
| `Contos & Crônicas` | 105 | 108 | **3** |
| `Física & Astronomia` | 21 | 24 | **3** |
| `Suspense & Thriller` | 35 | 37 | **2** |
| `Behaviorismo` | 5 | 5 | 0 |
| `Poesia` | 5 | 5 | 0 |
| `Terror & Horror` | 20 | 20 | 0 |
| **Total** | | | **119** |

Observação de mão única: em todas as 8 pastas, **toda linha da listagem existe no inventário**
(nenhuma sobra). Ou seja, a listagem é subconjunto estrito do inventário — ela está atrasada, não
adiantada.

### 6.1 Estado atual no Drive (01/01/2027)

Conferência por nome exato, uma a uma, mais a contagem de arquivos de cada pasta:

| Pasta | Arquivos no Drive hoje | Conferidos | Resultado |
| --- | ---: | ---: | --- |
| `Contos & Crônicas` | 107 | 3 | **3 presentes** |
| `Ficção de Guerra & Histórica` | 71 | 11 | **11 presentes** |
| `Física & Astronomia` | 54 | 3 | **3 presentes** |
| `Suspense & Thriller` | 44 | 2 | **2 presentes** |
| `HQs e Graphic Novels` (topo) | 5 | 6 | 1 presente na pasta esperada, 4 presentes **dentro de subpastas de série**, **1 ausente** |

Total: **20 presentes na pasta esperada**, **4 presentes em subpasta**, **1 ausente**, **94 não verificados**.

- **As 19 "faltantes" das 5 pastas de livro conferidas estão todas no Drive** (3 + 11 + 3 + 2). A
  listagem está simplesmente atrasada. Marcar qualquer uma delas `faltante` seria remover do catálogo
  um livro que existe.
- **O caso `A Chegada (The Arrival)` (Shaun Tan) é o único ausente confirmado.** Nenhum arquivo com
  esse nome no Drive. É a linha que rompe a trilha 33 (§8) quando é marcada `ausente`.
- **As 94 restantes de HQs não foram verificadas uma a uma** nesta sessão. A amostra mostra o padrão:
  `A Fome e o Crepúsculo #01–#03` e `1984 – Edição em quadrinhos` existem, mas **dentro da subpasta da
  série**, enquanto o inventário as registra no primeiro nível (`HQs e Graphic Novels`). É falta de
  subpasta no campo `pasta`, não arquivo desaparecido.

**Conclusão do §6:** o componente C não é "arquivo sumiu". É **listagem atrasada + caminho de subpasta
faltando no inventário**. As duas correções são de dados, verificáveis, e nenhuma delas autoriza apagar
linha.

---

## 7. Os 111 `faltante` / 109 pares do PR #34

Anexos: [`dados/faltante-pr34-111.tsv`](dados/faltante-pr34-111.tsv) e
[`dados/duplicada-pr34-2.tsv`](dados/duplicada-pr34-2.tsv).

Composição: `Livros (revisar)` 82 + `Não Ficção (revisar)` 23 + `Ficção e Literatura (revisar)` 6 = 111
linhas; 109 pares distintos; 2 linhas `duplicada`.

### 7.1 Por que esses três números não descrevem o estado atual

As 3 pastas `(revisar)` **não existem mais no Drive**. O #34 as esvaziou para que o importador não as
visse "presentes", e marcou as linhas `faltante` com base na conferência de **21/12/2026** — anterior à
mesclagem de 22/12, como a própria `FAXINA-2026-12-23.md` registra na trava 1.

### 7.2 Reconferência de hoje (amostra de 8 das 111, por nome no Drive)

| Linha `faltante` | Resultado hoje |
| --- | --- |
| `A enchente (Michael McDowel) …` | **presente** em `Terror & Horror` |
| `Civilizações (Laurent Binet) …` | **presente** em `Ficção Científica` |
| `O Dia das Trifides (John Wyndham) …` | **presente** em `Ficção Científica` |
| `Alienação e liberdade (Frantz Fanon) …` | **presente** em `Psicologia`, com outro nome de arquivo |
| `Mal-estar na atualidade (Joel Birman) …` | **presente**, com outro nome de arquivo |
| `Hamnet (Maggie OFarrell) …` | **presente** em `Ficção de Guerra & Histórica` |
| `A análise e o arquivo (Elisabeth Roudinesco) …` | ausente |
| `Protocolo zero (Anthony McCarten) …` | ausente |
| `Lágrimas de aço (S.A. Cosby) …` | ausente |

**6 de 9 conferidas estão no Drive.** A `FAXINA` já previa esse risco ("se algum arquivo apareceu no
Drive depois, ele não é faltante"), e ele se confirmou. Portanto:

> **A lista de 111 `faltante` não pode ser importada como está.** Ela removeria do catálogo obras que
> existem — inclusive o `Hamnet`, que sustenta a trilha 38. As **103 linhas restantes ficam como
> "não verificadas"** nesta sessão; nenhuma foi alterada.

O caminho correto é o que a trava 1 já aponta: **regerar a listagem da pasta onde o arquivo está** — o
importador tira `faltante` sozinho (`sincronizar` remove `faltante` quando o par reaparece).

### 7.3 `Kingsbridge` e `Artur`

Os dois boxes são os casos em que uma linha do inventário é um arquivo só e o catálogo tem vários
volumes. O #34 registra "Kingsbridge são 3 linhas de 1 arquivo", o que explica a diferença 111 → 109.
O painel já avisa hoje que dois nomes de arquivo pertencem a mais de uma linha do catálogo e ficam fora
do mapa de reconhecimento:

```
box as cronicas de artur (edicao de colecionador) (bernard cornwell) …
box trilogia kingsbridge os pilares da terra • mundo sem fim • coluna de fogo (ken follett) …
```

Esses dois nomes são **ambíguos por construção** e não devem ser resolvidos por busca global de nome.
Conferência volume a volume fica pendente da lista aprovada (§14, decisão D3).

---

## 8. O caso `Hamnet` na trilha

### 8.1 O que não resolve, exatamente

- **Trilha:** `## 38. Catedrais e Cortes: o romance histórico que sobe de nível`
  (`#trilha-catedrais-e-cortes`), em `catalogo/trilhas.md` linha 640.
- **Referência que não resolve:** item **`5. Hamnet | Maggie O'Farrell`**.
- **Item esperado:** a linha do catálogo `| Hamnet | Maggie O'Farrell | #F #romance-historico
  #renascimento #d2 #e2 #tenho-digital #trilha-catedrais-e-cortes |` (linha 1410 do Catálogo Mestre).
- **Arquivo:** `biblioteca-virtual/inventario.tsv` linha 1573 —
  `Livros (revisar)` / `Hamnet (Maggie OFarrell) (z-library.sk, 1lib.sk, z-lib.sk).epub`.
- **Erro reproduzido (cópia isolada do #34):**
  `Trilhas inválidas; nenhum arquivo foi gravado: item sem correspondência única no catálogo: 5. Hamnet | Maggie O'Farrell (0 encontrados)`.

### 8.2 Mecanismo

1. A única linha que dá `#tenho-digital` ao *Hamnet* é a do arquivo em `Livros (revisar)`.
2. O #34 esvaziou `Livros (revisar).txte` e marcou essa linha `faltante`.
3. `faltante` passou a valer como "sem arquivo" (`sem_arquivo()`), então a obra saiu do catálogo.
4. `sincronizar_trilhas` não acha `Hamnet` e aborta **antes de gravar qualquer arquivo** — o que é o
   comportamento seguro correto.
5. No Drive, o arquivo **existe**, em `Ficção de Guerra & Histórica`.

### 8.3 Correção mínima proposta (não aplicada)

Não inventar livro, não apagar a referência. Em ordem:

1. **Não marcar `Hamnet` como `faltante`.** O arquivo existe.
2. Regerar a listagem da pasta de destino (`Ficção de Guerra & Histórica`) para que ela inclua
   `Hamnet (Maggie OFarrell) (z-library.sk, 1lib.sk, z-lib.sk).epub` e ajustar a coluna `pasta` da
   linha 1573 do inventário para essa pasta. Com isso o par casa e a obra volta ao catálogo sozinha.
3. Enquanto a listagem não for regerada, a alternativa mínima é **remover `faltante` da linha 1573** e
   deixar a linha como estava na `main` — o que devolve o catálogo ao estado atual, sem tocar em
   `trilhas.md`.

Nenhuma das duas enfraquece o guardião: as duas são mudança de dado com a divergência ainda aberta e
por isso continuam bloqueadas até o §3 ser resolvido.

### 8.4 Por que `A Chegada` é o mesmo caso (e o próximo a estourar)

`3. A Chegada | Shaun Tan` (trilha 33, `Quadrinhos para Gente Grande`) tem exatamente a mesma
dependência: a linha do catálogo existe só por causa do arquivo digital, e o arquivo **é o único
ausente confirmado no Drive**. Se a listagem de HQ passar a valer com o nome canônico antes de essa
linha ser resolvida, o erro será
`item sem correspondência única no catálogo: 3. A Chegada | Shaun Tan (0 encontrados)` — reproduzido
em cópia isolada nesta sessão.

---

## 9. `Antropologia e Imagem` — fora de escopo, proibido associar/importar

Arquivo que o #34 acrescentou a `Sociologia e Antropologia.txte`:

```
Sociologia e Antropologia/Antropologia e Imagem - Col. Ciências Sociais Passo-a-passo - Andrea Barbosa.epub
```

- **Já existe outra linha para a obra:** `inventario.tsv` linha 2540 —
  `Sociologia e Antropologia` / `Antropologia e Imagem - Andrea Barbosa.epub` — `Antropologia e Imagem`
  · Andrea Barbosa · eixo 12 · NF · `antropologia arte introducao BR d2 e1`.
- **Não aparece entre as 482 propostas** (verificado): o arquivo acrescentado pelo #34 é um segundo
  arquivo, com nome diferente, e não tem linha no inventário. Se fosse importado, criaria **um segundo
  arquivo para a mesma obra** ou uma obra duplicada.
- **Registro formal:** este arquivo está **proibido de ser associado ou importado nesta tarefa**. Não
  foi tocado.

---

## 10. `Rabo de Baleia` e a codificação CP850

### 10.1 O que está provado

| Fato | Evidência |
| --- | --- |
| A obra **já está no catálogo** | `| Rabo de Baleia | Alice Sant'Anna | … #tenho-digital … |` |
| A obra **já está no inventário** | linha 1781: `Poesia` / `Rabo de Baleia (Alice Sant'Anna) (Z-Library).epub` — eixo 8 · poesia · `contemporaneo BR d2 e1` |
| O arquivo **aparece na listagem `poesia.txte`** | a listagem `poesia.txte` (347 bytes) o contém |
| `poesia.txte` **não decodifica em UTF-8 e decodifica em CP850** | testado arquivo a arquivo |
| A listagem é **arquivo regular, não symlink** | `find`/`ls` |
| O arquivo **entra nas 482 propostas** | a proposta é `pasta: 'poesia'`, `arquivo: "Rabo de Baleia (Alice Sant'Anna) (Z-Library).epub"` |

Codificação por listagem (as três informadas no relato anterior, confirmadas, mais uma):

| Listagem | UTF-8 | CP850 |
| --- | --- | --- |
| `poesia.txte` | não decodifica | **decodifica** |
| `Contos e cronicas.txte` | não decodifica | **decodifica** |
| `Terror e horror.txte` | não decodifica | **decodifica** |
| `HQs.txte` | decodifica | decodifica |

Isso é coerente com `gerar_listagens.py`, que **grava em CP850/CRLF** e só usa UTF-8 quando um nome não
cabe no CP850. Não é anomalia: é o formato esperado.

### 10.2 O que continua dúvida

- **A proposta de `Rabo de Baleia` é a mesma linha 1781, não uma edição nova.** A diferença é só
  `poesia` (listagem) × `Poesia` (inventário) — componente A, diferença de caixa. **Não há nenhuma
  evidência de edição diferente**, e esta sessão **não cria edição nova**.
- O "arquivo pendente" mencionado no relato anterior **não foi identificado como um segundo arquivo**.
  Se existir um segundo arquivo de *Rabo de Baleia* na pasta `Poesia` do Drive, ele não foi verificado
  nesta sessão (marcado **não verificado**).
- `HQs.txte` decodificar em UTF-8 **não** prova que todas as listagens sejam UTF-8: ele simplesmente
  não tem caractere fora do ASCII. A decodificação efetiva do importador (`utf-8-sig`, depois `cp850`)
  está correta para os dois casos.

---

## 11. As 28 listagens de 109 bytes

Anexo: [`dados/listagens-obsoletas-28.tsv`](dados/listagens-obsoletas-28.tsv) — com caminho, tamanho e
SHA-256.

**Conteúdo idêntico nas 28, confirmado por hash** (um único SHA-256,
`88ec8c09d47e127ccf84bfae83523b1e528ca6738de5b8619b8a3deebca82346`, repetido 28 vezes):

```
# Listagem obsoleta (estrutura anterior a 20/12/2026). Substituída pelas listagens novas; pode ser apagada.
```

Nenhuma tem zero bytes. São 28 arquivos em `biblioteca-virtual/listagens/`:

1. `I.A.txte`
2. `Neurociencias e psicologia biologica.txte`
3. `Religiao espiritualidade e mitologia.txte`
4. `Sociedade e politica.txte`
5. `artes e cultura.txte`
6. `autoconhecimento e desenvolvimento pessoal.txte`
7. `avaliacao psicologica e psicometria.txte`
8. `ciencias.txte`
9. `classicos e epicos.txte`
10. `ficcao cientifica e fantasia.txte`
11. `historia fundamentos e introducoes psico.txte`
12. `historia.txte`
13. `literatura contemporanea e estrangeira.txte`
14. `nao ficcao.txte`
15. `novasHQSS.txte`
16. `novashqs.txte`
17. `o livro d.txte`
18. `pasta ficcao e literatura.txte`
19. `pasta livros.txte`
20. `psicanalise.txte`
21. `psico cognitivo comportamental.txte`
22. `psico humanista e fenomenologica.txte`
23. `psicologia analitica.txte`
24. `psicologia clinica e psicopatologia.txte`
25. `psicologia social e cultural.txte`
26. `psicologia.txte`
27. `sociologia e antropologia.txte`
28. `tecnologia e informacao.txte`

**Situação: nenhuma foi apagada.** A exclusão fica **proposta**, aguardando aprovação de Lucas, item a
item, em um único commit (§14, decisão D2).

Observações que importam para a exclusão:

- **26 delas são inofensivas ao importador** (não são pastas de HQ nem têm linha com extensão de livro).
- **`novashqs.txte` e `novasHQSS.txte` não são inofensivas**: são as duas que geram as séries fantasma do
  componente B. Excluí-las é a única forma, sem tocar em código, de zerar as 2 propostas fantasma.
- Cada uma tem um "par" com o nome novo e conteúdo real (ex.: `ciencias.txte` obsoleto ×
  `Ciências.txte` com 118 linhas). Apagar a obsoleta **não apaga conteúdo**.
- Em filesystem **case-insensitive** (Windows) `psicologia.txte` e `Psicologia.txte` **colidem**. Isso
  não afeta o repositório Linux nem o CI, mas afeta quem clonar no Windows — argumento a favor de
  remover as obsoletas em vez de conviver com elas.

---

## 12. Testes: antes e depois, e classificação de cada diferença

Anexo: [`dados/testes-antes-depois.tsv`](dados/testes-antes-depois.tsv).

### 12.1 Matriz (cópia isolada de cada estado; nenhum PR alterado)

| Conjunto | `main` | PR #34 | PR #35 | Classificação |
| --- | --- | --- | --- | --- |
| `importador` | falha | falha | falha | **falha preexistente** (idêntica nas três) |
| `gerar_listagens` | ok | ok | ok | — |
| `busca_capas` | **2 erros** | **5 erros** | 2 erros | 2 preexistentes + **3 novas no #34** |
| `auditoria_capas` | falha | falha, com 2655 livros | falha | preexistente; no #34 muda o número (derivado atrasado) |
| `fluxo_capas` | falha | falha | falha | **falha preexistente** |
| `capa_digital` | ok | ok | ok | — |
| `fluxo_ci` | ok | ok | ok | — |
| `amostragem` | falha (2) | falha (2) | falha (2) | **falha preexistente**; no #34/#35 é reclassificada como "nova" só pela regra "dados mudaram" |
| `trilhas_integridade` | **ok** | **falha** | ok | **exclusiva do #34** |
| `conferencia_publicacao_test` | ok | ok | ok | — |

### 12.2 Os cinco conjuntos que falham na `main` e no #35

São **os mesmos cinco, falha a falha, com assinatura idêntica**: `importador`, `busca_capas`,
`auditoria_capas`, `fluxo_capas`, `amostragem`.

Assinaturas na `main` (as mesmas na referência `7a586ac`, por isso o guardião as aceita como conhecidas):

- `importador`: 7 verificações falham, a primeira é `FALHOU rodar de novo não muda nada`; e o script
  termina com `Trilhas inválidas … 9. Introdução a Jacques Lacan | Vladimir Safatle (0 encontrados)`.
  A causa é a mesma da §3: o inventário e as listagens não fecham.
- `busca_capas` — `ERROS: 2`: `capas.tsv: toda linha é de um livro do catálogo` e `capas.tsv: está na
  ordem do catálogo, sem linhas de livros que saíram`.
- `auditoria_capas` — `ERROS: 1`: `catalogo/capas-revisao.md está em dia`.
- `fluxo_capas` — `ERROS: 1`: `a auditoria que o robô roda passa no repositório como ele está`.
- `amostragem` — `FALHAS: ['o rodapé diz o total de digitais de hoje', 'rodar de novo com a mesma
  semente reproduz o arquivo']`.

**No #35 não há falha nova de teste.** Os cinco aparecem como "novas" apenas porque o #35 muda dados,
e a regra do guardião exige dados idênticos para reconhecer uma falha como antiga. Classificação:
**falha preexistente mascarada pela regra**, não regressão do #35.

### 12.3 As duas diferenças que o relato mandou investigar

**(a) Por que `busca_capas` vai de 2 para 5 erros no #34.** Os 3 erros a mais:

1. `FALHOU src/capas.json está em dia com catalogo/capas.tsv (se falhar: python tools/atualizar.py)`
2. `FALHOU src/capas-fontes.json está em dia com catalogo/capas.tsv (se falhar: python tools/atualizar.py)`
3. `FALHOU uma letra por livro, e 0 exatamente em quem está sem capa — (2655, 1069)`

**Classificação: efeito esperado da faxina, não regressão de lógica.** O #34 mexeu nas fontes
(inventário, listagens, Catálogo Mestre, `capas.tsv`) e **não regenerou os derivados**. Prova direta:
o Catálogo Mestre do #34 tem **2655** linhas pelo `parse`, mas `src/catalog.json` tem **2654** — o
derivado é anterior à edição. `python tools/atualizar.py` (fluxo oficial) resolve; nenhuma verificação
precisa ser afrouxada. A própria `FAXINA-2026-12-23.md` lista isso como trava 2.

**(b) Por que `trilhas_integridade` falha só no #34.** O teste exige
`ler_trilhas(parse(Catálogo Mestre)) == src/trilhas.json`. Rodando a comparação:

```
trilhas.json: 82   calculado: 82   avisos: []
DIFERE na trilha 1 — "Antes da Palavra: neandertais, origens e o que nos fez humanos"
  item 9: calculado 530 | gravado 529
```

**Classificação: derivado atrasado no #34, mesma causa de (a).** Os índices de item guardados em
`src/trilhas.json` deslocaram em 1 porque o Catálogo Mestre ganhou uma linha antes da posição 529.
Não é perda de item nem de ordem: o número de trilhas e de itens continua 82 e 713 (o teste imprime
`OK: 82 trilhas e 713 itens` na `main` e no #35). Regenerando `src/trilhas.json` pelo fluxo oficial, o
teste passa.

### 12.4 Nenhuma alteração de teste ou de guardião nesta sessão

`git status` desta branch toca **apenas** `relatorios/`. `tools/qa/conferencia_publicacao.py`,
`tools/qa/*.py`, `.github/workflows/*` e todos os testes estão **byte a byte iguais aos da `main`**.
Nenhuma verificação foi removida, afrouxada ou contornada.

---

## 13. Cobertura antes e depois

Anexo: [`dados/cobertura.tsv`](dados/cobertura.tsv).

| Estado | Itens | Trilhas | Itens em ao menos uma trilha | Itens fora de todas |
| --- | ---: | ---: | ---: | ---: |
| **`main` (`195c81c`)** | 2.654 | 82 | 617 | 2.037 |
| **PR #34 (`17efdd5`)** | 2.654 em `src/catalog.json` (2.655 no Catálogo Mestre — derivado atrasado) | 82 | 617 | 2.037 |
| **PR #35 (`e393100`)** | 2.696 | 90 | 718 | 1.978 |
| **Esta branch** | **2.654** | **82** | **617** | **2.037** |
| Previsão se as 482 fossem importadas | 2.743 | — | — | — |
| Previsão se as 606 do #34 fossem importadas | — | — | — | — |

Leitura honesta:

- **Esta branch não muda cobertura: 2.654 / 82 / 617 / 2.037, exatamente a `main`.** É intencional —
  a sessão é de inventário, não de importação.
- Os **2.743** são previsão do importador, **não** ganho de acervo: as 480 duplicatas não trazem obra
  nova (§4). Importá-las inflaria o inventário sem acrescentar um único livro.
- **Nenhuma promessa de publicação.** Enquanto o §3 estiver aberto, o guardião bloqueia — e deve bloquear.

---

## 14. Ordem segura de integração (proposta; a decisão de merge é de Lucas)

### 14.1 Ordem proposta

| Passo | O que é | Por quê nesta ordem |
| --- | --- | --- |
| **P0** | Mergear **esta** branch (só `relatorios/`) | Não toca em nenhum caminho que o guardião compara. Passa na CI exatamente como a `main`. Serve de referência para os outros dois |
| **P1** | **Regerar as listagens** a partir das pastas reais (`Gerar listagens.bat` → `gerar_listagens.py`) | Remove os componentes A e C de uma vez. É o único passo que não inventa dado |
| **P2** | Aprovar e **apagar as 28 listagens de 109 bytes** em um commit só | Remove o componente B. Só depois de P1, para não misturar causas |
| **P3** | Rodar `python tools/atualizar.py` e conferir que a importação virou **no-op** | Prova objetiva de que a divergência fechou: `Importação conferida: nenhum dado mudaria.` |
| **P4** | **Rebase do #35** e regenerar derivados | O #35 é o mais simples: só dado + trilhas + `--lote`. Sem mudança de lógica do guardião |
| **P5** | **Rebase do #34**, triar as 111 linha a linha com o Drive, e só então regenerar | O #34 é o mais arriscado: muda o importador e marca 111 linhas `faltante` com base em conferência vencida |

**Ordem alternativa** (se Lucas preferir o #35 primeiro): P0 → P1 → P2 → P3 → P4 → P5 continua válida.
O que **não** funciona é mergear #34 ou #35 **antes** de P1/P2: os dois são bloqueados pelo guardião por
construção, e o #34 nem roda o importador.

### 14.2 Conflitos previstos

| Arquivo | #34 | #35 | Conflito |
| --- | --- | --- | --- |
| `biblioteca-virtual/inventario.tsv` | 409 linhas alteradas | +46 linhas | **Sim, textual** — mesma região (linhas de pasta `(revisar)` × linhas novas) |
| `catalogo/Biblioteca_Lucas_Catalogo_Mestre.md` | 5 linhas | 208 linhas | **Sim, textual** — mesmas seções |
| `tools/importar_digital.py` | `sem_arquivo()` (`faltante`/`duplicada`) | `confirmado-lote` | **Sim, lógico** — os dois mexem em `sincronizar()`; resolvível combinando, mas exige decisão |
| `biblioteca-virtual/listagens/*` | 30+ listagens reescritas | não toca | Não |
| `biblioteca-virtual/lotes/` | não existe | 2 arquivos novos | Não |
| `catalogo/capas.tsv` | 6 linhas | não toca | Não |
| `src/*.json` | atrasado | regenerado | **Sim, se P4/P5 não regenerarem** |
| `tools/qa/trilhas_integridade.py`, `trilhas.py`, `trilhas_tipos.py`, `filtros.py` | não toca | altera | Não |

### 14.3 Cenários de publicação

| Cenário | Resultado |
| --- | --- |
| Publicar hoje a partir da `main` | Funciona com o aviso conhecido, **mas publica 2.654 itens com a divergência aberta** — o painel não mostra nada errado, porque o guardião usa os dados atuais e não importa |
| Mergear #35 hoje | ⛔ CI vermelho (`gerados` + `testes`). Não publica |
| Mergear #34 hoje | ⛔ CI vermelho, e o importador nem roda (`Hamnet`) |
| P0→P1→P2→P3 | ✅ `gerados` fica verde sem exceção; é o momento de **remover as exceções do guardião**, não antes |
| P0→…→P4→P5 | ✅ Publicação liberada **por decisão consciente**, com a divergência fechada em dados, não em código |

**Sobre remover as exceções do guardião:** só faz sentido **depois** do P3, quando a importação vira
no-op. Antes disso, retirar a exceção do `7a586ac` travaria a `main` — e é justamente o tipo de
mudança que a regra "não enfraquecer o guardião" proíbe.

---

## 15. Decisões que só Lucas pode tomar

Separadas do que já está resolvido tecnicamente.

| # | Decisão | Por que é de Lucas | O que a sessão já entrega |
| --- | --- | --- | --- |
| **D1** | **Regerar as listagens** na máquina da biblioteca (`Gerar listagens.bat`) e trazer o resultado | Só você tem acesso às pastas reais; o Drive é outro layout, e a sessão só pode ler presença | O diagnóstico completo da §3 e o que esperar de cada listagem (§6) |
| **D2** | **Aprovar a exclusão das 28 listagens de 109 bytes**, caminho a caminho | A regra da sessão é não apagar sem lista aprovada | A lista dos 28 com hash, em `dados/listagens-obsoletas-28.tsv`; nada apagado |
| **D3** | **`Kingsbridge` e `Artur`**: um arquivo, vários volumes. Manter os 3 volumes com `#tenho-digital`, ou um só? | É decisão de acervo, não de código | O aviso do painel que mostra os dois nomes ambíguos (§7.3) |
| **D4** | **As 111 `faltante` do #34**: reclassificar uma a uma contra o Drive | 6 de 9 conferidas existem; você decide o destino das 103 não verificadas | A amostra e o mecanismo (§7) |
| **D5** | **`A Chegada`**: o arquivo não está no Drive. Manter a obra no catálogo/trilha 33 (como recomendação) ou aceitar que saia? | A trilha 33 é sua | O error exato e o trilha/itrem afetado (§8.4) |
| **D6** | **`Hamnet`**: mover a linha para `Ficção de Guerra & Histórica` e regerar a listagem, ou remover `faltante` e voltar ao estado da `main`? | As duas correções são válidas e mudam o catálogo | As duas opções descritas (§8.3) |
| **D7** | **As duas entradas de Umberto Eco**: não unificar. Qual é a canônica? | Só você sabe qual edição é a sua | Registrado como pendência; **nada foi unificado** |
| **D8** | **`Breve história da ciência moderna`, volume sem número**: é o 3? | Não presumir | Registrado; **nada foi presumido** |
| **D9** | **Ordem de integração** P0→P5 e o momento de remover as exceções do guardião | Merge é sempre seu | A proposta da §14 e os conflitos previstos |
| **D10** | **Os 4 fora do lote** (*Quarto de Despejo*, *Stonehenge*, *Antropologia e Imagem*, *Os Números*): entram em algum momento? | Escopo de acervo | Confirmado que **não** estão nas 482 e que nada foi importado |

### O que já está resolvido tecnicamente (não precisa de decisão)

- As 482 são 480 duplicatas + 2 avisos mal interpretados. **Zero livros novos.**
- A causa raiz tem 3 componentes com nome e tamanho (§3).
- Renomear as 8 listagens sozinho **quebra trilhas** — está provado por execução (§6, §8.4).
- O guardião está correto; a sessão não o enfraqueceu (§12.4).
- Os 5 testes que falham na `main` e no #35 são **os mesmos, falha a falha** (§12.2).
- As 2 diferenças do #34 são **derivados atrasados**, não regressões (§12.3).
- 201 = 88 + 2 + 111 (§5).
- 111 → 109 pares → 2 `duplicada` (§5).

---

## 16. O que esta sessão não fez

- ❌ Não mergeou #34, #35 nem esta branch.
- ❌ Não apagou arquivo, listagem ou linha de inventário.
- ❌ Não importou as 482 propostas, as 606 da simulação, nem os 4 fora do lote.
- ❌ Não moveu, apagou ou renomeou nada no Google Drive.
- ❌ Não alterou guardião, testes, CI ou qualquer arquivo fora de `relatorios/`.
- ❌ Não inventou arquivo, autor, edição, volume ou pasta.
- ❌ Não unificou as duas entradas de Umberto Eco.
- ❌ Não presumiu que o volume sem número da *Breve história da ciência moderna* seja o 3.

## 17. Limitações registradas

1. **94 das 119 linhas** e **103 das 111 linhas** ficam como **não verificadas** quanto ao estado atual
   do Drive. A verificação foi por amostra (§6.1, §7.2), não exaustiva.
2. **O Drive é outro layout** que o das listagens: as listagens vêm das pastas do PC
   (`gerar_listagens.py --origem …`), não do Drive. Por isso "presente no Drive" **não** garante
   "presente na pasta que gera a listagem".
3. O clone inicial era raso e foi aprofundado só para que o guardião pudesse ler `7a586ac`.
4. O CI registrado dos PRs é o do GitHub; aqui os mesmos comandos foram reproduzidos localmente, em
   clones isolados, com o mesmo resultado.
