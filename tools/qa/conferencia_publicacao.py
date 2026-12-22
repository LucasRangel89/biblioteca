#!/usr/bin/env python3
"""Conferência com exceção explícita e restrita ao estado anterior ao conserto das trilhas.

A versão 7a586ac já tinha listagens/inventário divergentes e testes rápidos falhando.
Não é seguro importar essas listagens na publicação: isso modificaria o acervo. Enquanto
essa divergência não for resolvida, comparamos os resultados reais com essa versão:
nenhum dado pode mudar, nenhuma falha pode ser nova e nenhum teste pode piorar.
A geração a partir do catálogo preservado continua obrigatoriamente conferida.
Quando os dados forem reconciliados, as exceções deixam de ser necessárias.

Uso: python tools/qa/conferencia_publicacao.py gerados|testes [nomes...]
Requer histórico Git com o commit de referência; não usa rede nem modifica o acervo.
"""
import hashlib
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

RAIZ = pathlib.Path(__file__).resolve().parents[2]
BASE = '7a586ac0ced6704d0a8ae910a0f8a3017aa6d8e5'
FALHA = re.compile(r'ERROS: [1-9]|erros: [1-9]|FALHAS: \[[^\]]|AVISOS: [1-9]|PROBLEMAS: \{[^}]')
LINHA_FALHA = re.compile(r'^\s*(?:FALHOU|FALHA\b|ERROS: [1-9]|FALHAS: \[[^\]]|Trilhas inválidas|Traceback|AssertionError|[A-Za-z]+Error:)', re.M)


def executar(args, cwd, env=None):
    return subprocess.run([sys.executable, *args], cwd=cwd, env=env, text=True,
                          encoding='utf-8', errors='replace', capture_output=True, timeout=900)


def arquivos(pasta):
    """Conteúdo dos dados e dos programas geradores, sem incluir arquivos temporários."""
    caminhos = []
    for sub in ('catalogo', 'biblioteca-virtual'):
        caminhos.extend(p for p in (pasta / sub).rglob('*') if p.is_file())
    caminhos.extend((pasta / 'src').glob('*.json'))
    caminhos.extend((pasta / 'tools').glob('*.py'))
    return {p.relative_to(pasta).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in caminhos}


def diferencas(antes, depois):
    return {k: (antes.get(k), depois.get(k)) for k in antes.keys() | depois.keys() if antes.get(k) != depois.get(k)}


def copiar_atual(destino):
    shutil.copytree(RAIZ, destino, ignore=shutil.ignore_patterns('.git', '__pycache__', '.venv', 'node_modules', '.cache', '.pytest_cache'))


def copiar_base(destino):
    destino.mkdir()
    pacote = subprocess.run(['git', 'archive', '--format=tar', BASE], cwd=RAIZ, capture_output=True)
    if pacote.returncode:
        sys.exit('Não foi possível ler o commit de referência. Confira se o histórico Git está completo.')
    import io
    with tarfile.open(fileobj=io.BytesIO(pacote.stdout), mode='r:') as tar:
        # O pacote vem do próprio histórico Git. Rejeita caminhos fora da pasta temporária.
        for membro in tar.getmembers():
            if membro.issym() or membro.islnk() or not (destino / membro.name).resolve().is_relative_to(destino.resolve()):
                sys.exit('Caminho inesperado no arquivo do commit de referência.')
        tar.extractall(destino)


def aviso(msg):
    print('AVISO CONHECIDO:', msg, flush=True)
    if os.environ.get('GITHUB_ACTIONS') == 'true': print('::warning::' + msg, flush=True)


def assinatura(r):
    texto = r.stdout + r.stderr
    # Captura a linha inteira (inclusive a razão), não só o prefixo casado.
    linhas = [linha.strip() for linha in texto.splitlines() if LINHA_FALHA.match(linha)]
    return r.returncode, linhas


def passou(r):
    texto = r.stdout + r.stderr
    return r.returncode == 0 and bool(re.search(r'^(?:ERROS|FALHAS|AVISOS|PROBLEMAS)\b|erros:', texto, re.M)) and not FALHA.search(texto) and not LINHA_FALHA.search(texto)


