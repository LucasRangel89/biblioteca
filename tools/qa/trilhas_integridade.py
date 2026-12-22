"""As 82 trilhas geradas reproduzem a fonte única, sem perder itens ou ordem."""
import collections
import json
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / 'tools'))
from build_catalog import _norm, ler_trilhas  # noqa: E402
from parse_catalog import SRC, parse  # noqa: E402

md = (RAIZ / 'catalogo/trilhas.md').read_text(encoding='utf-8')
trilhas = json.loads((RAIZ / 'src/trilhas.json').read_text(encoding='utf-8'))
catalogo = json.loads((RAIZ / 'src/catalog.json').read_text(encoding='utf-8'))
avisos = []
assert ler_trilhas(parse(SRC.read_text(encoding='utf-8')), avisos) == trilhas
assert not avisos, avisos
partes = re.split(r'^##\s+\d+\.\s+', md, flags=re.M)[1:]
assert len(partes) == len(trilhas) == 82
assert collections.Counter(t[4] for t in trilhas) == {'livros': 62, 'hqs': 12, 'hibrida': 8}
total, anotacoes = 0, []
for parte, trilha in zip(partes, trilhas):
    itens = re.findall(r'^\d+\.\s+(.+?)\s+\|\s+(.+?)\s*$', parte, re.M)
    assert len(itens) == len(trilha[3]), trilha[1]
    for (titulo, autor), i in zip(itens, trilha[3]):
        assert _norm(titulo) == _norm(catalogo[i][0]), (trilha[1], titulo, catalogo[i][0])
        if _norm(autor) != _norm(catalogo[i][1]): anotacoes.append((titulo, autor))
        total += 1
assert total == 713
# Três informações textuais adicionais permanecem na fonte; não são descartadas.
assert anotacoes == [
    ('Livro Tibetano dos Mortos (Bardo Thödol)', '(tradição tibetana)'),
    ('Guerra e Paz', 'Liev Tolstói (na prateleira consta Dostoiévski; autor correto: Tolstói)'),
    ('Trilogia Lovecraft', '(autor não informado)'),
]
print('OK: 82 trilhas e 713 itens, na ordem da fonte; três anotações textuais preservadas nela')
print('ERROS: 0')
