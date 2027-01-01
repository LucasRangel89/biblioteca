#!/usr/bin/env python3
"""Gera as listagens da biblioteca virtual a partir das pastas reais do computador.

    python tools/gerar_listagens.py --origem "D:\\Biblioteca" --conferir
    python tools/gerar_listagens.py --origem "D:\\Biblioteca"
    python tools/gerar_listagens.py --origem "D:\\Biblioteca" --incluir "HQs/Mangás=Mangás"
    python tools/gerar_listagens.py --origem "D:\\Biblioteca" --incluir-conhecidas

O que faz:
  · procura as pastas da biblioteca dentro de --origem (cada pasta imediata vira uma listagem, menos a
    prateleira de categorias, que é o caso do bullet seguinte);
  · prateleira de categorias (`Ficção e Literatura`, `Não Ficção`): a prateleira em si não vira listagem — quem vira
    listagem é cada subpasta imediata dela, um nível só. Categoria mais funda que isso continua entrando como caminho
    dentro da listagem da mãe, a não ser que já seja uma estante com listagem própria (aí ela continua sendo estante);
  · nome da listagem: o nome canônico que o inventário usa para aquela pasta. `Contos & Cronicas` e `Contos e cronicas`
    viram a mesma listagem `Contos & Crônicas`; nada de duas listagens que só diferem no acento ou na caixa;
  · gera `biblioteca-virtual/listagens/<nome>.txte`, no formato que tools/importar_digital.py já lê;
  · em pastas de quadrinhos, inclui o nome das subpastas de série; em pastas de livros, desce nas subpastas e grava
    o caminho inteiro (`analitica/Livro.epub`), que é como o importador aprende que o arquivo mora numa subpasta;
    com --sem-subpastas, ele fica só nos arquivos do primeiro nível, como era antes;
  · conhece a subpasta que é outra biblioteca (`novashqs/novas` → `novasHQSS`);
  · com --incluir-conhecidas, também gera a pasta aninhada já conhecida `HQs/Mangás`, se ela existir;
    com --incluir, aceita outra pasta aninhada, ex.: `HQs/Mangás=Mangás`;
  · não apaga listagem de pasta que não foi encontrada, não mexe no inventário, no catálogo nem no painel;
  · --conferir só mostra o que mudaria; repetir sem mudança não grava nada;
  · grava em CP850/CRLF; se um nome não couber no CP850, usa UTF-8/CRLF para aquela listagem e avisa.

No Windows, o arquivo `Gerar listagens.bat` na raiz do repositório faz a mesma coisa com dois cliques:
primeiro mostra a prévia, pergunta se pode incluir a subpasta conhecida de mangás e depois pergunta se pode gravar.

O que entra numa subpasta de pasta de livro são só os arquivos de livro dela: pasta de sistema, pasta escondida e
arquivo que não é livro (nota, imagem, .txt) ficam de fora, para o lixo de um acervo não virar linha de inventário.

A listagem é só o nome dos arquivos e subpastas, como `dir /b`, com o caminho quando o arquivo está em subpasta.
Título, autor, eixo e marcadores continuam sendo trabalho do importador e do inventário; este script não tenta
adivinhar nada disso.

Antes de gravar, a prévia também confere a listagem contra o inventário, sem tocar nele: quantas linhas do inventário
daquela pasta a listagem nova deixaria de cobrir (virariam `ausente`) e quantas listagens não têm nenhuma linha
no inventário (todos os nomes delas virariam proposta de `novo`). É o aviso que faltava para não gravar uma listagem
que parece boa e derruba a trilha de um livro depois.

`--como-antes` desliga tudo isso (categorias, nome canônico e descoberta de estante) e reproduz o comportamento
antigo, para comparar as duas prévias lado a lado.
"""
import argparse, os, pathlib, sys, tempfile, unicodedata

RAIZ = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import importar_digital as imp                                  # noqa: E402

DESTINO = imp.LISTAGENS
IGNORAR = {'gerador de nomes.bat', 'gerar listagens.bat', 'gerar_listagens.py', 'desktop.ini', 'thumbs.db', '.ds_store'}
SISTEMA = {'__macosx', '$recycle.bin', 'system volume info', 'lost+found', '@eadir', '#recycler', '.trash'}
EXTRAS_CONHECIDAS = ('HQs/Mangás=Mangás',)
CODIFICACOES = {'cp850': 'cp850', 'utf8': 'utf-8', 'utf-8': 'utf-8'}

# Prateleiras de categorias do computador: não são estantes, são o armário onde as estantes estão. O nome delas não
# vira listagem (não tem livro solto para listar); cada subpasta imediata é que vira. Hoje são as duas do acervo do
# Lucas, mas `--categoria` aceita outras.
CATEGORIAS_CONHECIDAS = ('Ficção e Literatura', 'Não Ficção')

