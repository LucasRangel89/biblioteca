"""O gerador único de listagens da biblioteca virtual (tools/gerar_listagens.py).

Cria pastas fictícias, gera as listagens e confere o contrato do importador: uma listagem por pasta, nomes como
`dir /b`, CP850/CRLF, subpastas de série em pasta de HQ, subpasta que é outra biblioteca, pasta aninhada extra,
prévia sem gravar, repetição sem mudança, pasta ausente preservada e recusa de origem errada. Não toca no catálogo,
no inventário nem no painel. Confere também o wrapper de Windows e a fronteira de `referencias/`.
"""
import contextlib, io, pathlib, shutil, sys, tempfile

QA = pathlib.Path(__file__).resolve().parent
RAIZ = QA.parent.parent
sys.path.insert(0, str(QA.parent))
import gerar_listagens as G
import importar_digital as imp

erros = []

# Os cenários desta parte são fictícios: as estantes conhecidas e o inventário são os que o teste declara, para o
# resultado não depender do acervo do repositório. O cenário de categoria, no fim, monta as suas de propósito.
G.estantes_do_inventario = lambda: []
cobertura_real = G._cobertura
G._cobertura = lambda entradas: {}


def confere(cond, msg, extra=''):
    print(('ok    ' if cond else 'FALHOU'), msg + (f' — {extra}' if extra != '' and not cond else ''))
    if not cond: erros.append(msg)


def toca(pasta, *nomes):
    pasta.mkdir(parents=True, exist_ok=True)
    for nome in nomes:
        (pasta / nome).write_bytes(b'x')


tmp = pathlib.Path(tempfile.mkdtemp(prefix='biblioteca-listagens-'))
origem, destino = tmp / 'biblioteca', tmp / 'listagens'
toca(origem / 'poesia', 'Coração - Autora.epub', 'capa.jpg', 'poesia.txte', 'gerador de nomes.bat')
(origem / 'poesia' / 'Outra pasta').mkdir()
(origem / 'poesia' / 'Outra pasta' / 'nao entra.txt').write_bytes(b'x')
toca(origem / 'poesia' / 'No arquivo', 'Poema em Prosa.txt', 'imagem.jpg')
toca(origem / 'poesia' / 'No arquivo' / 'Mais fundo', 'Prosador - Autor.epub')
toca(origem / 'poesia' / '.cache', 'Do Lixo.epub')
toca(origem / 'poesia' / '__MACOSX', '._Lixo.epub')
toca(origem / 'HQs', 'solto.cbr', 'HQs.txte')
(origem / 'HQs' / '100 Balas').mkdir()
toca(origem / 'HQs' / '100 Balas', '100 Balas #01.cbz')
(origem / 'HQs' / 'Akira').mkdir()
toca(origem / 'HQs' / 'Mangás', 'naruto.cbz')
toca(origem / 'novashqs', 'solto.cbz')
toca(origem / 'novashqs' / 'novas', '1984 (em quadrinhos).pdf')
(origem / 'Vazia').mkdir()
destino.mkdir()
# a mesma lista da poesia, com o que vem das subpastas, em outra ordem e com acento em CP850: os bytes são preservados
antigo_poesia = ('Coração - Autora.epub\r\nOutra pasta/nao entra.txt\r\nNo arquivo/Poema em Prosa.txt\r\n'
                'No arquivo/Mais fundo/Prosador - Autor.epub\r\ncapa.jpg\r\n').encode('cp850')
(destino / 'poesia.txte').write_bytes(antigo_poesia)
(destino / 'Sumiu.txte').write_bytes('arquivo antigo.pdf\r\n'.encode('cp850'))
(destino / 'Vazia.txte').write_bytes('tinha coisa.pdf\r\n'.encode('cp850'))

mapa = G.mapa_de_pastas(origem, ['HQs/Mangás=Mangás'])
confere(set(mapa) == {'poesia', 'HQs', 'Mangás', 'novashqs', 'novasHQSS', 'Vazia'},
        'o mapa acha as pastas imediatas, a subpasta conhecida novasHQSS e a pasta extra Mangás', sorted(mapa))
confere(G.mapa_de_pastas(origem, incluir_conhecidas=True) == mapa,
        '--incluir-conhecidas acha a pasta de mangás já conhecida sem digitar o caminho')
