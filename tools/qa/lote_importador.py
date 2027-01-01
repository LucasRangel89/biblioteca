"""Testes unitários do importador restrito a um lote explícito."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from importar_lote import aplicar
from importar_digital import sincronizar, tem_obs

MD = '''# Catálogo
## 6. Romances históricos
| Título | Autor | Tags |
|---|---|---|
| Já existe | Autora | #F #d1 |
## 17. Biblioteca virtual
### 17.6 Romances históricos
| Título | Autor | Tags |
|---|---|---|
| Outro | Outro autor | #F #tenho-digital |
'''
TRILHAS = '''## 1. Trilha
`#trilha-exemplo`
1. Já existe | Autora
2. Livro novo | Autor
'''
def linha(t, a, arquivo):
    return dict(pasta='Fantasia', arquivo=arquivo, formato='epub', tipo='livro', titulo=t,
                autor=a, catalogo='', eixo='6', genero='F', marcadores='fantasia', obs='confirmado-lote')


class Lote(unittest.TestCase):
    def setUp(self):
        self.inv = [linha('Já existe', 'Autora', 'a.epub'), linha('Livro novo', 'Autor', 'b.epub'), linha('Fora', 'Outro', 'fora.epub')]
        self.pares = [('Fantasia', 'a.epub'), ('Fantasia', 'b.epub')]

    def test_importa_somente_selecionados_e_eh_idempotente(self):
        novo = aplicar(MD, self.inv, self.pares, TRILHAS)
        self.assertIn('| Já existe | Autora | #F #d1 #tenho-digital #trilha-exemplo |', novo)
        self.assertIn('| Livro novo | Autor | #F #fantasia #tenho-digital #trilha-exemplo |', novo)
        self.assertNotIn('| Fora |', novo)
        self.assertEqual(novo, aplicar(novo, self.inv, self.pares, TRILHAS))

    def test_confirmado_nao_some_por_listagem_antiga_e_retorna_ao_fluxo_normal(self):
        item = linha('Livro novo', 'Autor', 'b.epub')
        sincronizar([item], {'Fantasia': []})
        self.assertFalse(tem_obs(item, 'ausente'))
        self.assertTrue(tem_obs(item, 'confirmado-lote'))
        sincronizar([item], {'Fantasia': ['b.epub']})
        self.assertFalse(tem_obs(item, 'confirmado-lote'))
        sincronizar([item], {'Fantasia': []})
        self.assertTrue(tem_obs(item, 'ausente'))

    def test_listagem_antiga_nao_move_arquivo_confirmado_de_pasta(self):
        item = linha('Livro novo', 'Autor', 'b.epub')
        inventario = [item]
        sincronizar(inventario, {'Fantasia': [], 'Outra pasta': ['b.epub']})
        self.assertEqual(item['pasta'], 'Fantasia')
        self.assertTrue(tem_obs(item, 'confirmado-lote'))
        self.assertFalse(tem_obs(item, 'ausente'))
        self.assertEqual(len(inventario), 2)

    def test_rejeita_lote_ambiguo_e_trilha_invalida(self):
        for inv, pares, trilha in [(self.inv, self.pares + self.pares[:1], TRILHAS),
                                  (self.inv, self.pares + [('Fantasia', 'nao-existe.epub')], TRILHAS),
                                  (self.inv + [self.inv[0]], self.pares, TRILHAS),
                                  (self.inv, self.pares, TRILHAS.replace('Livro novo | Autor', 'Livro ausente | Autor'))]:
            with self.subTest(pares=pares), self.assertRaises(ValueError):
                aplicar(MD, inv, pares, trilha)


if __name__ == '__main__':
    resultado = unittest.TextTestRunner().run(unittest.defaultTestLoader.loadTestsFromTestCase(Lote))
    print('ERROS:', len(resultado.errors) + len(resultado.failures))
    sys.exit(0 if resultado.wasSuccessful() else 1)