# Nomes de pasta do computador que o inventário chama de outro jeito, e que o casamento automático por chave não
# alcança (a chave é o nome sem acento, sem caixa, sem pontuação e com `&` lido como `e`).
TABELA_DE_NOMES = {
    # A pasta no PC é `História Fundamentos e Introduções`; o sufixo `(Psicologia)` do nome canônico quebraria a chave.
    'historia fundamentos e introducoes': 'História, Fundamentos e Introduções (Psicologia)',
    'i a': 'Inteligência Artificial',   # pasta `I.A` dentro de Ciências; `I.A` é listagem obsoleta, não nome canônico
    # Nota: `livros` não fica mais aqui — a pasta Livros entrou em pendência de triagem (ver NOMES_PENDENTES).
}

# Pastas cujo nome não dá para decidir sozinho: o script não gera nada para elas e diz por quê. Decidir isso é do
# dono do acervo, porque repartir exigiria inventar dado.
_JUNTA_CIENCIA_E_FANTASIA = ('a pasta do computador junta duas estantes do inventário (Ficção Científica e Fantasia); '
                             'repartir exigiria adivinhar a estante de cada arquivo, e uma listagem só com o nome '
                             'juntado duplicaria as duas que já existem')
_PENDENTE_LIVROS = ('a pasta Livros do PC hoje tem 60 arquivos esotéricos/gnósticos planos, um conjunto disjunto '
                    'das 170 linhas do inventário em `Livros (revisar)` (redistribuídas pelas categorias); gerar '
                    'essas 60 como `Livros (revisar)` gravaria cobertura zero e derrubaria as 170 — pendência de '
                    'triagem até os 170 serem classificados um a um (estante esotérica nova só depois disso)')
_PENDENTE_POR_SERIE = ('a pasta é recorte por série/coleção/autor, enquanto o inventário cataloga por assunto; '
                       'gerar como estante própria duplicaria linhas já inventariadas por assunto — pendente até '
                       'os arquivos serem movidos por assunto no PC (movimentação é do dono do acervo, não do gerador)')
NOMES_PENDENTES = {
    'ficcao cientifica e fantasia': _JUNTA_CIENCIA_E_FANTASIA,
    'ficccao cientifica e fantasia': _JUNTA_CIENCIA_E_FANTASIA,   # a pasta no computador do Lucas tem três `c`
    'livros': _PENDENTE_LIVROS,
    '90 minutos': _PENDENTE_POR_SERIE,       # Strathern "em 90 minutos": inventário por assunto (Filosofia/Ciências/Física)
    'o livro d': _PENDENTE_POR_SERIE,        # coleção "O Livro da/do...": inventário por assunto, 9/9 já catalogados
    'ramatis': _PENDENTE_POR_SERIE,          # destino Religião, Espiritualidade e Mitologia por assunto; sem estante própria
    # Via A do fechamento pós-pacote: estantes cuja pasta no PC gera incompleta (arquivos ainda planos na mãe
    # Tecnologia e Informação / grafia divergente) não viram listagem nova pela metade — a antiga segue mantida
    # como sem pasta e nenhum ausente novo é criado. Critério objetivo para sair da pendência, nas duas: a pasta
    # própria no PC cobrir 100% das linhas da estante numa prévia (--conferir com cobertura = total).
    'negocios e gestao': ('a pasta desta estante no PC está incompleta ou não existe como pasta própria '
                         '(arquivos planos em Tecnologia e Informação); gerar a listagem pela metade criaria '
                         'dezenas de ausentes — pendente até a pasta própria cobrir 100% da estante na prévia'),
    'i a': ('a pasta I.A dentro de Ciências está incompleta frente ao inventário (arquivos de IA seguem planos '
            'em Tecnologia e Informação ou com grafia divergente); gerar Inteligência Artificial pela metade '
            'criaria ausentes — pendente até a pasta I.A cobrir 100% da estante na prévia'),
    'inteligencia artificial': ('a pasta desta estante no PC está incompleta frente ao inventário (arquivos de IA '
                               'seguem planos em Tecnologia e Informação ou com grafia divergente); gerar pela '
                               'metade criaria ausentes — pendente até cobrir 100% da estante na prévia'),
}

AVISO_OBSOLETA = '# listagem obsoleta'


def nome_ignorado(nome):
    """A própria listagem, o gerador e arquivos de sistema não entram na lista."""
    n = nome.lower()
    return n in IGNORAR or n.endswith(('.txte', '.bat'))


def subpasta_ignorada(nome):
    """Uma subpasta que não é estante de livro: pasta escondida ou de sistema (lixo do macOS, lixeira do Windows)."""
    return nome.lower() in SISTEMA or nome.startswith('.')