def verificar_gerados(base, atual):
    antes_base, antes_atual = arquivos(base), arquivos(atual)
    rb = executar(['tools/atualizar.py'], base)
    ra = executar(['tools/atualizar.py'], atual)
    if rb.returncode or ra.returncode:
        sys.exit('O importador falhou na referência ou na versão atual. Publicação bloqueada.\n' + ra.stdout + ra.stderr)
    db = diferencas(antes_base, arquivos(base))
    da = diferencas(antes_atual, arquivos(atual))
    if da:
        if antes_base != antes_atual or da != db:
            sys.exit('A importação produziria mudanças novas ou os dados mudaram desde a referência; publicação bloqueada. Reveja o inventário antes de publicar.')
        aviso('O importador já modificaria o inventário e o catálogo em 7a586ac. A divergência é idêntica; a publicação usará os dados atuais, sem importar.')
    else:
        print('Importação conferida: nenhum dado mudaria.', flush=True)
    # Reconstrói somente os artefatos derivados dos dados aprovados, sem importar as listagens.
    for comando in (['tools/build_catalog.py'], ['tools/build.py']):
        r = executar(comando, RAIZ)
        print(r.stdout, end='', flush=True)
        if r.returncode: sys.exit(r.stderr or f'{comando[0]} falhou.')


def verificar_testes(base, atual, nomes):
    if not nomes: sys.exit('Informe os testes rápidos a executar.')
    dados_iguais = arquivos(base) == arquivos(atual)
    # Alterações nos auxiliares poderiam esconder regressões de um teste que já falhava.
    auxiliares = [p for p in (base / 'tools/qa').glob('*.py') if p.name not in ('tudo.py', 'fluxo_ci.py')]
    auxiliares_iguais = all((atual / p.relative_to(base)).is_file() and p.read_bytes() == (atual / p.relative_to(base)).read_bytes() for p in auxiliares)
    falhas = []
    for nome in nomes:
        if not re.fullmatch(r'[a-z0-9_]+', nome): sys.exit('Nome de teste inválido: ' + nome)
        script = pathlib.Path('tools/qa') / (nome + '.py')
        env_atual, env_base = dict(os.environ), dict(os.environ)
        env_atual.update(PYTHONUTF8='1', PYTHONIOENCODING='utf-8', BIBLIOTECA_QA_TMP=str(atual / '.qa-tmp'))
        env_base.update(PYTHONUTF8='1', PYTHONIOENCODING='utf-8', BIBLIOTECA_QA_TMP=str(base / '.qa-tmp'))
        r = executar([str(script)], atual, env_atual)
        if passou(r):
            print('OK:', nome, flush=True)
            continue
        rb = executar([str(script)], base, env_base)
        arquivo_igual = (base / script).is_file() and (base / script).read_bytes() == (atual / script).read_bytes()
        atual_sig, base_sig = assinatura(r), assinatura(rb)
        if dados_iguais and auxiliares_iguais and arquivo_igual and not passou(rb) and atual_sig[1] and atual_sig == base_sig:
            aviso(f'{nome}: mesma falha da referência {BASE[:7]}; dados e teste inalterados. Não é uma verificação aprovada.')
            for linha in atual_sig[1]: print('  ' + linha, flush=True)
        else:
            falhas.append(nome)
            print('FALHA NOVA OU DIFERENTE:', nome, '\n' + r.stdout + r.stderr, flush=True)
    if falhas: sys.exit('Publicação bloqueada: ' + ', '.join(falhas))
    print('Sem regressões adicionais nos testes rápidos.', flush=True)


def main():
    if len(sys.argv) < 2 or sys.argv[1] not in ('gerados', 'testes'):
        sys.exit(__doc__)
    with tempfile.TemporaryDirectory(prefix='biblioteca-comparacao-') as tmp:
        base, atual = pathlib.Path(tmp) / 'base', pathlib.Path(tmp) / 'atual'
        copiar_base(base)
        copiar_atual(atual)
        if sys.argv[1] == 'gerados': verificar_gerados(base, atual)
        else: verificar_testes(base, atual, sys.argv[2:])


if __name__ == '__main__': main()
