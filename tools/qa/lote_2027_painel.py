"""Abre as 12 trilhas do lote e confere visualmente os itens em ordem no painel."""
import json
import os
from pathlib import Path
from caminhos import PAINEL_LIMPO, RAIZ
from playwright.sync_api import sync_playwright

esperadas = json.loads((RAIZ / 'tools/qa/fixtures/lote_2027.json').read_text(encoding='utf-8'))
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
    page.locator('#nav [data-ir=trilhas]').click()
    assert page.locator('#p-trilhas .li').count() == 90
    for trilha in esperadas:
        alvo = page.locator(f"#p-trilhas [data-trilha={trilha['tag']}]")
        alvo.click()
        assert trilha['nome'] in page.locator('#dlg h2').inner_text()
        itens = page.locator('#dlg .tr-l li')
        titulos = itens.locator('.li-m b').all_text_contents()
        assert titulos == [x[0] for x in trilha['itens']], (trilha['nome'], titulos)
        assert itens.locator('.pill.col-acervo').count() > 0, trilha['nome']
        page.keyboard.press('Escape')
    page.locator('#nav [data-ir=geral]').click()
    campo = page.locator('#p-tab-geral input[type=search]')
    campo.fill('Sacramentadora')
    page.wait_for_timeout(500)
    linha = page.locator('#p-tab-geral tbody tr[data-id]').filter(has_text='Sacramentadora').first
    assert linha.is_visible()
    linha.click()
    assert 'Sacramentadora' in page.locator('#gaveta h2').inner_text()
    assert not erros, erros
    page.close()
    for largura in (320, 360):
        phone = browser.new_page(viewport={'width': largura, 'height': 800}, is_mobile=True, has_touch=True)
        phone.goto(PAINEL_LIMPO); phone.wait_for_timeout(300)
        if phone.locator('#aviso .pri').is_visible(): phone.locator('#aviso .pri').click()
        phone.locator('#nav-m [data-ir=trilhas]').click()
        phone.locator('[data-trilha=trilha-brandon-sanderson]').click()
        assert phone.locator('#dlg .tr-l li').count() == 13
        assert phone.evaluate('document.documentElement.scrollWidth <= innerWidth')
        phone.close()
    browser.close()
print('OK: 12 trilhas abertas, ordem, posse, livro novo e celular')
print('ERROS: 0')