def chave_de_nome(nome):
    """Chave de comparação de nome de estante: sem acento, sem caixa, sem pontuação, e `&` lido como `e`.

    É o que faz `Contos & Cronicas`, `contos e cronicas` e `Contos & Crônicas` caírem na mesma chave — e é por isso
    que o gerador nunca cria duas listagens que só diferem na grafia. Não é a mesma coisa que `casefold`: aqui o
    acento também não conta, porque o nome da pasta no Windows costuma vir sem ele e o do inventário com ele."""
    s = unicodedata.normalize('NFKD', str(nome)).encode('ascii', 'ignore').decode()
    s = s.casefold().replace('&', ' e ')
    for c in '.,;:!?-_()[]{}"\'`/\\':
        s = s.replace(c, ' ')
    return ' '.join(s.split())


def _abs(caminho):
    """Chave de caminho para comparar pastas reais, sem depender de maiúsculas do sistema de arquivos."""
    return os.path.normcase(os.path.abspath(str(caminho)))


def listagem_obsoleta(caminho):
    """A listagem antiga que o próprio repositório marcou como obsoleta (uma linha só, começando com o aviso).
    Ela não serve de nome canônico e não é contada como estante conhecida."""
    try:
        with open(caminho, 'r', encoding='cp850', errors='replace') as f:
            return f.readline().strip().lower().startswith(AVISO_OBSOLETA)
    except OSError:
        return False


def arquivos_em_subpasta(pai, pular=()):
    """Os arquivos de livro de uma subpasta, como caminhos relativos a ela: `Skinner - Sobre o Comportamento.epub`
    dentro de `analitica/skinner` vira `skinner/Skinner - Sobre o Comportamento.epub`. Só o que tem extensão de
    livro; nada segue ligação simbólica (`followlinks=False`), para um laço não repetir a pasta sem fim.
    `pular` são caminhos de pastas que são outra listagem: elas não entram aqui, porque são geradas sozinhas —
    sem isso, o arquivo de `psicanálise/` apareceria também dentro de `psicologia/` e viraria proposta duplicada."""
    pular = {_abs(p) for p in pular}
    out = []
    for atual, subs, arqs in os.walk(pai, followlinks=False):
        subs[:] = sorted(sub for sub in subs if not subpasta_ignorada(sub) and _abs(os.path.join(atual, sub)) not in pular)
        for arq in arqs:
            if not imp.extensao(arq) or nome_ignorado(arq):
                continue
            rel = pathlib.Path(os.path.relpath(os.path.join(atual, arq), pai)).as_posix()
            out.append('/'.join(pathlib.PurePosixPath(rel).parts))
    return sorted(out, key=lambda s: (s.lower(), s))


def entradas_da_pasta(pasta, listagem, subpastas_proprias, descer=True, pastas_proprias=()):
    """Nomes que o `dir /b` mostraria para esta pasta da biblioteca, já sem listagem/gerador.
    Em pasta de quadrinhos, subpasta de série entra pelo nome, e o que há dentro dela não é conferido; em pasta de
    livros, desce-se na subpasta e o arquivo vem com o caminho (`analitica/Livro.epub`) — com `descer=False`, as
    subpastas ficam de fora, como antes. Subpasta com listagem própria não entra em nenhum dos dois casos: ela é
    gerada como outra listagem. `pastas_proprias` são os caminhos dessas subpastas (o que veio do próprio mapa);
    `subpastas_proprias` são as que já eram conhecidas antes (`novashqs/novas`, `--incluir`, `HQs/Mangás`)."""
    pasta = pathlib.Path(pasta)
    hq = imp.pasta_de_hq(listagem)
    proprias = {sub for (pai, sub), alvo in subpastas_proprias.items() if pai == listagem}
    pular = {_abs(p) for p in pastas_proprias}
    nomes = []
    for filho in pasta.iterdir():
        nome = filho.name
        if nome_ignorado(nome):
            continue
        if filho.is_dir():
            if nome in proprias or _abs(filho) in pular:
                continue
            if hq:
                if chave_de_nome(nome) == 'volumes unicos':
                    # Pasta de arquivos soltos dentro de HQs (graphic novels avulsas), não uma série: emite os
                    # basenames dos arquivos, sem prefixo — é o formato plano que o inventário usa para elas.
                    # As outras subpastas continuam entrando pelo nome (série), sem mudar a semântica.
                    nomes += [livro.rsplit('/', 1)[-1] for livro in arquivos_em_subpasta(filho, pular)]
                else:
                    nomes.append(nome)
            elif descer and not subpasta_ignorada(nome):
                nomes += [f'{nome}/{livro}' for livro in arquivos_em_subpasta(filho, pular)]
            continue
        if filho.is_file():
            nomes.append(nome)
    return sorted(nomes, key=lambda s: (s.lower(), s))



