"""Aceite do lote de 01/01/2027: escopo, obras, trilhas e repetibilidade."""
import csv
import json
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / 'tools'))
import importar_digital as digital  # noqa: E402
from importar_lote import aplicar  # noqa: E402
from build_catalog import id_arquivo  # noqa: E402

BASE = '195c81cc2f6e955b53b1d0717ad4f2a230f090f4'
def anterior(nome):
    return subprocess.check_output(['git', 'show', f'{BASE}:{nome}'], cwd=RAIZ).decode('utf-8')

def ler(nome):
    return json.loads((RAIZ / nome).read_text(encoding='utf-8'))

base, atual = json.loads(anterior('src/catalog.json')), ler('src/catalog.json')
trilhas_base, trilhas = json.loads(anterior('src/trilhas.json')), ler('src/trilhas.json')
fixture = ler('tools/qa/fixtures/lote_2027.json')
assert len(base) == 2654 and len(atual) == 2696
chave = lambda b: (b[0], b[1])
antes, depois = {chave(b): b for b in base}, {chave(b): b for b in atual}
assert len(antes) == len(base) and len(depois) == len(atual)
assert len(depois.keys() - antes.keys()) == 42 and not antes.keys() - depois.keys()
assert len(trilhas_base) == 82 and len(trilhas) == 90
assert [len(t['itens']) for t in fixture] == [14, 9, 13, 10, 12, 11, 13, 9, 12, 20, 14, 14]
tr_por_tag = {t[0]: t for t in trilhas}
for esperado in fixture:
    t = tr_por_tag[esperado['tag']]
    assert t[1] == esperado['nome']
    assert [atual[i][:2] for i in t[3]] == esperado['itens'], t[1]
    assert all(0 <= i < len(atual) and t[0] in atual[i][2].split() for i in t[3])
# Todas as trilhas fora das quatro expansões mantêm os itens, sua ordem e a descrição.
expansoes = {fixture[i]['tag'] for i in (0, 2, 10, 11)}
for antiga in trilhas_base:
    if antiga[0] in expansoes:
        continue
    nova = tr_por_tag[antiga[0]]
    assert antiga[:3] == nova[:3] and antiga[4] == nova[4]
    assert [base[i][:2] for i in antiga[3]] == [atual[i][:2] for i in nova[3]], antiga[1]
for titulo, autor in [('Alienação e Liberdade', 'Frantz Fanon'), ('Os Próprios Deuses', 'Isaac Asimov'),
                       ('A Cidade das Damas', 'Christine de Pizan'), ('O Fascismo Eterno', 'Umberto Eco'),
                       ('O eterno fascismo', 'Umberto Eco')]:
    assert sum(chave(x) == (titulo, autor) for x in atual) == 1
    assert (titulo, autor) in antes
assert depois['O eterno fascismo', 'Umberto Eco'] == antes['O eterno fascismo', 'Umberto Eco']
for titulo in ('Quarto de Despejo', 'Stonehenge', 'Antropologia e Imagem', 'Os Números'):
    assert not any(k[0].casefold() == titulo.casefold() for k in depois.keys() - antes.keys())
# Nenhuma linha anterior do inventário é alterada; o lote é exatamente as 46 novas linhas.
inv_antigo = list(csv.DictReader(anterior('biblioteca-virtual/inventario.tsv').splitlines(), delimiter='\t'))
inventario = digital.ler_inventario(digital.INVENTARIO)
assert inventario[:len(inv_antigo)] == inv_antigo
novas = inventario[len(inv_antigo):]
with (RAIZ / 'biblioteca-virtual/lotes/2027-01-01.tsv').open(encoding='utf-8', newline='') as f:
    pares = [(r['pasta'], r['arquivo']) for r in csv.DictReader(f, delimiter='\t')]
assert len(novas) == len(pares) == len(set(pares)) == 46
assert {(r['pasta'], r['arquivo']) for r in novas} == set(pares)
assert sum(r['formato'] == 'pdf' for r in novas) == 7 and sum(r['formato'] == 'epub' for r in novas) == 39
for r in novas:
    obra = depois[(r['catalogo'] or r['titulo'], r['autor'])]
    assert 'tenho-digital' in obra[2].split()
    assert id_arquivo(r['pasta'], r['arquivo']) in obra[6][4].split(), r['arquivo']
md = digital.CATALOGO.read_text(encoding='utf-8')
assert aplicar(md, inventario, pares, digital.RAIZ.joinpath('catalogo/trilhas.md').read_text(encoding='utf-8')) == md

def cobertura(catalogo, roteiros):
    usados = {i for t in roteiros for i in t[3]}
    return len(catalogo), len(roteiros), len(usados), len(catalogo) - len(usados)
assert cobertura(base, trilhas_base) == (2654, 82, 617, 2037)
assert cobertura(atual, trilhas) == (2696, 90, 718, 1978)
print('OK: lote, duplicatas, 12 listas ordenadas, trilhas preservadas, inventário e cobertura')
print('ERROS: 0')
