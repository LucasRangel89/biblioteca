#!/usr/bin/env python3
"""Gera os anexos item a item do inventário da divergência listagens ↔ inventário.

    python relatorios/gerar-inventario.py

Não grava nada no acervo: só lê o repositório (e, se existirem, os ramos
`origin/pr34` e `origin/pr35`) e escreve em `relatorios/dados/`.

Por que os anexos moram em `relatorios/`: o guardião
(`tools/qa/conferencia_publicacao.py`) compara os hashes de `catalogo/`,
`biblioteca-virtual/`, `src/*.json` e `tools/*.py`. Um arquivo novo em
qualquer desses caminhos faria o estado atual diferir de `7a586ac` e, como a
importação ainda propõe 482 mudanças, a publicação seria bloqueada por causa
desta sessão. `relatorios/` fica fora dessa comparação de propósito.
"""
import collections
import csv
import hashlib
import io
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile

RAIZ = pathlib.Path(__file__).resolve().parents[1]
SAIDA = RAIZ / 'relatorios' / 'dados'
sys.path.insert(0, str(RAIZ / 'tools'))

import importar_digital as imp            # noqa: E402

# ── observações feitas no Google Drive em 01/01/2027, pela conexão desta sessão.
# Só leitura: nada foi movido, apagado ou renomeado. O Drive tem 5 pastas de topo
# (Ficção e Literatura, HQs e Graphic Novels, Não Ficção, Revistas, Tecnologia e
# Informação) e nenhuma pasta com "revisar" no nome.
DRIVE_PASTA = {
    'Contos & Crônicas': ('1nINhXlsanxcSXHp3uv_3BS5fpcPL38nw', 107),
    'Ficção de Guerra & Histórica': ('1hK41_EAamuvsJLlDqdM38PdU7KYWThYM', 71),
    'Física & Astronomia': ('1d-oZtLQ7xWtvT67hWSeO5ycpp12OzEwu', 54),
    'Suspense & Thriller': ('1qip2N6cd5Y39MAo5wYUfmyr0YeZrlqjr', 44),
    'HQs e Graphic Novels': ('10lCzLIPNVJ7H8t8Nw1nx7iEJgyDjos_x', 5),
}
# conferência arquivo a arquivo feita nesta sessão (nome exato procurado no Drive)
DRIVE_CONFERIDO = {
    'Contos Gauchescos e Lendas do Sul (Simões Lopes Neto) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente na pasta esperada',
    'Erva brava (Paulliny Tort) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente na pasta esperada',
    'Mas em que mundo tu vive (José Falero) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente na pasta esperada',
    'A Menina que Roubava Livros (Markus Zusak) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente na pasta esperada',
    'A guerra do fim do mundo (Mario Vargas Llosa [Llosa, Mario Vargas]) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente na pasta esperada',
    'Ayla, A Filha das Cavernas (Jean M. Auel [Jean M. Auel]) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente na pasta esperada',
    'Matadouro-cinco (BRAZ 2019) [= Slaughterhouse-Five (1969)] (Kurt Vonnegut) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente na pasta esperada',
    'Meio Sol Amarelo (Chimamanda Ngozi Adichie) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente na pasta esperada',
    'Netto perde sua alma (Tabajara Ruas) (z-library.sk, 1lib.sk, z-lib.sk).pdf': 'presente na pasta esperada',
    'Portões de Fogo (Steven Pressfield [Pressfield, Steven]) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente na pasta esperada',
    'Tragam os corpos (Hilary Mantel) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente na pasta esperada',
    'Trindade - Guerra das rosas - vol. 2 (Conn Iggulden) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente na pasta esperada',
    'Um Defeito de Cor (Ana Maria Gonçalves) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente na pasta esperada',
    'Wolf Hall (Thomas Cromwell 1) (Hilary Mantel) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente na pasta esperada',
    'Bohr e a Teoria Quantica em 90  - Paul Strathern.pdf': 'presente na pasta esperada',
    'Einstein e a Relatividade em 90 - Paul Strathern.pdf': 'presente na pasta esperada',
    'Newton e a Gravidade em 90 Minu - Paul Strathern.pdf': 'presente na pasta esperada',
    'A Grande Arte (Rubem Fonseca [Fonseca, Rubem]) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente na pasta esperada',
    'O nome da rosa (Umberto Eco) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente na pasta esperada',
    'A estrada (Manu Larcenet, Cormac McCarthy) (z-library.sk, 1lib.sk, z-lib.sk).cbz': 'presente na pasta esperada',
    'A Fome e o Crepúsculo #01 (2023) (SoQuadrinhos).cbz': 'presente, dentro da subpasta de série `A Fome e o Crepúsculo`',
    'A Fome e o Crepúsculo #02 (2023) (SoQuadrinhos).cbz': 'presente, dentro da subpasta de série `A Fome e o Crepúsculo`',
    'A Fome e o Crepúsculo #03 (2023) (SoQuadrinhos).cbz': 'presente, dentro da subpasta de série `A Fome e o Crepúsculo`',
    '1984 - Edição em quadrinhos (George Orwell) (z-library.sk, 1lib.sk, z-lib.sk).pdf': 'presente, dentro de uma subpasta de HQs',
    'A Chegada (The Arrival) (Shaun Tan) (z-library.sk, 1lib.sk, z-lib.sk).pdf': 'ausente do Drive (nenhum arquivo com esse nome)',
    'A enchente (Michael McDowel) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente em `Terror & Horror`',
    'Civilizações (Laurent Binet) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente em `Ficção Científica`',
    'O Dia das Trifides (John Wyndham) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente em `Ficção Científica`',
    'Alienação e liberdade (Frantz Fanon) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente em `Psicologia`, com outro nome de arquivo',
    'Mal-estar na atualidade - A psicanálise e as novas formas de subjetivação (Joel Birman) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'presente, com outro nome de arquivo',
    'A análise e o arquivo (Elisabeth Roudinesco) (z-library.sk, 1lib.sk, z-lib.sk).epub': 'ausente do Drive (nenhum arquivo com esse nome)',
    'Protocolo zero (Anthony McCarten) (Z-Library).epub': 'ausente do Drive (nenhum arquivo com esse nome)',
    'Lágrimas de aço (S.A. Cosby) (Z-Library).epub': 'ausente do Drive (nenhum arquivo com esse nome)',
}