sem_mangas = tmp / 'sem-mangas'; (sem_mangas / 'HQs').mkdir(parents=True)
confere('Mangás' not in G.mapa_de_pastas(sem_mangas, incluir_conhecidas=True),
        '--incluir-conhecidas não reclama quando a pasta extra não existe')
confere(G.entradas_da_pasta(origem / 'poesia', 'poesia', {}) == ['capa.jpg', 'Coração - Autora.epub',
                                                                 'No arquivo/Mais fundo/Prosador - Autor.epub',
                                                                 'No arquivo/Poema em Prosa.txt', 'Outra pasta/nao entra.txt'],
        'pasta de livros: o primeiro nível entra pelo nome e o que está em subpasta entra com o caminho; a listagem e o gerador ficam de fora')
confere(G.entradas_da_pasta(origem / 'poesia', 'poesia', {}, descer=False) == ['capa.jpg', 'Coração - Autora.epub'],
        'descer=False (--sem-subpastas) fica só no primeiro nível, como era antes')
confere(G.arquivos_em_subpasta(origem / 'poesia' / 'No arquivo') == ['Mais fundo/Prosador - Autor.epub', 'Poema em Prosa.txt'],
        'da subpasta só entram os livros: imagem e lixo de pasta não viram linha')
confere(G.subpasta_ignorada('.cache') and G.subpasta_ignorada('__MACOSX') and not G.subpasta_ignorada('No arquivo'),
        'pasta escondida e pasta de sistema não são estante de livro')
confere(G.entradas_da_pasta(origem / 'HQs', 'HQs', {('HQs', 'Mangás'): 'Mangás', ('novashqs', 'novas'): 'novasHQSS'}) == ['100 Balas', 'Akira', 'solto.cbr'],
        'pasta de HQ: subpasta de série entra pelo nome e o arquivo dentro dela não; Mangás, que ganhou listagem própria, não é série')
confere(G.entradas_da_pasta(origem / 'novashqs', 'novashqs', imp.SUBPASTAS_LISTADAS) == ['solto.cbz'],
        'novashqs/novas não vira série: é a listagem novasHQSS')
confere(G.parse_incluir('HQs\\Mangás=Mangás') == (pathlib.Path('HQs/Mangás'), 'Mangás'),
        '--incluir aceita barra do Windows e nome explícito')
for ruim in ('../fora', '/absoluto', 'C:/fora', '', '.', '..'):
    try: G.caminho_relativo(ruim); levantou = False
    except ValueError: levantou = True
    confere(levantou, f'caminho relativo perigoso é recusado: {ruim!r}')
for ruim in ('HQs=', 'HQs=../fora', 'HQs=nome.txte'):
    try: G.parse_incluir(ruim); levantou = False
    except ValueError: levantou = True
    confere(levantou, f'--incluir com nome inválido é recusado: {ruim!r}')
conflito = tmp / 'conflito'
(conflito / 'Duplicada').mkdir(parents=True); (conflito / 'duplicada').mkdir()
try: G.mapa_de_pastas(conflito); levantou = False
except ValueError as e: levantou = 'duas pastas' in str(e)
confere(levantou, 'nomes que só diferem em maiúsculas não viram duas listagens em conflito')

s = io.StringIO()
with contextlib.redirect_stdout(s): codigo = G.main(['--origem', str(origem), '--destino', str(destino), '--incluir', 'HQs/Mangás=Mangás', '--conferir'])
confere(codigo == 0 and 'Nada foi gravado' in s.getvalue() and (destino / 'poesia.txte').read_bytes() == antigo_poesia
        and not (destino / 'HQs.txte').exists() and (destino / 'Sumiu.txte').exists(),
        '--conferir mostra a prévia e não grava nada', s.getvalue().strip())

rel = G.gerar(origem, destino, incluir=['HQs/Mangás=Mangás'])
confere(rel['inalteradas'] == ['poesia'] and (destino / 'poesia.txte').read_bytes() == antigo_poesia,
        'mesma lista de nomes preserva os bytes existentes, sem trocar ordem/encoding à toa', rel)
confere(rel['sub'] == {'poesia': 3}, 'o relatório conta quantos arquivos vieram de subpasta', rel.get('sub'))
confere(set(rel['novas']) == {'HQs', 'Mangás', 'novashqs', 'novasHQSS'} and rel['vazias'] == ['Vazia'] and rel['sem_pasta'] == ['Sumiu'],
        'gera as novas, não sobrescreve pasta vazia sem --forcar e mantém listagem de pasta ausente', rel)
