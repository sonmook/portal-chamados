"""Uma parte aprovada ou um relatório antigo não aprovam a homologação inteira."""
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import time
from types import SimpleNamespace
from unittest.mock import patch

from django.test import SimpleTestCase
from scripts import homologar_navegador as conjunto


class HomologacaoConjuntaTests(SimpleTestCase):
    codigos = {f'HF-{i:02}' for i in range(1, 16)} | {f'IN-{i:02}' for i in range(1, 7)}

    def setUp(self):
        revisao = patch.object(conjunto, 'revisao_execucao', return_value='a'*40)
        revisao.start()
        self.addCleanup(revisao.stop)

    def relatorio(self, backend='postgresql'):
        return {'status': 'aprovado', 'versao': '1.20.0', 'commit': 'a'*40,
            'resultados': [{'codigo': c, 'resultado': 'aprovado'} for c in sorted(self.codigos)],
            'ambiente': {'backend': backend, 'recuperacao_verificada': True,
                'bancos_temporarios_criados': 2, 'bancos_temporarios_removidos': 2}}

    def test_cenario_ignorado_duplicado_ou_versao_antiga_nao_aprova(self):
        with TemporaryDirectory() as tmp:
            caminho = Path(tmp)/'resultados.json'
            casos = []
            r = self.relatorio(); r['resultados'][0]['resultado'] = 'ignorado'; casos.append(r)
            r = self.relatorio(); r['resultados'][1]['codigo'] = r['resultados'][0]['codigo']; casos.append(r)
            r = self.relatorio(); r['versao'] = '1.19.1'; casos.append(r)
            for r in casos:
                caminho.write_text(json.dumps(r))
                with self.assertRaises(ValueError):
                    conjunto.conferir_relatorio(caminho, self.codigos, 'postgresql', time.time(), '1.20.0')

    def test_recuperacao_limpeza_e_relatorio_novo_sao_obrigatorios(self):
        with TemporaryDirectory() as tmp:
            caminho = Path(tmp)/'resultados.json'
            for mudanca in ({'recuperacao_verificada': False}, {'bancos_temporarios_removidos': 1}, {'backend': 'sqlite'}):
                r = self.relatorio(); r['ambiente'].update(mudanca)
                caminho.write_text(json.dumps(r))
                with self.assertRaises(ValueError):
                    conjunto.conferir_relatorio(caminho, self.codigos, 'postgresql', time.time(), '1.20.0')
            caminho.write_text(json.dumps(self.relatorio()))
            os.utime(caminho, (time.time()-60, time.time()-60))
            with self.assertRaisesRegex(ValueError, 'novo'):
                conjunto.conferir_relatorio(caminho, self.codigos, 'postgresql', time.time(), '1.20.0')

    def test_falha_no_segundo_processo_nao_aproveita_sucesso_antigo(self):
        with TemporaryDirectory() as tmp:
            raiz = Path(tmp); (raiz/'VERSION').write_text('1.20.0\n')
            pasta = raiz/'artifacts/homologacao-funcional'
            (pasta/'prbs').mkdir(parents=True)
            (pasta/'prbs/resultados.json').write_text('{"status":"aprovado"}')
            chamadas = []
            def executar(comando, **kwargs):
                chamadas.append(comando)
                if len(chamadas) == 1:
                    (pasta/'resultados.json').write_text(json.dumps(self.relatorio('sqlite')))
                    return SimpleNamespace(returncode=0)
                return SimpleNamespace(returncode=9)
            with patch.object(conjunto, 'ROOT', raiz), patch.object(conjunto.sys, 'argv', ['homologar_navegador.py']), \
                    patch.object(conjunto.subprocess, 'run', side_effect=executar), self.assertRaises(RuntimeError):
                conjunto.main()
            resumo = json.loads((pasta/'resumo.json').read_text())
            self.assertEqual(resumo['status'], 'falhou')
            self.assertEqual(resumo['total_cenarios'], 21)
            self.assertEqual([r['nome'] for r in resumo['roteiros']], ['atendimento'])
            self.assertEqual(len(chamadas), 2)

    def test_terceiro_processo_falha_sem_aprovar_os_29_anteriores(self):
        with TemporaryDirectory() as tmp:
            raiz = Path(tmp); (raiz/'VERSION').write_text('1.21.0\n')
            pasta = raiz/'artifacts/homologacao-funcional'
            chamadas = []
            def executar(comando, **kwargs):
                indice = len(chamadas); chamadas.append(comando)
                if indice == 2:
                    return SimpleNamespace(returncode=9)
                _, _, arquivo, codigos = conjunto.ROTEIROS[indice]
                r = self.relatorio('sqlite'); r['versao'] = '1.21.0'
                r['resultados'] = [{'codigo': c, 'resultado': 'aprovado'} for c in codigos]
                alvo = pasta/arquivo; alvo.parent.mkdir(parents=True, exist_ok=True)
                alvo.write_text(json.dumps(r))
                return SimpleNamespace(returncode=0)
            with patch.object(conjunto, 'ROOT', raiz), patch.object(conjunto.sys, 'argv', ['homologar_navegador.py']), \
                    patch.object(conjunto.subprocess, 'run', side_effect=executar), self.assertRaises(RuntimeError):
                conjunto.main()
            resumo = json.loads((pasta/'resumo.json').read_text())
            self.assertEqual((resumo['status'], resumo['total_cenarios'], len(chamadas)), ('falhou', 29, 3))

    def test_revisao_ausente_nao_aprova(self):
        with TemporaryDirectory() as tmp:
            caminho = Path(tmp)/'resultados.json'
            r = self.relatorio(); r['commit'] = None
            caminho.write_text(json.dumps(r))
            with self.assertRaisesRegex(ValueError, 'Revisão Git'):
                conjunto.conferir_relatorio(caminho, self.codigos, 'postgresql', time.time(), '1.20.0')

    def test_conjunto_exige_30_mudancas_e_totaliza_59_cenarios(self):
        with TemporaryDirectory() as tmp:
            raiz = Path(tmp); (raiz/'VERSION').write_text('1.23.0\n')
            pasta = raiz/'artifacts/homologacao-funcional'
            chamadas = []
            def executar(comando, **kwargs):
                indice = len(chamadas); chamadas.append(comando)
                _, _, arquivo, codigos = conjunto.ROTEIROS[indice]
                r = self.relatorio('sqlite'); r['versao'] = '1.23.0'
                r['execucao_revisoes'] = dict(inicio=True, acoes=True, encerramento=True, comparacao=True)
                r['consulta_relatos'] = dict(relatos=True, retomada=True, contexto=True, janela=True)
                r['orientacao_consulta'] = dict(conflito=True, diagnostico=True, diferencas=True, aceite=True)
                r['navegacao_planejamento'] = dict(transferencia=True, retomada=True, janela=True, rascunho=True)
                r['resultados'] = [{'codigo': c, 'resultado': 'aprovado'} for c in sorted(codigos)]
                alvo = pasta/arquivo; alvo.parent.mkdir(parents=True, exist_ok=True)
                alvo.write_text(json.dumps(r))
                return SimpleNamespace(returncode=0)
            with patch.object(conjunto, 'ROOT', raiz), patch.object(conjunto.sys, 'argv', ['homologar_navegador.py']), \
                    patch.object(conjunto.subprocess, 'run', side_effect=executar):
                conjunto.main()
            resumo = json.loads((pasta/'resumo.json').read_text())
            self.assertEqual((resumo['status'], resumo['total_cenarios']), ('aprovado', 59))
            self.assertEqual([r['cenarios'] for r in resumo['roteiros']], [21, 8, 30])
            mud = pasta/'mudancas/resultados.json'
            r = json.loads(mud.read_text()); r['resultados'].pop()
            mud.write_text(json.dumps(r))
            with self.assertRaises(ValueError):
                conjunto.conferir_relatorio(mud, conjunto.ROTEIROS[2][3], 'sqlite', time.time(), '1.23.0')

    def test_melhorias_ausentes_ou_falsas_nao_aprovam(self):
        with TemporaryDirectory() as tmp:
            caminho = Path(tmp)/'resultados.json'
            for flags in (None, dict(inicio=True, acoes=True, encerramento=True, comparacao=False)):
                r = self.relatorio('sqlite')
                r['resultados'] = [{'codigo': c, 'resultado': 'aprovado'} for c in conjunto.ROTEIROS[2][3]]
                r['execucao_revisoes'] = flags
                caminho.write_text(json.dumps(r))
                with self.assertRaisesRegex(ValueError, 'quatro melhorias'):
                    conjunto.conferir_relatorio(caminho, conjunto.ROTEIROS[2][3], 'sqlite', time.time(), '1.20.0')

    def test_indicadores_de_consulta_ausentes_incompletos_ou_falsos_nao_aprovam(self):
        with TemporaryDirectory() as tmp:
            caminho=Path(tmp)/'resultados.json'
            completo=dict(relatos=True,retomada=True,contexto=True,janela=True)
            for flags in (None,{}, {k:v for k,v in completo.items() if k!='janela'},
                    *[{**completo,c:False} for c in completo]):
                r=self.relatorio('sqlite')
                r['resultados']=[dict(codigo=c,resultado='aprovado') for c in conjunto.ROTEIROS[2][3]]
                r['execucao_revisoes']=dict(inicio=True,acoes=True,encerramento=True,comparacao=True)
                r['consulta_relatos']=flags
                caminho.write_text(json.dumps(r))
                with self.assertRaisesRegex(ValueError,'relatos e consulta'):
                    conjunto.conferir_relatorio(caminho,conjunto.ROTEIROS[2][3],'sqlite',time.time(),'1.20.0')

    def test_orientacao_consulta_e_revisao_esperada_obrigatorias(self):
        with TemporaryDirectory() as tmp:
            caminho = Path(tmp)/'resultados.json'
            completo = dict(conflito=True,diagnostico=True,diferencas=True,aceite=True)
            casos = [None,{}, {k:v for k,v in completo.items() if k!='aceite'},
                *[{**completo,c:False} for c in completo], {**completo,'aceite':1},
                {**completo,'aceite':'true'}, {**completo,'extra':True}]
            for flags in casos:
                r=self.relatorio('sqlite')
                r['resultados']=[dict(codigo=c,resultado='aprovado') for c in conjunto.ROTEIROS[2][3]]
                r['execucao_revisoes']=dict(inicio=True,acoes=True,encerramento=True,comparacao=True)
                r['consulta_relatos']=dict(relatos=True,retomada=True,contexto=True,janela=True)
                r['orientacao_consulta']=flags
                caminho.write_text(json.dumps(r))
                with self.subTest(flags=flags), self.assertRaisesRegex(ValueError,'orientação e consulta'):
                    conjunto.conferir_relatorio(caminho,conjunto.ROTEIROS[2][3],'sqlite',time.time(),'1.20.0','a'*40)
            r['orientacao_consulta']=completo
            r['commit']='b'*40
            caminho.write_text(json.dumps(r))
            with self.assertRaisesRegex(ValueError,'Revisão Git diferente'):
                conjunto.conferir_relatorio(caminho,conjunto.ROTEIROS[2][3],'sqlite',time.time(),'1.20.0','a'*40)

    def test_navegacao_planejamento_exige_todos_booleanos_e_cenarios_novos(self):
        completo=dict(transferencia=True,retomada=True,janela=True,rascunho=True)
        invalidos=[None,{},*[{k:v for k,v in completo.items() if k!=c} for c in completo],
            *[{**completo,c:valor} for c in completo for valor in (False,1,'true',None)],
            {**completo,'extra':True}]
        with TemporaryDirectory() as tmp:
            caminho=Path(tmp)/'resultados.json'
            r=self.relatorio('sqlite')
            r['resultados']=[dict(codigo=c,resultado='aprovado') for c in sorted(conjunto.ROTEIROS[2][3])]
            r['execucao_revisoes']=dict(inicio=True,acoes=True,encerramento=True,comparacao=True)
            r['consulta_relatos']=dict(relatos=True,retomada=True,contexto=True,janela=True)
            r['orientacao_consulta']=dict(conflito=True,diagnostico=True,diferencas=True,aceite=True)
            for flags in invalidos:
                r['navegacao_planejamento']=flags
                caminho.write_text(json.dumps(r))
                with self.subTest(flags=flags),self.assertRaisesRegex(ValueError,'navegação e planejamento'):
                    conjunto.conferir_relatorio(caminho,conjunto.ROTEIROS[2][3],'sqlite',time.time(),'1.20.0','a'*40)
            r['navegacao_planejamento']=completo
            caminho.write_text(json.dumps(r))
            self.assertEqual(conjunto.conferir_relatorio(caminho,conjunto.ROTEIROS[2][3],'sqlite',time.time(),'1.20.0','a'*40),r)
            for codigo in ('MUD-27','MUD-28','MUD-29','MUD-30'):
                copia={**r,'resultados':[c for c in r['resultados'] if c['codigo']!=codigo]}
                caminho.write_text(json.dumps(copia))
                with self.subTest(codigo=codigo),self.assertRaises(ValueError):
                    conjunto.conferir_relatorio(caminho,conjunto.ROTEIROS[2][3],'sqlite',time.time(),'1.20.0','a'*40)
