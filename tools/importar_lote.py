#!/usr/bin/env python3
"""Aplica um lote explícito do inventário ao Catálogo Mestre, sem varrer outras listagens.

Uso: python tools/importar_lote.py biblioteca-virtual/lotes/2027-01-01.tsv [--conferir]
O lote contém apenas pasta e arquivo; título, autor, formato, eixo e marcadores vêm do
inventário normal. Entradas existentes são reutilizadas e o restante do catálogo é
preservado. As trilhas são verificadas e sincronizadas antes de gravar qualquer coisa.
Este modo não considera os demais arquivos novos das listagens desatualizadas; não os
marca como ausentes nem altera o inventário ou seu resumo.
"""
import argparse
import csv
import pathlib
import re
import sys

import importar_digital as digital
from parse_catalog import parse
from sincronizar_trilhas import TRILHAS, sincronizar, chave, autor


def aplicar(md, inventario, pares, trilhas):
    if len(pares) != len(set(pares)):
        raise ValueError('Lote contém arquivo repetido')
    por_par = {}
    for linha in inventario:
        por_par.setdefault((linha['pasta'], linha['arquivo']), []).append(linha)
    selecionados = []
    for par in pares:
        linhas = por_par.get(par, [])
        if len(linhas) != 1 or digital.tem_obs(linhas[0], 'ausente'):
            raise ValueError(f'Arquivo ausente ou ambíguo no inventário: {par}')
        selecionados.append(linhas[0])
    obras = digital.obras_do_inventario(selecionados)
    if len(obras) != len(pares):
        raise ValueError('O lote contém mais de um arquivo para uma mesma obra; revise antes de prosseguir')
    existentes = parse(md)
    for obra in obras.values():
        iguais = [b for b in existentes if chave(b['t']) == chave(obra['t']) and autor(b['a']) == autor(obra['a'])]
        if len(iguais) > 1:
            raise ValueError(f'Obra ambígua no catálogo: {obra["t"]} | {obra["a"]}')
        if iguais:
            alvo = iguais[0]
            linhas = md.split('\n')
            texto_antigo = digital._linha(alvo['t'], alvo['a'], alvo['tags'])
            pos = [i for i, linha in enumerate(linhas) if linha == texto_antigo]
            if len(pos) != 1:
                raise ValueError(f'Linha de catálogo ambígua: {obra["t"]}')
            if 'tenho-digital' not in alvo['tags']:
                linhas[pos[0]] = digital._linha(alvo['t'], alvo['a'], alvo['tags'] + ['tenho-digital'])
                md = '\n'.join(linhas)
        else:
            eixo = obra['eixo']
            linhas = md.split('\n')
            inicio = next((i for i, linha in enumerate(linhas) if re.match(rf'^###\s+17\.{eixo}\s', linha)), None)
            if inicio is None:
                raise ValueError(f'Subseção 17.{eixo} não encontrada para {obra["t"]}')
            fim = next((i for i in range(inicio + 1, len(linhas)) if linhas[i].startswith(('### ', '## '))), len(linhas))
            tabelas = [i for i in range(inicio, fim) if digital._celulas(linhas[i])]
            if not tabelas:
                raise ValueError(f'Tabela vazia na subseção 17.{eixo}')
            linhas.insert(tabelas[-1] + 1, digital._linha(obra['t'], obra['a'], digital.tags_da_obra(obra)))
            md = '\n'.join(linhas)
            existentes = parse(md)
    return sincronizar(md, trilhas)[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('lote', type=pathlib.Path)
    parser.add_argument('--conferir', action='store_true')
    args = parser.parse_args()
    with args.lote.open(encoding='utf-8', newline='') as f:
        reader = csv.DictReader(f, delimiter='\t')
        if reader.fieldnames != ['pasta', 'arquivo']:
            sys.exit('Cabeçalho do lote deve ser pasta e arquivo')
        pares = [(r['pasta'], r['arquivo']) for r in reader]
    antigo = digital.CATALOGO.read_text(encoding='utf-8')
    try:
        novo = aplicar(antigo, digital.ler_inventario(digital.INVENTARIO), pares, TRILHAS.read_text(encoding='utf-8'))
    except ValueError as exc:
        sys.exit(f'Lote inválido; nenhum arquivo gravado: {exc}')
    antes, depois = len(parse(antigo)), len(parse(novo))
    print(f'{len(pares)} arquivos selecionados · catálogo: {antes} → {depois} itens')
    if novo == antigo:
        print('Nada mudou.')
    elif args.conferir:
        print('O catálogo seria atualizado; nenhum arquivo foi gravado.')
    else:
        digital.CATALOGO.write_text(novo, encoding='utf-8', newline='\n')
        print('Catálogo atualizado; gere os derivados com tools/build_catalog.py e tools/build.py.')


if __name__ == '__main__':
    main()