bruto = (destino / 'poesia.txte').read_bytes()
confere(bruto == antigo_poesia and (destino / 'HQs.txte').read_bytes().decode('cp850').splitlines() == ['100 Balas', 'Akira', 'solto.cbr']
        and b'\r\n' in (destino / 'HQs.txte').read_bytes(),
        'as listagens saem em CP850 com CRLF, como o importador já espera')
confere((destino / 'Mangás.txte').read_bytes().decode('cp850').splitlines() == ['naruto.cbz']
        and (destino / 'novasHQSS.txte').read_bytes().decode('cp850').splitlines() == ['1984 (em quadrinhos).pdf'],
        'Mangás e novasHQSS ganham listagem própria')
confere(sorted((destino / 'poesia.txte').read_bytes().decode('cp850').splitlines()) == sorted(antigo_poesia.decode('cp850').splitlines())
        and 'imagem.jpg' not in (destino / 'poesia.txte').read_text(encoding='cp850')
        and 'Do Lixo' not in (destino / 'poesia.txte').read_text(encoding='cp850'),
        'a listagem gravada carrega os caminhos das subpastas, sem a imagem nem a pasta de sistema')
lidas = imp.ler_listagens(destino)
confere(lidas['HQs'] == ['100 Balas', 'Akira', 'solto.cbr'] and lidas['novasHQSS'] == ['1984 (em quadrinhos).pdf']
        and 'Mangás' not in lidas['HQs'] and lidas['Mangás'] == ['naruto.cbz'],
        'o importador lê as listagens geradas sem transformar Mangás em série de HQs', lidas)
antes = {p.name: p.read_bytes() for p in destino.glob('*.txte')}
rel2 = G.gerar(origem, destino, incluir=['HQs/Mangás=Mangás'])
confere(not rel2['novas'] and not rel2['alteradas'] and {p.name: p.read_bytes() for p in destino.glob('*.txte')} == antes,
        'rodar de novo não muda nada', rel2)
rel3 = G.gerar(origem, destino, incluir=['HQs/Mangás=Mangás'], forcar=True)
confere((destino / 'Vazia.txte').read_bytes() == b'' and 'Vazia' in rel3['alteradas'] and rel3['esvaziadas'] == ['Vazia'],
        'com --forcar, pasta vazia pode esvaziar a listagem, e o relatório diz isso', rel3)
toca(origem / 'Unicode', 'Café 📚.epub')
rel4 = G.gerar(origem, destino, incluir=['HQs/Mangás=Mangás'])
confere(rel4['novas'] == ['Unicode'] and rel4['utf8'] == ['Unicode']
        and imp.ler_listagens(destino)['Unicode'] == ['Café 📚.epub'],
        'nome fora do CP850 vira UTF-8 com aviso, e o importador lê', rel4)
antes_unicode = (destino / 'Unicode.txte').read_bytes()
rel5 = G.gerar(origem, destino, incluir=['HQs/Mangás=Mangás'])
confere(not rel5['novas'] and not rel5['alteradas'] and not rel5['utf8']
        and (destino / 'Unicode.txte').read_bytes() == antes_unicode and not list(destino.glob('*.tmp')),
        'a listagem UTF-8 também fica imóvel na repetição, sem temporário sobrando', rel5)
toca(origem / 'poesia' / 'No arquivo', 'Outro Poema.epub')
s = io.StringIO()
with contextlib.redirect_stdout(s): codigo = G.main(['--origem', str(origem), '--destino', str(destino), '--incluir', 'HQs/Mangás=Mangás', '--conferir'])
confere(codigo == 0 and '(4 em subpastas)' in s.getvalue(), 'a prévia diz quantos arquivos da pasta vêm de subpasta', s.getvalue().strip())
s = io.StringIO()
with contextlib.redirect_stdout(s): codigo = G.main(['--origem', str(origem), '--destino', str(destino), '--sem-subpastas', '--conferir'])
confere(codigo == 0 and 'poesia.txte' in s.getvalue() and 'subpastas)' not in s.getvalue(),
        '--sem-subpastas pela linha de comando: a prévia mostra a listagem sem os caminhos de subpasta', s.getvalue().strip())
