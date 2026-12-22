"""Compara a fonte e testa, no navegador, tipos e ordem das 82 trilhas."""
import collections
import json
import os
import re
import sys
from pathlib import Path

from caminhos import PAINEL_LIMPO, RAIZ
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(RAIZ / 'tools'))
from build_catalog import ler_trilhas  # noqa: E402
from parse_catalog import SRC, parse  # noqa: E402

trilhas = json.loads((RAIZ / 'src/trilhas.json').read_text(encoding='utf-8'))
catalogo = json.loads((RAIZ / 'src/catalog.json').read_text(encoding='utf-8'))
texto = (RAIZ / 'catalogo/trilhas.md').read_text(encoding='utf-8')
avisos = []
geradas = ler_trilhas(parse(SRC.read_text(encoding='utf-8')), avisos)
assert not avisos, avisos
assert geradas == trilhas, 'A ordem, o texto ou os itens gerados não correspondem à fonte.'
partes = re.split(r'^##\s+\d+\.\s+', texto, flags=re.M)[1:]
assert len(partes) == len(trilhas) == 82
assert sum(len(re.findall(r'^\d+\.\s+.+?\s+\|\s+.+$', p, re.M)) for p in partes) == sum(len(t[3]) for t in trilhas) == 713
assert collections.Counter(t[4] for t in trilhas) == {'livros': 62, 'hqs': 12, 'hibrida': 8}
expected = next(t for t in trilhas if t[0] == 'trilha-lovecraft-quadrinhos')
nomes_esperados = [catalogo[i][0] for i in expected[3]]

with sync_playwright() as p:
    opcoes = {'headless': True}
    if os.environ.get('BIBLIOTECA_QA_CHROMIUM'):
        opcoes.update(executable_path=os.environ['BIBLIOTECA_QA_CHROMIUM'], args=['--no-sandbox'])
    browser = p.chromium.launch(**opcoes)
    page = browser.new_page(viewport={'width': 1280, 'height': 900})
    erros = []
    page.on('pageerror', lambda e: erros.append(str(e)))
    page.goto(PAINEL_LIMPO)
    page.wait_for_timeout(500)
    if page.locator('#aviso .pri').is_visible(): page.locator('#aviso .pri').click()
    resumo = '82 trilhas · 62 de livros · 12 de HQs · 8 híbridas'
    assert resumo in page.locator('#p-trilhas-inicio').inner_text()
    page.locator('#p-trilhas-inicio [data-ir=trilhas]').click()
    page.wait_for_timeout(600)
    assert resumo in page.locator('#v-trilhas [data-k=roteiros]').inner_text()
    assert page.locator('#p-trilhas .li').count() == 82
    assert page.locator('[data-tr-atalho=hqs]').is_visible()
    assert page.locator('[data-tr-atalho=hibrida]').is_visible()
    assert page.locator('[data-tr-atalho=hqs]').inner_text() == '12 trilhas HQs'
    assert page.locator('[data-tr-atalho=hibrida]').inner_text() == '8 trilhas Híbridas'
    tipo = page.locator('[data-tr-f=tipo]')
    for valor, n in [('hqs', 12), ('hibrida', 8), ('livros', 62), ('', 82)]:
        tipo.select_option(valor)
        assert page.locator('#p-trilhas .li').count() == n, (valor, page.locator('#p-trilhas .li').count())
    # Cada filtro conserva a mesma interseção ao ser combinado com o tipo HQ.
    ids = lambda: set(page.locator('#p-trilhas .li').evaluate_all('(es) => es.map(e => e.dataset.trilha)'))
    tipo.select_option('hqs'); hqs = ids()
    for campo, valor in [('eixo', '7'), ('tema', 'horror'), ('dif', '1'), ('posse', 'todos'), ('progresso', 'nao-iniciada')]:
        page.locator('[data-tr-limpar]').click()
        page.locator(f'[data-tr-f={campo}]').select_option(valor)
        filtradas = ids()
        tipo.select_option('hqs')
        assert ids() == hqs & filtradas, campo
    page.locator('[data-tr-limpar]').click()
    for ordem in ('ordem', 'perto', 'agora'):
        page.locator(f'#p-trilhas .seg [data-v={ordem}]').click()
        assert page.locator(f'#p-trilhas .seg [data-v={ordem}]').get_attribute('aria-pressed') == 'true'
        assert page.locator('#p-trilhas .li').count() == 82
    page.locator('[data-tr-atalho=hqs]').click()
    assert tipo.input_value() == 'hqs'
    assert page.locator('[data-tr-atalho=hqs]').get_attribute('aria-pressed') == 'true'
    query = page.locator('[data-tr-f=q]')
    query.fill('lovecraft')
    alvo = page.locator('[data-trilha=trilha-lovecraft-quadrinhos]')
    assert alvo.is_visible() and alvo.locator('.tr-tipo-hqs').inner_text() == 'HQ'
    page.locator('[data-tr-f=posse]').select_option('todos')
    assert alvo.is_visible()  # o tipo e a busca continuam combinados com a posse
    page.locator('[data-tr-f=posse]').select_option('')
    alvo.click()
    assert page.locator('#dlg .tr-tipo-hqs').inner_text() == 'HQ'
    assert page.locator('#dlg .tr-l li .li-m b').all_text_contents() == nomes_esperados
    assert 'Porta de entrada: ' + nomes_esperados[0] in page.locator('#dlg').inner_text()
    assert 'Para começar agora:' in page.locator('#dlg').inner_text()
    assert page.locator('#dlg .tr-l li .col-acervo').count() == len(nomes_esperados)
    assert page.locator('#dlg .tr-l .capa').count() == len(nomes_esperados)  # espaço para capa, inclusive quando ainda não há imagem
    page.keyboard.press('Escape')
    page.locator('[data-tr-limpar]').click()
    page.locator('[data-tr-atalho=hibrida]').click()
    alvo = page.locator('[data-trilha=trilha-horror-cosmico]')
    assert alvo.locator('.tr-tipo-hibrida').inner_text() == 'Híbrida'
    alvo.click()
    assert page.locator('#dlg .tr-tipo-hibrida').inner_text() == 'Híbrida'
    assert set(page.locator('#dlg .tr-formato').all_text_contents()) == {'HQ', 'Livro'}
    page.keyboard.press('Escape')
    page.locator('#nav [data-ir=recs]').click()
    assert resumo in page.locator('#p-trilhas-atalho').inner_text()
    assert not erros, erros
    page.close()
    for largura in (320, 360):
        phone = browser.new_page(viewport={'width': largura, 'height': 800}, is_mobile=True, has_touch=True)
        phone.goto(PAINEL_LIMPO); phone.wait_for_timeout(300)
        if phone.locator('#aviso .pri').is_visible(): phone.locator('#aviso .pri').click()
        phone.locator('#nav-m [data-ir=trilhas]').click()
        assert phone.locator('[data-tr-atalho=hqs]').is_visible()
        assert phone.evaluate('document.documentElement.scrollWidth <= innerWidth')
        phone.locator('[data-tr-atalho=hqs]').click()
        assert phone.locator('#p-trilhas .li').count() == 12
        phone.locator('[data-trilha=trilha-lovecraft-quadrinhos]').click()
        assert phone.locator('#dlg .tr-tipo-hqs').is_visible()
        assert phone.evaluate('document.documentElement.scrollWidth <= innerWidth')
        phone.close()
    browser.close()
print('OK: fonte única, contagens, filtros, selos, ordem, atalhos e celular')
print('ERROS: 0')