def caminho_relativo(valor):
    """Caminho relativo dentro de --origem, aceitando barra do Windows ou barra normal."""
    texto = str(valor or '').strip().replace('\\', '/')
    partes = pathlib.PurePosixPath(texto)
    if (not texto or texto in ('.', '..') or partes.is_absolute() or not partes.parts
            or '..' in partes.parts or ':' in partes.parts[0] or any(c in texto for c in '\r\n\x00')):
        raise ValueError(f'caminho relativo inválido: {valor!r}')
    return pathlib.Path(*partes.parts)


def valida_nome_listagem(nome):
    if (not nome or nome in ('.', '..') or nome.lower().endswith('.txte') or nome != nome.strip()
            or nome.endswith('.') or any(c in nome for c in '/\\\r\n\x00')):
        raise ValueError(f'nome de listagem inválido: {nome!r}')


def parse_incluir(valor):
    """`HQs/Mangás` → (HQs/Mangás, Mangás); `HQs/Mangás=Mangás` → o nome pedido."""
    texto = str(valor or '').strip()
    if '=' in texto:
        rel, nome = texto.split('=', 1)
        rel, nome = caminho_relativo(rel), nome.strip()
        try:
            valida_nome_listagem(nome)
        except ValueError as e:
            raise ValueError(f'nome de listagem inválido em --incluir: {valor!r}') from e
        return rel, nome
    rel = caminho_relativo(texto)
    valida_nome_listagem(rel.name)
    return rel, rel.name


def canonico_por_chave(conhecidas=(), tabela=None):
    """{chave: nome canônico} — de onde saem os nomes das listagens. `conhecidas` são os nomes que o inventário já usa
    para as pastas (as estantes dele); quando duas grafias caem na mesma chave, a primeira da lista vence, então a
    lista deve vir na ordem de preferência (inventário antes de listagem antiga). O resto é `TABELA_DE_NOMES`."""
    por_chave = {}
    for nome in conhecidas:
        por_chave.setdefault(chave_de_nome(nome), nome)
    for k, nome in (TABELA_DE_NOMES if tabela is None else tabela).items():
        por_chave[k] = nome
    return por_chave


def mapa_de_pastas(origem, incluir=(), incluir_conhecidas=False, categorias=CATEGORIAS_CONHECIDAS, conhecidas=(),
                   obsoletas=(), mapear=True, descobrir=True, notas=None):
    """{nome da listagem: pasta real}.

    Entram: as pastas imediatas de --origem (menos as prateleiras de categoria), a subpasta conhecida
    `novashqs/novas`, as pastas pedidas em --incluir, com --incluir-conhecidas as extras conhecidas que existirem e,
    para cada prateleira de categoria, as subpastas imediatas dela (um nível só — categoria mais funda não vira
    estante, continua caminho dentro da mãe).

    Com `descobrir`, uma pasta mais funda cujo nome casa com uma estante conhecida (`conhecidas` sem as `obsoletas`,
    mais `TABELA_DE_NOMES`) também vira listagem própria: é o caso de `Não Ficção/Psicologia/Psicanálise` e de
    `Livros/Programação e Software`. Sem isso o arquivo delas entraria como caminho dentro da mãe e viraria proposta
    duplicada. Nome ambíguo (duas pastas para a mesma listagem) não derruba o resto: fica de fora e é anotado em
    `notas['ambiguas']`, porque a pasta não some — ela continua sendo percorrida pela listagem de cima.

    Conflito de nome (ou de nome que só difere em maiúsculas) entre pastas imediatas é erro, não sobrescrita."""
    origem = pathlib.Path(origem)
    if not origem.is_dir():
        raise ValueError(f'a pasta de origem não existe: {origem}')
    if notas is None:
        notas = {}
    notas.setdefault('ambiguas', [])
    notas.setdefault('pendentes', [])
    notas.setdefault('prateleiras', [])
    mapa, vistos = {}, {}
    por_chave = canonico_por_chave(conhecidas if mapear else (), None)
    alvos = set(por_chave) if (mapear and descobrir) else set()

    def nome_canonico(nome, pasta):
        """O nome canônico da listagem para esta pasta. `None` = não dá para decidir sem inventar dado."""
        if not mapear:
            return nome
        k = chave_de_nome(nome)
        if k in NOMES_PENDENTES:
            notas['pendentes'].append((str(pasta), nome, NOMES_PENDENTES[k]))
            return None
        return por_chave.get(k, nome)

    def acrescenta(nome, pasta):
        if nome is None:
            return False
        valida_nome_listagem(nome)
        k = nome.casefold()
        if k in vistos and mapa[vistos[k]] != pasta:
            raise ValueError(f'o nome de listagem {nome!r} aponta para duas pastas: {mapa[vistos[k]]} e {pasta}')
        vistos[k] = nome
        mapa[nome] = pasta
        return True

    prateleiras = []
    for c in categorias or ():
        try:
            pasta_categoria = origem / caminho_relativo(c)
        except ValueError:
            continue
        if pasta_categoria.is_dir():
            prateleiras.append(pasta_categoria)
    caminhos_prateleira = {_abs(p) for p in prateleiras}

    for filho in sorted(origem.iterdir(), key=lambda p: p.name.lower()):
        if filho.is_dir() and not filho.name.startswith('.') and _abs(filho) not in caminhos_prateleira:
            acrescenta(nome_canonico(filho.name, filho), filho)
    for (pai, sub), alvo in imp.SUBPASTAS_LISTADAS.items():
        pasta = origem / pai / sub
        if pasta.is_dir():
            acrescenta(nome_canonico(alvo, pasta) if mapear else alvo, pasta)
    pedidos = list(incluir)
    if incluir_conhecidas:
        for valor in EXTRAS_CONHECIDAS:
            rel, _ = parse_incluir(valor)
            if (origem / rel).is_dir():
                pedidos.append(valor)
    for valor in pedidos:
        rel, nome = parse_incluir(valor)
        pasta = origem / rel
        if not pasta.is_dir():
            raise ValueError(f'pasta pedida em --incluir não existe: {pasta}')
        acrescenta(nome, pasta)                        # nome pedido à mão manda: não passa pelo mapa
    for pasta_categoria in prateleiras:
        notas['prateleiras'].append(str(pasta_categoria))
        for filho in sorted(pasta_categoria.iterdir(), key=lambda p: p.name.lower()):
            if filho.is_dir() and not filho.name.startswith('.') and not subpasta_ignorada(filho.name):
                acrescenta(nome_canonico(filho.name, filho), filho)

    if mapear and descobrir and alvos:
        _descobrir_estantes(mapa, alvos, por_chave, notas)   # não mexe em pasta de HQ: lá subpasta é série, não estante
    return dict(sorted(mapa.items(), key=lambda par: par[0].lower()))