s = io.StringIO()
with contextlib.redirect_stdout(s): codigo = G.main(['--origem', str(origem), '--destino', str(destino), '--incluir-conhecidas', '--conferir'])
confere(codigo == 0 and 'Nada foi gravado' in s.getvalue(), '--incluir-conhecidas funciona pela linha de comando')

errada = tmp / 'errada'; (errada / 'Nada a ver').mkdir(parents=True)
try: G.gerar(errada, destino); levantou = False
except ValueError as e: levantou = 'nenhuma pasta encontrada casa' in str(e)
confere(levantou, 'origem que não parece a biblioteca é recusada quando já há listagens conhecidas')
s = io.StringIO()
with contextlib.redirect_stdout(s): codigo = G.main(['--origem', str(tmp / 'nao-existe'), '--destino', str(destino)])
confere(codigo == 2 and 'Não foi possível gerar' in s.getvalue(), 'origem inexistente devolve erro claro')

bat = (RAIZ / 'Gerar listagens.bat').read_text(encoding='utf-8')
confere('tools\\gerar_listagens.py' in bat and bat.find('--conferir') < bat.rfind('tools\\gerar_listagens.py')
        and 'CONFIRMA' in bat and '--incluir-conhecidas' in bat and 'atualizar.py' not in bat and 'importar_digital.py' not in bat,
        'o wrapper de Windows mostra a prévia, pergunta antes de gravar e não chama o importador/painel')
confere((RAIZ / 'referencias' / 'LEIAME.md').is_file(), 'referencias/ tem LEIAME de guarda e fronteira')
ativos = [p for p in list((RAIZ / 'tools').rglob('*.py')) + list((RAIZ / 'src').rglob('*')) + list((RAIZ / '.github').rglob('*.yml'))
          if p.is_file() and p.suffix in ('.py', '.js', '.html', '.css', '.yml') and 'referencias/' in p.read_text(encoding='utf-8', errors='ignore')
          and p.resolve() != (QA / 'gerar_listagens.py').resolve()]
confere(not ativos, 'nenhum código ativo importa ou lê referencias/', [str(p.relative_to(RAIZ)) for p in ativos])

confere(imp.divide_linha('poesia', 'No arquivo/Outro Poema.epub') == ('poesia/No arquivo', 'Outro Poema.epub')
        and imp.divide_linha('poesia', 'No arquivo\\Mais fundo\\Prosador - Autor.epub') == ('poesia/No arquivo/Mais fundo', 'Prosador - Autor.epub')
        and imp.raiz('poesia/No arquivo') == 'poesia',
        'o importador lê o caminho com subpasta como pasta do arquivo, e a estante continua sendo o primeiro nível')
r = imp._linha_nova('poesia/No arquivo', 'Livro de Estreia.epub', {})
confere((r['pasta'], r['arquivo'], r['eixo'], r['genero'], r['obs']) == ('poesia/No arquivo', 'Livro de Estreia.epub', '8', 'poesia', 'novo'),
        'um arquivo em subpasta recebe a classificação padrão da estante, não vira estante nova')
corpo = imp.texto_inventario([dict(pasta='poesia/No arquivo', arquivo='Dois.epub', formato='epub', tipo='livro', titulo='Dois',
                                  autor='B', catalogo='', eixo='8', genero='poesia', marcadores='', obs='')])
confere(corpo.splitlines()[0] == '\t'.join(imp.COLUNAS) and 'poesia/No arquivo\tDois.epub' in corpo,
        'o caminho com subpasta cabe na coluna `pasta` do inventário, sem coluna nova')


# ───────────── prateleira de categorias, nome canônico e estante mais funda ─────────────
# Árvore falsa que imita o computador do Lucas: a raiz tem 7 pastas, as categorias moram um nível abaixo de duas
# delas, uma subcategoria funda não é estante, uma pasta está vazia e há mangás.
ESTANTES = ['Contos & Crônicas', 'Terror & Horror', 'Clássicos & Épicos', 'Suspense & Thriller', 'Filosofia',
            'Psicologia', 'Psicanálise', 'HQs', 'Livros (revisar)', 'Revistas']