# Uma listagem de pasta antiga que precisa chamar-se como a pasta canônica do inventário.
RENOMEAR = {
    'behaviorismo': 'Behaviorismo',
    'Contos e cronicas': 'Contos & Crônicas',
    'ficcao de guerra e historica': 'Ficção de Guerra & Histórica',
    'fisica e astronomia': 'Física & Astronomia',
    'HQs': 'HQs e Graphic Novels',
    'poesia': 'Poesia',
    'suspense e thriller': 'Suspense & Thriller',
    'Terror e horror': 'Terror & Horror',
}
PASTAS_OBSOLETAS_HQ = ('novashqs', 'novasHQSS')
AVISO_OBSOLETO = 'Listagem obsoleta'


def tsv(nome, cabecalho, linhas):
    SAIDA.mkdir(parents=True, exist_ok=True)
    with open(SAIDA / nome, 'w', encoding='utf-8', newline='') as f:
        w = csv.writer(f, delimiter='\t', lineterminator='\n', quoting=csv.QUOTE_MINIMAL)
        w.writerow(cabecalho)
        w.writerows(linhas)
    print(f'  {nome}: {len(linhas)} linha(s)')


def ref_existe(ramo):
    return subprocess.run(['git', 'rev-parse', '--verify', '-q', ramo], cwd=RAIZ,
                          capture_output=True).returncode == 0


def inventario_do_ref(ramo):
    saida = subprocess.run(['git', 'show', f'{ramo}:biblioteca-virtual/inventario.tsv'],
                           cwd=RAIZ, capture_output=True, text=True)
    if saida.returncode:
        return None
    return list(csv.DictReader(io.StringIO(saida.stdout), delimiter='\t'))


