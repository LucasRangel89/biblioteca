"""Proteções para a comparação explícita de falhas anteriores."""
import contextlib
import io
import tempfile
from pathlib import Path

import conferencia_publicacao as c


def escrever(raiz, nome, texto):
    p = raiz / nome
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(texto, encoding='utf-8')


def bloqueia(funcao, *args):
    try:
        with contextlib.redirect_stdout(io.StringIO()): funcao(*args)
    except SystemExit:
        return True
    return False


with tempfile.TemporaryDirectory(prefix='teste-conferencia-') as tmp:
    base, atual = Path(tmp) / 'base', Path(tmp) / 'atual'
    for p in (base, atual):
        p.mkdir()
        escrever(p, 'src/dados.json', '{}')
        escrever(p, 'catalogo/dados.txt', 'original')
        escrever(p, 'biblioteca-virtual/dados.txt', 'original')
        escrever(p, 'tools/atualizar.py', "from pathlib import Path\nPath('catalogo/dados.txt').write_text('alterado')\n")
        escrever(p, 'tools/qa/exemplo.py', "import sys\nprint('FALHOU problema antigo')\nsys.exit(1)\n")
    # A mesma falha é anotada; um arquivo de teste mudado não recebe a exceção.
    with contextlib.redirect_stdout(io.StringIO()) as saida:
        c.verificar_testes(base, atual, ['exemplo'])
    assert 'AVISO CONHECIDO' in saida.getvalue()
    escrever(atual, 'tools/qa/exemplo.py', "import sys\nprint('FALHOU problema antigo')\nsys.exit(1)\n# teste alterado\n")
    assert bloqueia(c.verificar_testes, base, atual, ['exemplo'])
    escrever(atual, 'tools/qa/exemplo.py', (base / 'tools/qa/exemplo.py').read_text())
    # Dados alterados impedem tanto a exceção de teste quanto a de importação.
    escrever(atual, 'catalogo/dados.txt', 'conteúdo novo')
    assert bloqueia(c.verificar_testes, base, atual, ['exemplo'])
    assert bloqueia(c.verificar_gerados, base, atual)
    # Uma falha nova é bloqueada, mesmo que os dados estejam iguais.
    escrever(atual, 'catalogo/dados.txt', 'original')
    escrever(atual, 'tools/qa/exemplo.py', "import sys\nprint('FALHOU problema novo')\nsys.exit(1)\n")
    assert bloqueia(c.verificar_testes, base, atual, ['exemplo'])
print('OK: divergência igual é informada; alterações e falhas novas bloqueiam a publicação')
print('ERROS: 0')