pa, pd = tmp / 'pc', tmp / 'listagens-pc'
toca(pa / 'Ficção e Literatura' / 'Contos & Cronicas', 'Conto Um.epub')
toca(pa / 'Ficção e Literatura' / 'Terror e horror', 'Terror Um.epub')
toca(pa / 'Ficção e Literatura' / 'Clássicos & Épicos', 'Epico.epub')
toca(pa / 'Ficção e Literatura' / 'Ficcção cientifica & Fantasia', 'Junta.epub')
(pa / 'Ficção e Literatura' / 'Suspense & Thriller').mkdir(parents=True)
toca(pa / 'Não Ficção' / 'Filosofia', 'Filosofia Um.epub')
toca(pa / 'Não Ficção' / 'Filosofia' / 'Subcategoria', 'Fundo.epub')
toca(pa / 'Não Ficção' / 'Psicologia', 'Psicologia Um.epub')
toca(pa / 'Não Ficção' / 'Psicologia' / 'Psicanálise', 'Skinner - Sobre o Comportamento.epub')
toca(pa / 'HQs', 'solto.cbr')
toca(pa / 'HQs' / '100 Balas', '100 Balas #01.cbz')
toca(pa / 'NovasHQs', 'novo.cbz')
toca(pa / 'Livros', 'Livro Solto.epub')
toca(pa / 'Revistas', 'Revista 1.pdf')
toca(pa / 'RAMATIS', 'Ramatis.epub')
pd.mkdir(parents=True)
(pd / 'Contos e cronicas.txte').write_bytes('Conto Antigo.epub\r\n'.encode('cp850'))
(pd / 'Suspense & Thriller.txte').write_bytes('Suspense Antigo.epub\r\n'.encode('cp850'))

G.estantes_do_inventario = lambda: list(ESTANTES)                     # as estantes que o inventário chamaria assim
G._cobertura = lambda entradas: {}
notas = {}
mapa_pc = G.mapa_de_pastas(pa, conhecidas=ESTANTES, notas=notas)
confere(set(mapa_pc) == {'Contos & Crônicas', 'Terror & Horror', 'Clássicos & Épicos', 'Suspense & Thriller',
                         'Filosofia', 'Psicologia', 'Psicanálise', 'HQs', 'NovasHQs', 'Revistas'},
        'a prateleira de categorias não vira listagem: quem vira é cada categoria, com o nome canônico', sorted(mapa_pc))
confere('Ficção e Literatura' not in mapa_pc and 'Não Ficção' not in mapa_pc,
        'a prateleira em si fica de fora das listagens')
confere(mapa_pc['Contos & Crônicas'] == pa / 'Ficção e Literatura' / 'Contos & Cronicas'
        and mapa_pc['Terror & Horror'] == pa / 'Ficção e Literatura' / 'Terror e horror',
        'Contos & Cronicas vira Contos & Crônicas e Terror e horror vira Terror & Horror (acento e caixa não criam listagem nova)')
confere('Ficcção cientifica & Fantasia' not in mapa_pc and 'ficcao cientifica e fantasia' not in mapa_pc
        and any('Ficcção cientifica & Fantasia' in n for _c, n, _m in notas.get('pendentes', [])),
        'pasta que junta duas estantes do inventário não é gerada nem adivinhada: fica pendente e é dita', notas)
confere(mapa_pc['Psicanálise'] == pa / 'Não Ficção' / 'Psicologia' / 'Psicanálise',
        'estante conhecida que mora mais fundo continua estante, em vez de virar caminho dentro da mãe')
confere('Livros (revisar)' not in mapa_pc and 'Livros' not in mapa_pc
        and any(n == 'Livros' for _c, n, _m in notas.get('pendentes', [])),
        'a pasta Livros fica pendente de triagem: não é gerada como Livros (revisar) com outro conteúdo', notas.get('pendentes'))
confere('RAMATIS' not in mapa_pc and any(n == 'RAMATIS' for _c, n, _m in notas.get('pendentes', [])),
        'RAMATIS fica pendente (destino por assunto, sem estante própria nesta rodada)', notas.get('pendentes'))
chaves = [G.chave_de_nome(n) for n in mapa_pc]
confere(len(set(chaves)) == len(chaves), 'nenhum nome de listagem duplica outro só pela grafia', sorted(chaves))

proprias = set(mapa_pc.values())
entradas_psicologia = G.entradas_da_pasta(pa / 'Não Ficção' / 'Psicologia', 'Psicologia', {}, True, proprias)
confere(entradas_psicologia == ['Psicologia Um.epub'],
        'o arquivo de Psicanálise não entra em Psicologia: sem isso ele viraria proposta duplicada', entradas_psicologia)
