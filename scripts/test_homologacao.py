"""Teste isolado de Docker/HTTPS/backup; remove somente os volumes que cria."""
import os
from pathlib import Path
import secrets
import ssl
import subprocess
import tempfile
import time
import urllib.error
import urllib.request

ROOT = Path(__file__).resolve().parent.parent


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        envfile = tmp/'homologacao.env'
        envfile.write_text('STAGING_DOMAIN=localhost\nDJANGO_SECRET_KEY='+secrets.token_urlsafe(64)+'\n'
            'BIND_ADDRESS=127.0.0.1\nHTTP_PORT=18080\nHTTPS_PORT=18443\n'
            'HOMOLOGACAO_ENV_FILE='+str(envfile)+'\n')
        envfile.chmod(0o600)
        project = 'portal-validation-'+secrets.token_hex(4)
        docker_env = os.environ.copy()
        for name in ('DOCKER_HOST','DOCKER_CONTEXT','DOCKER_TLS','DOCKER_TLS_VERIFY','DOCKER_CERT_PATH'):
            docker_env.pop(name, None)
        base = ['docker','--host=unix:///var/run/docker.sock','compose','--env-file',str(envfile),
                '-f',str(ROOT/'deploy/compose.yml'),'-p',project]

        def compose(*args, **kwargs):
            return subprocess.run([*base,*args],env=docker_env,cwd=ROOT,check=True,**kwargs)

        def python_app(code, restored=False):
            args = ['exec','-T','app','python','-c',code]
            if restored:
                args = ['run','--rm','--no-deps','--entrypoint','python',
                    '-e','DJANGO_DB_PATH=/data/restaurado/db.sqlite3',
                    '-e','DJANGO_MEDIA_ROOT=/data/restaurado/media','app','-c',code]
            return compose(*args)

        try:
            compose('config','--quiet')
            compose('up','-d','--build','--wait','--wait-timeout','120')
            logs = compose('logs', 'alertas_sla', capture_output=True, text=True)
            assert 'Verificação de SLA' in logs.stdout, 'O processo de SLA não iniciou.'
            for _ in range(30):
                cert = subprocess.run([*base,'exec','-T','proxy','cat','/data/caddy/pki/authorities/local/root.crt'],
                    env=docker_env,capture_output=True)
                if cert.returncode==0:break
                time.sleep(1)
            else:raise RuntimeError('Certificado local não foi gerado.')
            ca = tmp/'ca.pem';ca.write_bytes(cert.stdout)
            context = ssl.create_default_context(cafile=str(ca))
            # Somente loopback local: não enviar a homologação ao proxy de saída.
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}), urllib.request.HTTPSHandler(context=context))
            for path in ['/contas/login/', '/static/helpdesk/brand/simbolo.svg',
                         '/static/helpdesk/brand/favicon-32.png', '/static/helpdesk/brand/apple-touch-icon.png', '/static/helpdesk/brand/logo.svg',
                         '/static/helpdesk/brand/logo-claro.svg', '/static/helpdesk/brand/favicon.svg',
                         '/static/helpdesk/fonts/inter-latin-var.woff', '/static/helpdesk/fonts/manrope-latin-var.woff']:
                for attempt in range(20):
                    try:
                        with opener.open('https://localhost:18443'+path,timeout=5) as response:
                            assert response.status==200,path
                            content = response.read()
                            if path == '/contas/login/':
                                version = (ROOT/'VERSION').read_text(encoding='utf-8').strip()
                                assert f'Versão {version}'.encode('utf-8') in content
                                assert b'helpdesk/brand/logo-claro.svg' in content
                                assert b'Nexaltri' in content
                            elif path.endswith('.woff'):
                                assert content.startswith(b'wOFF'), path
                            elif path.endswith('.png'):
                                assert content.startswith(b'\x89PNG\r\n\x1a\n'), path
                            else:
                                assert b'<svg' in content, path
                        break
                    except (OSError, urllib.error.URLError) as error:
                        if attempt==19:
                            if isinstance(error, urllib.error.HTTPError):
                                print('HTTP failure:', error.code, 'server:', error.headers.get('Server'), flush=True)
                            raise
                        time.sleep(1)
            try:opener.open('https://localhost:18443/media/privado.pdf',timeout=5)
            except urllib.error.HTTPError as error:assert error.code==404
            else:raise AssertionError('A rota pública de mídia não foi bloqueada.')
            print('PASS: HTTPS com CA verificada, login com versão, marca e favicons servidos; mídia pública bloqueada.',flush=True)
            python_app("""
import django
django.setup()
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from helpdesk.models import Chamado, Comentario, IntegranteEquipe, RegraEncaminhamento, Perfil, RegraConquista, Conquista, ResolucaoConquista, PlanoConquista, Notificacao, PreferenciaListaChamados, RespostaPronta
user=User.objects.create_user(username='validation-only',is_staff=True)
from io import BytesIO
from PIL import Image
from django.core.files.base import ContentFile
foto=BytesIO();Image.new('RGB',(32,32),'blue').save(foto,'PNG')
perfil=Perfil.objects.create(usuario=user,cargo='Validação',foto_x=75,foto_y=25,foto_zoom=150)
perfil.foto.save('fixture.png',ContentFile(foto.getvalue()))
t=Chamado.objects.create(titulo='Restauração isolada',descricao='Fixture',solicitante=user,tecnico=user)
IntegranteEquipe.objects.create(equipe=t.equipe,usuario=user,coordenador=True)
RegraEncaminhamento.objects.filter(categoria='Rede').update(ativa=False,versao=7)
Comentario.objects.create(chamado=t,autor=user,texto='Fixture',anexo=SimpleUploadedFile('evidencia.pdf',b'%PDF-1.7 fixture'))
cliente=User.objects.create_user(username='validation-client')
t.solicitante=cliente;t.save(update_fields=['solicitante'])
from django.test import Client
client=Client();client.force_login(user)
from helpdesk.colunas import COLUNAS
response=client.post('/preferencias/colunas-chamados/',{'ordem':list(reversed(COLUNAS))},content_type='application/json',secure=True,HTTP_HOST='localhost')
assert response.status_code==200
assert PreferenciaListaChamados.objects.get(usuario=user).ordem==list(reversed(COLUNAS))
modelo=RespostaPronta.objects.get(nome='Atendimento iniciado',ativa=True)
quantidade=Comentario.objects.filter(chamado=t).count()
response=client.get(f'/chamado/{t.pk}/respostas-prontas/{modelo.pk}/',secure=True,HTTP_HOST='localhost')
assert response.status_code==200 and response.json()['texto']==modelo.texto
assert Comentario.objects.filter(chamado=t).count()==quantidade
response=client.post(f'/chamado/{t.pk}/',{'texto':modelo.texto+' Texto revisado para homologação.'},secure=True,HTTP_HOST='localhost')
assert response.status_code==302
aviso=Notificacao.objects.get(destinatario=cliente,tipo='resposta')
client.force_login(cliente)
assert client.post(f'/notificacoes/{aviso.pk}/ler/',{},secure=True,HTTP_HOST='localhost').status_code==302
client.force_login(user)
def fechamento_demo():
    from helpdesk.models import CategoriaFechamento
    return {'categoria_fechamento': CategoriaFechamento.objects.get(nome='Correção de configuração').pk, 'sintoma': 'Falha fictícia do ensaio.'}

response=client.post(f'/chamado/{t.pk}/fechar/',{**fechamento_demo(), 'resolucao':'Configuração corrigida e validada.', 'versao_status':t.versao_status, 'versao_atribuicao':t.versao_atribuicao},secure=True,HTTP_HOST='localhost')
assert response.status_code==302
assert Conquista.objects.filter(usuario=user,regra__codigo='primeira-solucao').exists()
assert Notificacao.objects.filter(destinatario=cliente,tipo='resolucao',lida_em__isnull=True).exists()
admin=User.objects.create_superuser('validation-admin','admin@example.invalid','validation-only-not-production')
client.force_login(admin)
excel=client.get('/administracao/indicadores/exportar.xlsx', {'periodo':'sempre'}, secure=True, HTTP_HOST='localhost')
assert excel.status_code==200 and excel['Content-Type']=='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
from zipfile import ZipFile
with ZipFile(BytesIO(excel.content)) as livro:
    assert livro.testzip() is None and 'xl/workbook.xml' in livro.namelist()
response=client.post('/administracao/respostas-prontas/nova/',{'nome':'Retorno de validação','texto':'Modelo da homologação','ativa':'on','versao_atual':0},secure=True,HTTP_HOST='localhost')
assert response.status_code==302
pronta=RespostaPronta.objects.get(nome='Retorno de validação')
response=client.post(f'/administracao/respostas-prontas/{pronta.pk}/editar/',{'nome':pronta.nome,'texto':'Modelo revisado da homologação','ativa':'','versao_atual':0},secure=True,HTTP_HOST='localhost')
assert response.status_code==302
# Configuração anterior à restrição: permanece publicável e restaurável.
assert client.post('/conquistas/nova/',{},secure=True,HTTP_HOST='localhost').status_code==403
plano=PlanoConquista.objects.create(nome='Trilha de validação',descricao='Fixture',icone='escudo',
    alvo='pessoa',metrica='no_prazo',bronze=1,prata=2,ouro=3,contagem='historico')
assert plano.estado=='rascunho' and not plano.niveis.exists()
from helpdesk.construtor_conquistas import previsao
response=client.post(f'/conquistas/planos/{plano.pk}/publicar/',{'confirmacao':previsao(plano)['token']},secure=True,HTTP_HOST='localhost')
assert response.status_code==302
assert Conquista.objects.filter(regra__plano=plano,usuario=user,nivel='bronze').exists()
from datetime import timedelta
from django.utils import timezone
from helpdesk.sla import processar_alertas_sla
agora=timezone.now()
for titulo,delta,tecnico in [('SLA próximo',30,user),('SLA vencido',-5,user),('Fila sem responsável',2880,None)]:
    Chamado.objects.create(titulo=titulo,descricao='Fixture SLA',solicitante=cliente,equipe=t.equipe,
        tecnico=tecnico,data_vencimento=agora+timedelta(minutes=delta))
processar_alertas_sla(agora)
quantidade=Notificacao.objects.count()
processar_alertas_sla(agora)
assert Notificacao.objects.count()==quantidade
for tipo in ('sla_proximo','sla_vencido','sem_responsavel'):
    assert Notificacao.objects.filter(destinatario=user,tipo=tipo).count()==1, tipo
assert not Notificacao.objects.filter(destinatario=cliente,tipo__in=['sla_proximo','sla_vencido','sem_responsavel']).exists()
print('PASS: processo periódico iniciado; três tipos de alertas gerados sem duplicação.')
from helpdesk.estados import AGUARDANDO_FORNECEDOR
from helpdesk.models import HistoricoStatus
espera=Chamado.objects.create(titulo='Espera preservada no backup',descricao='Fixture',
    solicitante=cliente,tecnico=user,equipe=t.equipe,data_vencimento=agora+timedelta(days=7))
prazo=espera.data_vencimento
client.force_login(user)
response=client.post(f'/chamado/{espera.pk}/status/',{'status':AGUARDANDO_FORNECEDOR,
    'motivo':'Aguardando peça da homologação','versao_status':0,'versao_atribuicao':0},
    secure=True,HTTP_HOST='localhost')
assert response.status_code==302, ('Situação de espera', response.status_code)
espera.refresh_from_db()
assert espera.status==AGUARDANDO_FORNECEDOR and espera.data_vencimento==prazo
assert espera.espera_desde is not None and espera.versao_status==1
assert HistoricoStatus.objects.filter(chamado=espera,autor=user,status_novo=AGUARDANDO_FORNECEDOR).count()==1
assert Notificacao.objects.filter(chamado=espera,destinatario=cliente,tipo='status').count()==1
print('PASS: espera registrada pelo responsável com prazo preservado e notificação autorizada.')
from helpdesk.models import CicloAtendimento
recorrente=Chamado.objects.create(titulo='Reabertura preservada no backup',descricao='Fixture de ciclos',
    solicitante=cliente,tecnico=user,equipe=t.equipe,data_vencimento=agora+timedelta(hours=1))
def tokens(ticket):
    ticket.refresh_from_db()
    return {'versao_status':ticket.versao_status,'versao_atribuicao':ticket.versao_atribuicao}
for numero in (1,2):
    client.force_login(user)
    response=client.post(f'/chamado/{recorrente.pk}/fechar/',{**fechamento_demo(), 'resolucao':'Solução da homologação',**tokens(recorrente)},secure=True,HTTP_HOST='localhost')
    assert response.status_code==302, ('Resolver ciclo',numero,response.status_code)
    client.force_login(cliente)
    response=client.post(f'/chamado/{recorrente.pk}/reabrir/',{'motivo_reabertura':'Reincidência na homologação',**tokens(recorrente)},secure=True,HTTP_HOST='localhost')
    assert response.status_code==302, ('Reabrir ciclo',numero,response.status_code)
recorrente.refresh_from_db()
assert recorrente.ciclo_atual==3 and recorrente.status=='Em Andamento'
assert recorrente.data_fechamento is None and recorrente.fechado_por_id is None
assert CicloAtendimento.objects.filter(chamado=recorrente).count()==2
assert ResolucaoConquista.objects.filter(chamado=recorrente).count()==1
assert Notificacao.objects.filter(chamado=recorrente,tipo='resolucao').count()==2
assert Notificacao.objects.filter(chamado=recorrente,tipo='reabertura').count()==2
client.force_login(admin)
relatorio=client.get('/administracao/indicadores/?periodo=sempre',secure=True,HTTP_HOST='localhost')
assert relatorio.status_code==200
assert '3 resoluções no período'.encode() in relatorio.content
print('PASS: duas reaberturas, resultados por ciclo, avisos únicos e conquistas sem duplicação.')
espera.refresh_from_db()
avisos_cliente=Notificacao.objects.filter(destinatario=cliente).count()
response=client.post(f'/chamado/{espera.pk}/notas-internas/',{'nota-texto':'Diagnóstico privado da homologação',
    'nota-anexo':SimpleUploadedFile('privado.pdf',b'%PDF-1.7 nota interna fixture'),
    'nota-versao_status':espera.versao_status,'nota-versao_atribuicao':espera.versao_atribuicao},
    secure=True,HTTP_HOST='localhost')
assert response.status_code==302, ('Nota interna',response.status_code)
nota=Comentario.objects.get(texto='Diagnóstico privado da homologação')
assert nota.interna and nota.autor_id==admin.pk
assert Notificacao.objects.filter(destinatario=cliente).count()==avisos_cliente
assert Notificacao.objects.filter(chamado=espera,tipo='nota_interna',destinatario=user).count()==1
client.force_login(cliente)
response=client.get(f'/chamado/{espera.pk}/',secure=True,HTTP_HOST='localhost')
assert response.status_code==200 and nota.texto.encode() not in response.content
anexo_url=f'/chamado/{espera.pk}/comentario/{nota.pk}/anexo/'
assert client.get(anexo_url,secure=True,HTTP_HOST='localhost').status_code==404
client.force_login(user)
response=client.get(f'/chamado/{espera.pk}/',secure=True,HTTP_HOST='localhost')
assert response.status_code==200 and nota.texto.encode() in response.content
assert 'no-store' in response['Cache-Control']
response=client.get(anexo_url,secure=True,HTTP_HOST='localhost')
assert response.status_code==200 and b''.join(response.streaming_content)==b'%PDF-1.7 nota interna fixture'
espera.refresh_from_db()
assert espera.status==AGUARDANDO_FORNECEDOR and espera.ultima_interacao_em is None
print('PASS: nota e anexo internos acessíveis à TI e ocultos ao solicitante; conversa pública preservada.')
""")
            compose('stop','alertas_sla','app')
            compose('run','--rm','--no-deps','--entrypoint','python','app','manage.py','backup_homologacao',
                '/data/backups/validation','--confirmar-escritores-parados')
            compose('run','--rm','--no-deps','--entrypoint','python','app','manage.py','backup_homologacao',
                '/data/restaurado','--restaurar','/data/backups/validation')
            python_app("""
import django
django.setup()
from django.contrib.auth.models import User
from helpdesk.models import Chamado, Comentario, RegistroAuditoria, IntegranteEquipe, RegraEncaminhamento, Perfil, RegraConquista, Conquista, ResolucaoConquista, PlanoConquista, Notificacao, PreferenciaListaChamados, RespostaPronta
assert User.objects.filter(username='validation-only').exists()
pronta=RespostaPronta.objects.get(nome='Retorno de validação')
assert pronta.texto=='Modelo revisado da homologação' and not pronta.ativa and pronta.versao==1
assert RespostaPronta.objects.filter(nome='Atendimento iniciado',ativa=True).exists()
from helpdesk.colunas import COLUNAS
assert PreferenciaListaChamados.objects.get(usuario__username='validation-only').ordem==list(reversed(COLUNAS))
assert RegraConquista.objects.filter(codigo='guardiao-sla',meta=50,icone='escudo').exists()
assert Chamado.objects.filter(titulo='Restauração isolada').exists()
comment=Comentario.objects.get(texto='Fixture')
assert comment.anexo.read()==b'%PDF-1.7 fixture'
assert RegistroAuditoria.objects.filter(objeto='helpdesk.chamado').exists()
t=Chamado.objects.get(titulo='Restauração isolada')
assert t.equipe.triagem_padrao
assert t.tecnico.username=='validation-only'
assert IntegranteEquipe.objects.filter(equipe=t.equipe,usuario=t.tecnico,coordenador=True).exists()
regra=RegraEncaminhamento.objects.get(categoria='Rede')
assert not regra.ativa and regra.versao==7
perfil=Perfil.objects.get(usuario__username='validation-only')
assert perfil.cargo=='Validação'
assert (perfil.foto_x,perfil.foto_y,perfil.foto_zoom)==(75,25,150)
with perfil.foto.open('rb') as imagem:
    assert imagem.read().startswith(bytes([137, 80, 78, 71]))
assert ResolucaoConquista.objects.filter(chamado=t,usuario__username='validation-only',no_prazo=True).exists()
assert Conquista.objects.filter(usuario__username='validation-only',regra__codigo='primeira-solucao',nome='Primeira solução',icone='foguete').exists()
plano=PlanoConquista.objects.get(nome='Trilha de validação',estado='publicada')
assert plano.niveis.count()==3
assert Conquista.objects.filter(regra__plano=plano,usuario__username='validation-only',nivel='bronze',meta=1).exists()
assert Notificacao.objects.filter(destinatario__username='validation-client',chamado=t,tipo='resposta',lida_em__isnull=False).exists()
assert Notificacao.objects.filter(destinatario__username='validation-client',chamado=t,tipo='resolucao',lida_em__isnull=True).exists()
for tipo in ('sla_proximo','sla_vencido','sem_responsavel'):
    assert Notificacao.objects.filter(destinatario__username='validation-only',tipo=tipo,lida_em__isnull=True).count()==1
print('PASS: usuário, chamado, comentário, auditoria, anexos, equipes, perfil, conquistas e notificações com estado de leitura restaurados em destino separado.')
from helpdesk.estados import AGUARDANDO_FORNECEDOR
from helpdesk.models import HistoricoStatus
espera=Chamado.objects.get(titulo='Espera preservada no backup')
assert espera.status==AGUARDANDO_FORNECEDOR and espera.versao_status==1
assert espera.espera_desde is not None and espera.motivo_espera=='Aguardando peça da homologação'
assert HistoricoStatus.objects.filter(chamado=espera,autor__username='validation-only',
    status_novo=AGUARDANDO_FORNECEDOR,motivo=espera.motivo_espera).count()==1
assert Notificacao.objects.filter(chamado=espera,destinatario__username='validation-client',tipo='status').count()==1
print('PASS: situação de espera, motivo, histórico e aviso restaurados sem duplicação.')
from helpdesk.models import CicloAtendimento
recorrente=Chamado.objects.get(titulo='Reabertura preservada no backup')
assert recorrente.ciclo_atual==3 and recorrente.status=='Em Andamento'
assert recorrente.ciclo_iniciado_em is not None and recorrente.data_fechamento is None
assert list(CicloAtendimento.objects.filter(chamado=recorrente).order_by('numero').values_list('numero',flat=True))==[1,2]
assert all(c.data_fechamento and c.data_vencimento and c.fechado_por_id for c in recorrente.ciclos_concluidos.all())
assert HistoricoStatus.objects.filter(chamado=recorrente).count()==4
assert ResolucaoConquista.objects.filter(chamado=recorrente).count()==1
assert Notificacao.objects.filter(chamado=recorrente,tipo='resolucao').count()==2
assert Notificacao.objects.filter(chamado=recorrente,tipo='reabertura').count()==2
print('PASS: ciclos concluídos, reaberturas, novo prazo e avisos restaurados no chamado original.')
from helpdesk.acesso import comentarios_acessiveis
nota=Comentario.objects.get(texto='Diagnóstico privado da homologação')
assert nota.interna and nota.anexo.read()==b'%PDF-1.7 nota interna fixture'
cliente=User.objects.get(username='validation-client')
tecnico=User.objects.get(username='validation-only')
assert not comentarios_acessiveis(cliente).filter(pk=nota.pk).exists()
assert comentarios_acessiveis(tecnico).filter(pk=nota.pk).exists()
assert Notificacao.objects.filter(chamado=nota.chamado,tipo='nota_interna',destinatario=tecnico).count()==1
assert not Notificacao.objects.filter(tipo='nota_interna',destinatario=cliente).exists()
print('PASS: nota interna, anexo, aviso e restrição de acesso preservados na restauração.')
""",restored=True)
        except Exception:
            subprocess.run([*base,'logs','--tail=60','app','alertas_sla','proxy'],env=docker_env,cwd=ROOT)
            raise
        finally:
            compose('down','--volumes','--remove-orphans')


if __name__=='__main__':
    main()