def _descobrir_estantes(mapa, alvos, por_chave, notas):
    """Estante conhecida que mora fundo (uma subpasta de outra listagem) vira listagem própria.

    A âncora é o nome: só entra pasta cujo nome tenha a chave de uma estante que o inventário já conhece. A subárvore
    descoberta é percorrida como listagem própria, e por isso não é descida de novo aqui."""
    fila = [(nome, pasta) for nome, pasta in mapa.items() if not imp.pasta_de_hq(nome)]
    ja_listadas = {_abs(p) for p in mapa.values()}
    visitadas = set()
    while fila:
        _nome, raiz = fila.pop()
        if _abs(raiz) in visitadas:
            continue
        visitadas.add(_abs(raiz))
        for atual, subs, _arqs in os.walk(raiz, followlinks=False):
            subs[:] = sorted(s for s in subs if not subpasta_ignorada(s))
            manter = []
            for sub in subs:
                filho = pathlib.Path(atual) / sub
                if _abs(filho) in ja_listadas:
                    continue                            # já é listagem: a subárvore é percorrida por ela
                k = chave_de_nome(sub)
                if k in NOMES_PENDENTES:
                    notas.setdefault('pendentes', []).append((str(filho), sub, NOMES_PENDENTES[k]))
                    manter.append(sub)          # pendente: não vira listagem, continua caminho dentro da mãe
                    continue
                if k not in alvos:
                    manter.append(sub)
                    continue
                nome = por_chave.get(k, sub)
                if nome in mapa:
                    notas['ambiguas'].append((nome, str(mapa[nome]), str(filho)))
                    manter.append(sub)                  # não some: continua sendo caminho dentro da mãe
                    continue
                valida_nome_listagem(nome)
                mapa[nome] = filho
                ja_listadas.add(_abs(filho))
                if not imp.pasta_de_hq(nome):
                    fila.append((nome, filho))
            subs[:] = manter


def bytes_listagem(nomes, codificacao='cp850'):
    if codificacao not in CODIFICACOES:
        raise ValueError(f'codificação não suportada: {codificacao!r}')
    for nome in nomes:
        if any(c in nome for c in '\r\n\x00'):
            raise ValueError(f'nome com quebra de linha ou caractere de controle: {nome!r}')
    texto = '\r\n'.join(nomes) + ('\r\n' if nomes else '')
    return texto.encode(CODIFICACOES[codificacao])


def linhas_existentes(caminho):
    if not caminho.exists():
        return None
    return [l.strip() for l in imp.ler_texto(caminho).replace('\r', '').split('\n') if l.strip()]