confere(G.entradas_da_pasta(pa / 'Não Ficção' / 'Psicologia' / 'Psicanálise', 'Psicanálise', {}, True, proprias)
        == ['Skinner - Sobre o Comportamento.epub'], 'o arquivo de Psicanálise entra na listagem de Psicanálise')
confere(G.entradas_da_pasta(pa / 'Não Ficção' / 'Filosofia', 'Filosofia', {}, True, proprias)
        == ['Filosofia Um.epub', 'Subcategoria/Fundo.epub'],
        'subcategoria que não é estante entra com o caminho dentro da listagem da mãe')
confere(G.entradas_da_pasta(pa / 'HQs', 'HQs', {}, True, proprias) == ['100 Balas', 'solto.cbr'],
        'em pasta de quadrinhos a série continua entrando pelo nome')

rel_pc = G.gerar(pa, pd, conferir=True)
confere(rel_pc['vazias'] == ['Suspense & Thriller']
        and (pd / 'Suspense & Thriller.txte').read_bytes() == 'Suspense Antigo.epub\r\n'.encode('cp850'),
        'pasta vazia não sobrescreve listagem que tem conteúdo', rel_pc['vazias'])
confere(('Contos e cronicas', 'Contos & Crônicas', False) in rel_pc['orfas'] and (pd / 'Contos e cronicas.txte').exists(),
        'a listagem antiga que o nome novo substitui é anunciada como órfã e não é apagada', rel_pc['orfas'])
confere(pd.exists() and sorted(p.name for p in pd.glob('*.txte')) == ['Contos e cronicas.txte', 'Suspense & Thriller.txte'],
        '--conferir não grava listagem nenhuma', sorted(p.name for p in pd.glob('*.txte')))
confere(not any(p.name.endswith('.tmp') for p in pd.iterdir()), '--conferir não deixa temporário')

G.gerar(pa, pd)
lidas_pc = imp.ler_listagens(pd)
confere(lidas_pc['Contos & Crônicas'] == ['Conto Um.epub'] and 'Contos & Cronicas' not in lidas_pc,
        'a listagem gravada usa o nome canônico', sorted(lidas_pc))
# Livro Solto.epub (pasta Livros) e Ramatis.epub (pasta RAMATIS) ficam fora de propósito: as duas pastas são
# pendentes de triagem/destino e não são geradas (assertivas acima); os demais plantados têm que aparecer.
plantados = {'Conto Um.epub', 'Terror Um.epub', 'Epico.epub', 'Filosofia Um.epub', 'Fundo.epub',
             'Psicologia Um.epub', 'Skinner - Sobre o Comportamento.epub', 'solto.cbr', 'novo.cbz',
             'Revista 1.pdf'}
vistos_nas_listas = {linha.rsplit('/', 1)[-1] for linhas in lidas_pc.values() for linha in linhas}
confere(plantados <= vistos_nas_listas, 'nenhum arquivo plantado fica fora de todas as listagens',
        sorted(plantados - vistos_nas_listas))

antes_pc = {p.name: p.read_bytes() for p in pd.glob('*.txte')}
rel_pc2 = G.gerar(pa, pd)
confere(not rel_pc2['novas'] and not rel_pc2['alteradas'] and {p.name: p.read_bytes() for p in pd.glob('*.txte')} == antes_pc,
        'rodar de novo com categoria e nome canônico não muda nada', rel_pc2['alteradas'])

# --como-antes reproduz o comportamento antigo: cada pasta imediata da origem vira uma listagem só
mapa_antes = G.mapa_de_pastas(pa, categorias=[], mapear=False, descobrir=False)
confere(set(mapa_antes) == {'Ficção e Literatura', 'Não Ficção', 'HQs', 'NovasHQs', 'Livros', 'Revistas', 'RAMATIS'},
        '--como-antes volta a fazer uma listagem por pasta imediata', sorted(mapa_antes))

# o aviso que faltava: a listagem nova deixaria linhas do inventário sem conferência
imp.ler_inventario = lambda: [dict(pasta='Contos & Crônicas', arquivo='Conto Um.epub'),
                              dict(pasta='Contos & Crônicas', arquivo='Conto Que Sumiu.epub'),
                              dict(pasta='Psicologia', arquivo='Psicologia Um.epub'),
                              dict(pasta='Revistas', arquivo='Outro.epub')]
