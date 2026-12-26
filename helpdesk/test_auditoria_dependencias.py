from copy import deepcopy
from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
import tempfile
from unittest import TestCase
from urllib.error import HTTPError, URLError

from scripts.auditar_dependencias import (AuditoriaBloqueada, ARQUIVOS, IDS, PYPI,
    avaliar, conferir_fontes, conferir_politica, conferir_relatorio, correcao_publicada, hash_lf)


AGORA = datetime(2026, 12, 26, 16, tzinfo=timezone.utc)


def relatorio(vulneravel=True):
    return {'dependencies': [{'name': 'pillow', 'version': '13.0.0', 'vulns':
        [{'id': 'CVE-2026-137940', 'aliases': ['GHSA-rr9w-vmjp-9cg9'], 'fix_versions': []}]
        if vulneravel else []}]}


class ExcecaoPillowTests(TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.raiz = Path(self.tmp.name)
        for area in ('helpdesk', 'core', 'scripts'):
            (self.raiz/area).mkdir()
        (self.raiz/'requirements.txt').write_text('pillow==13.0.0\n', encoding='utf-8')
        for nome in ARQUIVOS:
            (self.raiz/nome).write_text('from PIL import Image, ImageOps\n', encoding='utf-8')
        self.politica = dict(schema=1,pacote='pillow',versao='13.0.0',ids=sorted(IDS),
            versao_corrigida='13.1.0',aprovacao='aprovada',aprovada_em_utc='2026-12-26T15:00:00Z',
            expira_em_utc='2027-01-02T00:00:00Z',justificativa='Somente fixture de teste; não aprova política real.',
            requirements_sha256_lf=hash_lf(self.raiz/'requirements.txt'),
            fontes_sha256_lf={n:hash_lf(self.raiz/n) for n in ARQUIVOS})

    def executar(self, dados=None, retorno=1, politica=None, agora=AGORA, publicada=lambda:False):
        return avaliar(dados if dados is not None else relatorio(), retorno, self.raiz,
                       politica if politica is not None else self.politica, lambda:agora, publicada)

    def test_fixture_aprovada_libera_so_alerta_conhecido_com_aviso(self):
        r=self.executar()
        self.assertTrue(r['excecao_aplicada'])
        self.assertEqual(r['status'],'aprovado_com_excecao_temporaria')
        self.assertEqual(len(r['alertas']),1)
        self.assertIn('não equivale a dependência corrigida',r['aviso'])

    def test_sem_alertas_nao_precisa_de_excecao_aprovada(self):
        r=self.executar(relatorio(False),retorno=0,politica={})
        self.assertEqual(r['status'],'aprovado_sem_excecao')
        self.assertFalse(r['excecao_aplicada'])

    def test_politica_real_pendente_nao_libera(self):
        p=deepcopy(self.politica);p.update(aprovacao='pendente',aprovada_em_utc=None)
        with self.assertRaisesRegex(AuditoriaBloqueada,'pendente de aprovação'):
            self.executar(politica=p)

    def test_expira_no_instante_exato(self):
        with self.assertRaisesRegex(AuditoriaBloqueada,'expirada'):
            self.executar(agora=datetime(2027,1,2,tzinfo=timezone.utc))

    def test_prazo_atingido_durante_consulta_tambem_bloqueia(self):
        instantes=iter((AGORA,datetime(2027,1,2,tzinfo=timezone.utc)))
        with self.assertRaisesRegex(AuditoriaBloqueada,'expirada'):
            avaliar(relatorio(),1,self.raiz,self.politica,lambda:next(instantes),lambda:False)

    def test_nao_permite_estender_prazo(self):
        p=deepcopy(self.politica);p['expira_em_utc']='2027-02-01T00:00:00Z'
        with self.assertRaises(AuditoriaBloqueada):self.executar(politica=p)

    def test_nao_permite_aprovacao_futura_ou_sem_fuso(self):
        for data in ('2026-12-27T15:00:00Z','2026-12-26T15:00:00',None,'inválida'):
            with self.subTest(data=data),self.assertRaises(AuditoriaBloqueada):
                p=deepcopy(self.politica);p['aprovada_em_utc']=data;self.executar(politica=p)

    def test_identificadores_e_versao_nao_podem_ampliar_excecao(self):
        for campo,valor in (('pacote','*'),('versao','*'),('ids',['*']),('ids',[{},'CVE-2026-137940']),
                            ('schema',True),('versao_corrigida','14.0.0'),('justificativa','')):
            with self.subTest(campo=campo,valor=valor),self.assertRaises(AuditoriaBloqueada):
                p=deepcopy(self.politica);p[campo]=valor;self.executar(politica=p)

    def test_nova_vulnerabilidade_permanece_bloqueada(self):
        dados=relatorio();dados['dependencies'][0]['vulns'].append(
            dict(id='CVE-2099-99999',aliases=[],fix_versions=[]))
        with self.assertRaises(AuditoriaBloqueada):self.executar(dados)

    def test_alerta_em_outro_pacote_ou_versao_permanece_bloqueado(self):
        for campo,valor in (('name','django'),('version','12.3.0')):
            with self.subTest(campo=campo),self.assertRaises(AuditoriaBloqueada):
                dados=relatorio();dados['dependencies'][0][campo]=valor;self.executar(dados)

    def test_id_desconhecido_ou_alias_cve_adicional_bloqueiam(self):
        for identificador,aliases in (('CVE-2099-99999',[]),('CVE-2026-137940',['CVE-2099-99999'])):
            with self.subTest(id=identificador),self.assertRaises(AuditoriaBloqueada):
                d=relatorio();d['dependencies'][0]['vulns'][0].update(id=identificador,aliases=aliases)
                self.executar(d)

    def test_alias_oficial_equivalente_e_aceito(self):
        d=relatorio();d['dependencies'][0]['vulns'][0].update(id='GHSA-rr9w-vmjp-9cg9',aliases=['CVE-2026-137940'])
        self.assertTrue(self.executar(d)['excecao_aplicada'])

    def test_relatorio_vazio_invalido_ou_pacote_nao_auditado_bloqueia(self):
        for d in ({},[],{'dependencies':[]},{'dependencies':[dict(name='pillow',skip_reason='falha')]}):
            with self.subTest(d=d),self.assertRaises(AuditoriaBloqueada):self.executar(d)

    def test_campos_malformados_bloqueiam(self):
        for campo,valor in (('aliases',None),('fix_versions',None),('id','')):
            with self.subTest(campo=campo),self.assertRaises(AuditoriaBloqueada):
                d=relatorio();d['dependencies'][0]['vulns'][0][campo]=valor;self.executar(d)

    def test_erro_ferramenta_e_retorno_incoerente_bloqueiam(self):
        for d,c in ((relatorio(),2),(relatorio(),0),(relatorio(False),1)):
            with self.subTest(retorno=c),self.assertRaises(AuditoriaBloqueada):self.executar(d,retorno=c)

    def test_correcao_publicada_encerra_excecao(self):
        with self.assertRaisesRegex(AuditoriaBloqueada,'Correção oficial publicada'):
            self.executar(publicada=lambda:True)

    def test_erro_ou_resultado_inconclusivo_da_consulta_bloqueia(self):
        def falhar():raise AuditoriaBloqueada('Consulta oficial falhou')
        for consultar in (falhar,lambda:None,lambda:0):
            with self.subTest(consulta=consultar),self.assertRaises(AuditoriaBloqueada):
                self.executar(publicada=consultar)

    def test_alteracao_requisitos_ou_fluxo_imagem_exige_nova_triagem(self):
        for nome in ('requirements.txt','helpdesk/forms_perfil.py'):
            with self.subTest(nome=nome),self.assertRaises(AuditoriaBloqueada):
                p=self.raiz/nome;original=p.read_bytes();p.write_bytes(original+b'\n# mudou\n')
                try:self.executar()
                finally:p.write_bytes(original)

    def test_hash_textual_funciona_em_windows_e_linux(self):
        arquivo=self.raiz/'requirements.txt';antes=hash_lf(arquivo)
        normal=arquivo.read_bytes().replace(b'\r\n',b'\n')
        arquivo.write_bytes(normal)
        self.assertEqual(hash_lf(arquivo),antes)
        arquivo.write_bytes(normal.replace(b'\n',b'\r\n'))
        self.assertEqual(hash_lf(arquivo),antes)
        self.assertTrue(self.executar()['excecao_aplicada'])

    def test_nova_api_imagemath_ou_execucao_dinamica_exige_revisao(self):
        fontes=('from PIL import ImageMath','import PIL.ImageMath as im',
                'from PIL.ImageMath import lambda_eval','from PIL import *',
                'x = __import__(nome)','from importlib import import_module',
                'import importlib as i; i.import_module(nome)',
                'x = Image.eval(imagem, operacao)','x = getattr(PIL, "ImageMath")')
        for fonte in fontes:
            with self.subTest(fonte=fonte),self.assertRaises(AuditoriaBloqueada):
                (self.raiz/'helpdesk/novo.py').write_text(fonte,encoding='utf-8')
                self.executar()

    def test_find_spec_existente_nao_e_execucao_dinamica(self):
        (self.raiz/'scripts/iniciar.py').write_text('import importlib.util\nimportlib.util.find_spec("django")\n',encoding='utf-8')
        self.assertTrue(self.executar()['excecao_aplicada'])

    def test_escopo_fontes_nao_pode_incluir_caminho_arbitrario(self):
        p=deepcopy(self.politica);p['fontes_sha256_lf']['../fora.py']='a'*64
        with self.assertRaises(AuditoriaBloqueada):self.executar(politica=p)

    def test_patch_diferente_exige_nova_avaliacao(self):
        d=relatorio();d['dependencies'][0]['vulns'][0]['fix_versions']=['14.0.0']
        with self.assertRaises(AuditoriaBloqueada):self.executar(d)


class PublicacaoPillowTests(TestCase):
    def test_404_oficial_confirma_ausencia(self):
        def abrir(*args,**kwargs):raise HTTPError(PYPI,404,'Not Found',{},None)
        self.assertIs(correcao_publicada(abrir),False)

    def test_erro_rede_e_http_diferente_bloqueiam(self):
        for erro in (URLError('indisponível'),HTTPError(PYPI,503,'falha',{},None),
                     HTTPError('https://outro.invalid',404,'falha',{},None)):
            def abrir(*args,erro=erro,**kwargs):raise erro
            with self.subTest(erro=erro),self.assertRaises(AuditoriaBloqueada):correcao_publicada(abrir)

    def test_publicacao_com_arquivo_inclusive_retirado_encerra_excecao(self):
        class Resposta(BytesIO):
            status=200
            def geturl(self):return PYPI
        for urls in ([{'filename':'pillow.whl'}],[{'filename':'pillow.whl','yanked':True}]):
            with self.subTest(urls=urls):
                b=json.dumps({'info':{'version':'13.1.0'},'urls':urls}).encode()
                self.assertIs(correcao_publicada(lambda *a,**kw:Resposta(b)),True)

    def test_metadados_invalidos_nao_confirmam_ausencia(self):
        class Resposta(BytesIO):
            status=200
            def geturl(self):return PYPI
        for b in (b'invalido',b'{}',b'{"info":{"version":"13.1.0"},"urls":[]}'):
            with self.subTest(b=b),self.assertRaises(AuditoriaBloqueada):
                correcao_publicada(lambda *a,**kw:Resposta(b))