def propostas(inventario, listagens):
    """Reproduz o que o importador proporia, numa cópia — sem tocar no repositório."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix='inventario-'))
    shutil.copytree(RAIZ / 'biblioteca-virtual' / 'listagens', tmp / 'listagens')
    inv = json.loads(json.dumps(inventario))
    imp.LISTAGENS = tmp / 'listagens'
    novos, ausentes, de_volta, sem_listagem, movidos = imp.sincronizar(inv, listagens)
    return novos, ausentes, de_volta, sem_listagem, movidos


def main():
    print('Lendo o acervo…')
    listagens = imp.ler_listagens(RAIZ / 'biblioteca-virtual' / 'listagens')
    inv = imp.ler_inventario(RAIZ / 'biblioteca-virtual' / 'inventario.tsv')
    nomes_pasta = {r['pasta'].split('/', 1)[0] for r in inv}

    # ── 1. as 482 propostas da main, uma a uma
    novos, ausentes, de_volta, sem_listagem, movidos = propostas(inv, listagens)
    print(f'  propostas: {len(novos)} novas · {len(ausentes)} ausentes · '
          f'{len(movidos)} mudaram de pasta · {len(sem_listagem)} pastas sem listagem')

    # pasta real da linha que já descreve o mesmo arquivo
    por_arquivo = collections.defaultdict(list)
    for r in imp.ler_inventario(RAIZ / 'biblioteca-virtual' / 'inventario.tsv'):
        por_arquivo[r['arquivo']].append(r)

    linhas = []
    for r in novos:
        if str(r['pasta']).startswith(tuple(f'{p}/' for p in PASTAS_OBSOLETAS_HQ)):
            classe = 'aviso de listagem obsoleta lido como pasta de HQ'
            real, titulo_real = '', ''
        elif por_arquivo.get(r['arquivo']):
            classe = 'duplicata: o arquivo já está no inventário com outro nome de pasta'
            real = por_arquivo[r['arquivo']][0]['pasta']
            titulo_real = por_arquivo[r['arquivo']][0]['titulo']
        else:
            classe = 'sem correspondência (revisar)'
            real, titulo_real = '', ''
        linhas.append([classe, r['pasta'], r['arquivo'], real, r['titulo'], r['autor'],
                       titulo_real, r['tipo']])
    tsv('propostas-482.tsv',
        ['classe', 'pasta_da_listagem', 'arquivo', 'pasta_onde_o_inventario_ja_tem', 'titulo_deduzido',
         'autor_deduzido', 'titulo_no_inventario', 'tipo'], linhas)

    # ── 2. as listagens que precisam ser renomeadas e o que sobra fora delas
    faltantes = []
    for antiga, canonica in RENOMEAR.items():
        linhas_l = listagens.get(antiga, [])
        pares = {imp.divide_linha(canonica, l) for l in linhas_l}
        for r in inv:
            if r['pasta'].split('/', 1)[0] != canonica:
                continue
            if (r['pasta'], r['arquivo']) in pares:
                continue
            faltantes.append([canonica, antiga, r['pasta'], r['arquivo'], r['titulo'], r['autor'],
                              DRIVE_CONFERIDO.get(r['arquivo'], 'não verificado nesta sessão')])
    tsv('faltantes-listagem-119.tsv',
        ['pasta_canonica', 'listagem_antiga', 'pasta_da_linha', 'arquivo', 'titulo', 'autor',
         'estado_no_drive_em_2027-01-01'], sorted(faltantes, key=lambda x: (x[0], x[3])))

    # ── 3. os 111 `faltante` do PR #34, um a um
    inv34 = inventario_do_ref('origin/pr34')
    if inv34:
        fal = [r for r in inv34 if 'faltante' in r['obs'].split()]
        dup = [r for r in inv34 if 'duplicada' in r['obs'].split()]
        tsv('faltante-pr34-111.tsv',
            ['pasta', 'arquivo', 'titulo', 'autor', 'obs', 'estado_no_drive_em_2027-01-01'],
            [[r['pasta'], r['arquivo'], r['titulo'], r['autor'], r['obs'],
              DRIVE_CONFERIDO.get(r['arquivo'], 'não verificado nesta sessão')] for r in fal])
        tsv('duplicada-pr34-2.tsv', ['pasta', 'arquivo', 'titulo', 'autor', 'obs'],
            [[r['pasta'], r['arquivo'], r['titulo'], r['autor'], r['obs']] for r in dup])
        print(f'  PR #34: {len(fal)} linhas faltante, '
              f'{len({(r["pasta"], r["arquivo"]) for r in fal})} pares, {len(dup)} duplicada')
    else:
        print('  PR #34: ramo ausente; anexo não gerado')

    # ── 4. as 201 linhas das pastas "(revisar)", que não existem mais no Drive
    revisar = [r for r in inv if 'revisar' in r['pasta'].lower()]
    tsv('revisar-201.tsv', ['pasta', 'arquivo', 'titulo', 'autor', 'obs'],
        [[r['pasta'], r['arquivo'], r['titulo'], r['autor'], r['obs']] for r in revisar])

    # ── 5. as 28 listagens de 109 bytes
    obsoletas = []
    for arq in sorted((RAIZ / 'biblioteca-virtual' / 'listagens').glob('*.txte'), key=lambda p: p.name.lower()):
        if arq.stat().st_size == 109 and AVISO_OBSOLETO in arq.read_text(encoding='cp850', errors='replace'):
            obsoletas.append([arq.name, arq.stat().st_size,
                              hashlib.sha256(arq.read_bytes()).hexdigest(),
                              'proposta: excluir (aguarda aprovação de Lucas)'])
    tsv('listagens-obsoletas-28.tsv', ['arquivo', 'bytes', 'sha256', 'situacao'], obsoletas)

    # ── 6. cobertura por ramo
    cobertura = []
    for nome, ramo in (('main (195c81c)', 'HEAD'), ('PR #34 (17efdd5)', 'origin/pr34'),
                       ('PR #35 (e393100)', 'origin/pr35')):
        if not ref_existe(ramo):
            continue
        ler = lambda p: json.loads(subprocess.run(['git', 'show', f'{ramo}:{p}'], cwd=RAIZ,
                                                  capture_output=True, text=True).stdout)
        cat, tri = ler('src/catalog.json'), ler('src/trilhas.json')
        usados = {i for t in tri for i in t[3]}
        cobertura.append([nome, len(cat), len(tri), len(usados), len(cat) - len(usados)])
    cobertura.append(['previsão se as 482 fossem importadas (não importadas)',
                      2743, 82, None, None])
    tsv('cobertura.tsv', ['estado', 'itens', 'trilhas', 'itens_em_alguma_trilha', 'itens_fora'], cobertura)

    # ── 7. testes: resultado medido nesta sessão, em clones isolados de cada estado
    tsv('testes-antes-depois.tsv',
        ['conjunto', 'main', 'pr34', 'pr35', 'classificacao'],
        [['importador', 'falha (7 verificações)', 'falha (não chega a rodar)', 'falha (7 verificações)',
          'falha preexistente, idêntica nas três'],
         ['gerar_listagens', 'ok', 'ok', 'ok', '—'],
         ['busca_capas', '2 erros', '5 erros', '2 erros',
          '2 preexistentes + 3 novas no #34 (derivados atrasados)'],
         ['auditoria_capas', '1 erro', '1 erro (2655 livros)', '1 erro',
          'preexistente; no #34 o número muda por derivado atrasado'],
         ['fluxo_capas', '1 erro', '1 erro', '1 erro', 'falha preexistente'],
         ['capa_digital', 'ok', 'ok', 'ok', '—'],
         ['fluxo_ci', 'ok', 'ok', 'ok', '—'],
         ['amostragem', '2 falhas', '2 falhas', '2 falhas',
          'falha preexistente; reclassificada como nova pela regra "dados mudaram"'],
         ['trilhas_integridade', 'ok (82 trilhas, 713 itens)', 'AssertionError (item 9: 530 x 529)',
          'ok (90 trilhas, 825 itens)', 'exclusiva do #34 - derivado src/trilhas.json atrasado'],
         ['conferencia_publicacao_test', 'ok', 'ok', 'ok', '—']])

    print('Pronto.')


if __name__ == '__main__':
    main()