G._cobertura = cobertura_real
rel_cob = G.gerar(pa, pd, conferir=True)
confere(rel_cob['cobertura'].get('Contos & Crônicas') == (1, 2)
        and rel_cob['cobertura'].get('Psicologia') == (1, 1),
        'a prévia conta quantas linhas do inventário cada listagem cobriria', rel_cob['cobertura'])
confere(any('Conto Que Sumiu' in l or ('Contos & Crônicas' in l and '1 de 2' in l)
            for l in G.texto_relatorio(rel_cob, conferir=True).splitlines()),
        'a prévia avisa, com número, quantas linhas ficariam ausente')
confere('Filosofia' in rel_cob['sem_inventario'] and 'Contos & Crônicas' not in rel_cob['sem_inventario'],
        'a prévia separa a listagem nova sem nenhuma linha no inventário (viraria proposta dobrada) da que tem',
        rel_cob['sem_inventario'])
confere(rel_cob['cobertura'].get('Revistas') == (0, 1),
        'a linha do inventário que a listagem nova não cobre também é contada, mesmo valendo zero', rel_cob['cobertura'])
imp.ler_inventario = lambda: []

# ───────────── variantes de nome (tabela), pendências por série/coleção e Volumes únicos como soltos ─────────────
pb = tmp / 'pc-variantes'
toca(pb / 'Não Ficção' / 'Psicologia' / 'História Fundamentos e Introduções', 'HistFund.epub')
toca(pb / 'Não Ficção' / 'Ciências' / 'I.A', 'Ia Livro.epub')
toca(pb / 'Não Ficção' / '90 minutos', 'Serie 90.epub')
toca(pb / 'Não Ficção' / 'O Livro D', 'Colecao D.epub')
toca(pb / 'Não Ficção' / 'Negócios e Gestão', 'Negocios Livro.epub')
toca(pb / 'HQs' / 'Volumes únicos', 'Grossa Um.pdf', 'Grossa Dois.cbz')
toca(pb / 'HQs' / 'Serie Exemplo', 'Edicao 01.cbr')
toca(pb / 'Revistas' / 'Cult', 'Revista Cult.epub')
ESTANTES2 = ['Psicologia', 'Ciências', 'História, Fundamentos e Introduções (Psicologia)', 'Inteligência Artificial',
             'HQs', 'Revistas']
notas2 = {}
mapa_v = G.mapa_de_pastas(pb, conhecidas=ESTANTES2, notas=notas2)
confere(mapa_v.get('História, Fundamentos e Introduções (Psicologia)')
        == pb / 'Não Ficção' / 'Psicologia' / 'História Fundamentos e Introduções',
        'variante de nome sem o sufixo (Psicologia) é descoberta com o nome canônico', sorted(mapa_v))
confere('Inteligência Artificial' not in mapa_v
        and any(n == 'I.A' for _c, n, _m in notas2.get('pendentes', [])),
        'pasta I.A incompleta fica pendente explícita (Via A): não gera Inteligência Artificial pela metade', notas2.get('pendentes'))
confere('Negócios e Gestão' not in mapa_v
        and any(n == 'Negócios e Gestão' for _c, n, _m in notas2.get('pendentes', [])),
        'Negócios e Gestão incompleta fica pendente explícita (Via A): listagem antiga mantida, nenhum ausente novo', notas2.get('pendentes'))
confere(not any(k in mapa_v for k in ('90 minutos', 'O Livro D', 'I.A'))
        and {n for _c, n, _m in notas2.get('pendentes', [])} >= {'90 minutos', 'O Livro D'},
        'pastas por série/coleção (90 minutos, O Livro D) ficam pendentes e não viram listagem própria', notas2.get('pendentes'))
entradas_v = G.entradas_da_pasta(pb / 'HQs', 'HQs', {}, True, set(mapa_v.values()))
confere(entradas_v == ['Grossa Dois.cbz', 'Grossa Um.pdf', 'Serie Exemplo'],
        'Volumes únicos emite os basenames dos arquivos soltos; série continua entrando pelo nome', entradas_v)
confere(not any('/' in e for e in entradas_v),
        'arquivo solto de Volumes únicos não ganha prefixo de pasta (casa com a linha plana do inventário)', entradas_v)

shutil.rmtree(tmp, ignore_errors=True)
print('ERROS:', len(erros))
for e in erros: print('  ', e)
sys.exit(1 if erros else 0)