def _gravar_atomico(caminho, dados):
    """Escreve em arquivo temporário no mesmo destino e só então substitui a listagem."""
    fd, temp = tempfile.mkstemp(dir=str(caminho.parent), prefix='.gerar-', suffix='.tmp')
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(dados)
        os.replace(temp, caminho)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def estantes_do_inventario():
    """Os nomes de estante que o inventário usa (a raiz da coluna `pasta` de cada linha), na ordem em que aparecem.
    É daqui que sai o nome canônico da listagem: o inventário é a parte feita à mão, e a listagem tem que falar a
    mesma língua dele — senão o importador não reconhece a pasta e a linha toda fica sem conferência."""
    try:
        inventario = imp.ler_inventario()
    except (OSError, ValueError, KeyError):
        return []
    nomes = []
    vistos = set()
    for r in inventario:
        nome = imp.raiz(r.get('pasta', ''))
        if nome and nome.casefold() not in vistos:
            vistos.add(nome.casefold())
            nomes.append(nome)
    return nomes


def _cobertura(entradas_por_listagem):
    """{listagem: (linhas cobertas, linhas do inventário naquela pasta)} — o retrato de quais linhas virariam
    `ausente` se esta listagem fosse gravada com este conteúdo. Só leitura: o inventário não é tocado."""
    try:
        inventario = imp.ler_inventario()
    except (OSError, ValueError, KeyError):
        return {}
    pares = {}
    for nome, entradas in entradas_por_listagem.items():
        for linha in entradas:
            pares.setdefault(nome, set()).add(imp.divide_linha(nome, linha))
    total, cobertas = {}, {}
    for r in inventario:
        nome = imp.raiz(r.get('pasta', ''))
        if nome not in entradas_por_listagem:
            continue
        total[nome] = total.get(nome, 0) + 1
        if (r.get('pasta'), r.get('arquivo')) in pares.get(nome, set()):
            cobertas[nome] = cobertas.get(nome, 0) + 1
    return {nome: (cobertas.get(nome, 0), total[nome]) for nome in total}


def gerar(origem, destino=DESTINO, conferir=False, codificacao='cp850', incluir=(), forcar=False, incluir_conhecidas=False,
          descer=True, categorias=CATEGORIAS_CONHECIDAS, mapear=True, descobrir=True, conferir_inventario=True):
    """Gera (ou só confere) as listagens. Devolve um relatório com novas, alteradas, inalteradas, vazias,
    esvaziadas, sem_pasta e utf8. Não apaga listagem de pasta ausente. Recusa origem que não parece a biblioteca
    quando já há listagens conhecidas, a menos que --forcar. Pasta vazia que sobrescreveria listagem não vazia
    também espera --forcar. Prepara todos os bytes antes de gravar, para erro de nome/codificação não deixar metade.

    Além disso — e isto é o que impede gravar uma listagem que parece boa e quebra a trilha depois — o relatório diz
    quais listagens antigas ficariam órfãs por causa de um nome novo, quais linhas do inventário cada listagem nova
    deixaria de cobrir e quais listagens novas não têm nenhuma linha no inventário."""
    if codificacao not in CODIFICACOES:
        raise ValueError(f'codificação não suportada: {codificacao!r}')
    destino = pathlib.Path(destino)
    existentes = {p.stem: p for p in destino.glob('*.txte')} if destino.exists() else {}
    obsoletas = {nome for nome, p in existentes.items() if listagem_obsoleta(p)}
    conhecidas = estantes_do_inventario() + [n for n in sorted(existentes, key=str.lower) if n not in obsoletas]
    notas = {}
    mapa = mapa_de_pastas(origem, incluir, incluir_conhecidas, categorias, conhecidas, obsoletas, mapear, descobrir, notas)
    if existentes and not forcar and not (set(mapa) & set(existentes)):
        raise ValueError('nenhuma pasta encontrada casa com as listagens que já existem; confira --origem '
                         '(ou use --forcar se for mesmo uma biblioteca nova)')
    por_chave = canonico_por_chave(conhecidas, None) if mapear else {}
    orfas = []
    for nome_antigo in sorted(existentes, key=str.lower):         # listagem antiga que o nome canônico substitui
        novo = por_chave.get(chave_de_nome(nome_antigo))
        if novo and novo != nome_antigo and novo in mapa and nome_antigo not in obsoletas:
            orfas.append((nome_antigo, novo))
    trocados = {antigo for antigo, _novo in orfas}
    relatorio = {'novas': [], 'alteradas': [], 'inalteradas': [], 'vazias': [], 'esvaziadas': [], 'utf8': [],
                 'sub': {}, 'sem_pasta': sorted(set(existentes) - set(mapa) - obsoletas - trocados, key=str.lower),
                 'obsoletas_sem_pasta': sorted(set(existentes) & obsoletas - set(mapa), key=str.lower),
                 'orfas': orfas, 'pendentes': notas.get('pendentes', []), 'ambiguas': notas.get('ambiguas', []),
                 'soltos': [], 'cobertura': {}, 'sem_inventario': []}
    for prateleira in notas.get('prateleiras', []):               # livro solto na prateleira de categorias não some
        for filho in sorted(pathlib.Path(prateleira).iterdir(), key=lambda p: p.name.lower()):
            if filho.is_file() and not nome_ignorado(filho.name):
                relatorio['soltos'].append((prateleira, filho.name))
    subpastas_proprias = dict(imp.subpastas_listadas(set(mapa) | set(existentes)))
    for valor in incluir:                                         # pasta aninhada que também é biblioteca não é série da pasta pai
        caminho_rel, nome_listagem = parse_incluir(valor)
        if len(caminho_rel.parts) >= 2:
            subpastas_proprias[(caminho_rel.parts[0], caminho_rel.parts[1])] = nome_listagem
    if incluir_conhecidas:
        for valor in EXTRAS_CONHECIDAS:
            caminho_rel, nome_listagem = parse_incluir(valor)
            if (pathlib.Path(origem) / caminho_rel).is_dir() and len(caminho_rel.parts) >= 2:
                subpastas_proprias[(caminho_rel.parts[0], caminho_rel.parts[1])] = nome_listagem
    a_gravar, conteudo = [], {}
    for nome, pasta in mapa.items():
        entradas = entradas_da_pasta(pasta, nome, subpastas_proprias, descer, set(mapa.values()))
        conteudo[nome] = entradas
        de_sub = sum('/' in e for e in entradas)
        if de_sub:
            relatorio['sub'][nome] = de_sub                             # o que a descida em subpastas acrescentou
        caminho = destino / f'{nome}.txte'
        atuais = linhas_existentes(caminho)
        if atuais is not None and set(atuais) == set(entradas):
            relatorio['inalteradas'].append(nome)                 # mesma lista: preserva bytes/ordem/encoding
            continue
        if not entradas and atuais:
            if not forcar:
                relatorio['vazias'].append(nome)
                continue
            relatorio['esvaziadas'].append(nome)
        try:
            novo = bytes_listagem(entradas, codificacao)
        except UnicodeEncodeError:
            if codificacao != 'cp850':
                raise
            novo = bytes_listagem(entradas, 'utf-8')              # nome fora do CP850: UTF-8, que o importador já lê
            usou_utf8 = True
        else:
            usou_utf8 = False
        if caminho.exists() and caminho.read_bytes() == novo:
            relatorio['inalteradas'].append(nome)
            continue
        relatorio['novas' if atuais is None else 'alteradas'].append(nome)
        if usou_utf8:
            relatorio['utf8'].append(nome)
        a_gravar.append((caminho, novo))
    relatorio['orfas'] = [(antigo, novo, set(linhas_existentes(existentes[antigo]) or []) == set(conteudo.get(novo, [])))
                          for antigo, novo in orfas]
    if conferir_inventario:
        relatorio['cobertura'] = _cobertura(conteudo)
        relatorio['sem_inventario'] = sorted((n for n, e in conteudo.items() if e and n not in relatorio['cobertura']),
                                             key=str.lower)
    if not conferir and a_gravar:
        destino.mkdir(parents=True, exist_ok=True)
        for caminho, novo in a_gravar:
            _gravar_atomico(caminho, novo)
    return relatorio


def texto_relatorio(rel, conferir=False):
    acao = 'gravaria' if conferir else 'gravou'
    L = [f'Listagens: {len(rel["novas"])} nova(s), {len(rel["alteradas"])} alterada(s), {len(rel["inalteradas"])} sem mudança.']
    nota = lambda nome: (f'  ({rel["sub"][nome]} em subpastas)' if rel.get('sub', {}).get(nome) else '')
    for nome in rel['novas']:
        L.append(f'  nova: {nome}.txte{nota(nome)}')
    for nome in rel['alteradas']:
        L.append(f'  {acao}: {nome}.txte{nota(nome)}')
    for nome in rel['vazias']:
        L.append(f'  pasta vazia (não sobrescrita sem --forcar): {nome}.txte')
    for nome in rel.get('esvaziadas', []):
        L.append(f'  pasta vazia: {"esvaziaria" if conferir else "esvaziou"} {nome}.txte (--forcar)')
    for nome in rel.get('utf8', []):
        L.append(f'  nome fora do CP850: {nome}.txte em UTF-8')
    for nome in rel['sem_pasta']:
        L.append(f'  pasta não encontrada (listagem mantida): {nome}.txte')
    for nome in rel.get('obsoletas_sem_pasta', []):
        L.append(f'  listagem obsoleta, sem pasta (mantida; exclusão já proposta): {nome}.txte')
    if rel.get('orfas'):
        L.append('Atenção: estas listagens antigas ficam órfãs porque a pasta agora é gerada com o nome canônico.')
        L.append('Mantidas no lugar: apagar é decisão sua, este script não apaga nada.')
        for antigo, novo, identico in rel['orfas']:
            L.append(f'  {antigo}.txte → {novo}.txte' + ('  (conteúdo idêntico: muda só o nome)' if identico else ''))
    if rel.get('pendentes'):
        L.append('Nada foi gerado para estas pastas: o nome não diz a que estante do inventário ela pertence,')
        L.append('e repartir exigiria inventar dado. Decisão sua; o script não escolhe no seu lugar.')
        for caminho, nome, motivo in rel['pendentes']:
            L.append(f'  sem decisão: {nome} ({caminho}) — {motivo}')
    if rel.get('ambiguas'):
        L.append('Pasta com nome de estante que já é de outra: fica de fora e continua entrando como caminho na mãe.')
        for nome, ja, outra in rel['ambiguas']:
            L.append(f'  ambígua: {outra} (a listagem {nome!r} já é {ja})')
    if rel.get('soltos'):
        L.append('Atenção: livro solto na prateleira de categorias não entra em listagem nenhuma.')
        for pasta, arquivo in rel['soltos']:
            L.append(f'  solto: {pasta}/{arquivo}')
    if conferir and rel.get('cobertura'):
        risco = [(n, c, t_) for n, (c, t_) in rel['cobertura'].items() if c < t_]
        if risco:
            L.append('Atenção: com estas listagens, estas linhas do inventário ficariam sem conferência (`ausente`)')
            L.append('e a trilha que usa o arquivo quebraria. Não é para gravar sem resolver: ')
            for nome, c, t_ in sorted(risco, key=lambda x: (-(x[2] - x[1]), x[0].lower())):
                L.append(f'  {nome}.txte cobre {c} de {t_} linha(s) do inventário — {t_ - c} ficariam ausente')
    if conferir and rel.get('sem_inventario'):
        L.append('Atenção: estas listagens não têm nenhuma linha no inventário; todos os nomes delas viram')
        L.append('proposta de arquivo `novo` (e podem duplicar uma estante que o inventário já tem com outro nome):')
        L.append('  ' + ', '.join(f'{n}.txte' for n in rel['sem_inventario']))
    L.append('Nada foi gravado.' if conferir else 'Pronto. Envie a pasta biblioteca-virtual/listagens para o GitHub e peça para atualizar a biblioteca virtual.')
    return '\n'.join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description='Gera as listagens da biblioteca virtual sem mexer no catálogo, inventário ou painel.')
    ap.add_argument('--origem', required=True, help='pasta raiz da biblioteca virtual no seu computador')
    ap.add_argument('--destino', default=str(DESTINO), help='pasta das listagens no repositório')
    ap.add_argument('--conferir', action='store_true', help='só mostra o que mudaria; não grava')
    ap.add_argument('--incluir', action='append', default=[], help='pasta aninhada extra: RELATIVO ou RELATIVO=NOME (ex.: HQs/Mangás=Mangás)')
    ap.add_argument('--incluir-conhecidas', action='store_true', help='inclui as pastas aninhadas já conhecidas que existirem (hoje: HQs/Mangás)')
    ap.add_argument('--utf8', action='store_true', help='grava em UTF-8 em vez de CP850 (o importador lê os dois)')
    ap.add_argument('--forcar', action='store_true', help='permite origem sem pastas conhecidas e sobrescrita por pasta vazia')
    ap.add_argument('--sem-subpastas', action='store_true',
                    help='não desce em subpasta de pasta de livro (o que havia antes): só o primeiro nível entra na listagem')
    ap.add_argument('--categoria', action='append', default=[], metavar='RELATIVO',
                    help='prateleira de categorias: cada subpasta imediata dela vira uma listagem '
                         '(padrão: ' + ', '.join(CATEGORIAS_CONHECIDAS) + ')')
    ap.add_argument('--sem-categorias', action='store_true',
                    help='não trata prateleira de categorias: cada pasta imediata da origem volta a virar uma listagem só')
    ap.add_argument('--sem-mapa', action='store_true',
                    help='usa o nome da pasta do computador como nome da listagem, sem nome canônico')
    ap.add_argument('--sem-descoberta', action='store_true',
                    help='não procura estante conhecida em pasta mais funda (ela volta a entrar como caminho na mãe)')
    ap.add_argument('--como-antes', action='store_true',
                    help='desliga categorias, nome canônico e descoberta: reproduz o comportamento antigo, para comparar')
    args = ap.parse_args(argv)
    categorias = [] if (args.sem_categorias or args.como_antes) else list(CATEGORIAS_CONHECIDAS) + args.categoria
    try:
        rel = gerar(args.origem, args.destino, args.conferir, 'utf-8' if args.utf8 else 'cp850',
                    args.incluir, args.forcar, args.incluir_conhecidas, not args.sem_subpastas,
                    categorias, not (args.sem_mapa or args.como_antes), not (args.sem_descoberta or args.como_antes),
                    args.conferir)
    except (ValueError, OSError, UnicodeError, LookupError) as e:
        print(f'Não foi possível gerar: {e}')
        return 2
    print(texto_relatorio(rel, args.conferir))
    return 0


if __name__ == '__main__':
    sys.exit(main())
