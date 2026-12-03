"""Gera e exporta exclusivamente uma origem fictícia, em diretório novo."""
import datetime
from io import BytesIO, StringIO
from itertools import chain
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from django.apps import apps
from django.core import serializers
from django.core.serializers.json import DjangoJSONEncoder


class EncoderPreciso(DjangoJSONEncoder):
    """O encoder padrão reduz microssegundos a milissegundos; aqui não reduzimos."""
    def default(self, valor):
        if isinstance(valor, (datetime.datetime, datetime.time)):
            return valor.isoformat()
        return super().default(valor)


def modelos():
    return sorted((m for m in apps.get_models()
                   if m._meta.managed and not m._meta.proxy),
                  key=lambda m: m._meta.label_lower)


def exportar():
    objetos = chain.from_iterable(m._base_manager.order_by('pk').iterator() for m in modelos())
    return serializers.serialize('json', objetos, cls=EncoderPreciso)


def normalizar(conteudo):
    dados = json.loads(conteudo)
    for item in dados:
        modelo = apps.get_model(item['model'])
        for nome, valor in item['fields'].items():
            if modelo._meta.get_field(nome).many_to_many:
                item['fields'][nome] = sorted(valor, key=str)
    return sorted(dados, key=lambda r: (r['model'], str(r['pk'])))


def preparar_origem():
    from django.conf import settings
    from django.contrib.auth.models import Group, Permission, User
    from django.contrib.sites.models import Site
    from django.core.files.base import ContentFile
    from django.core.management import call_command
    from django.db import connections
    from PIL import Image
    from allauth.account.models import EmailAddress
    from allauth.socialaccount.models import SocialAccount, SocialApp, SocialToken
    from helpdesk.atendimento import alterar_situacao, reabrir_atendimento
    from helpdesk.backups import digest, verificar_anexos, verificar_sqlite
    from helpdesk.colunas import COLUNAS
    from helpdesk.models import (Chamado, Comentario, Equipe, IntegranteEquipe,
                                 Notificacao, Perfil, PreferenciaListaChamados, RespostaPronta)
    from helpdesk.notificacoes import notificar_resposta

    if settings.SETTINGS_MODULE != 'core.settings_ensaio_sqlite':
        raise ValueError('Use somente o perfil SQLite temporário do ensaio.')
    banco = Path(settings.DATABASES['default']['NAME'])
    if banco.exists():
        raise ValueError('A origem já existe; nada será sobrescrito.')
    call_command('migrate', interactive=False, verbosity=0, stdout=StringIO())
    senha = 'Ensaio-ficticio-784!'
    admin = User.objects.create_superuser('ensaio.admin', 'admin@example.invalid', senha)
    tecnico = User.objects.create_user('ensaio.tecnico', password=senha, is_staff=True)
    solicitante = User.objects.create_user('ensaio.solicitante', password=senha)
    User.objects.create_user('ensaio.alheio', password=senha)
    grupo = Group.objects.create(name='[ENSAIO] Consulta')
    permissao = Permission.objects.get(content_type__app_label='helpdesk', codename='view_chamado')
    grupo.permissions.add(permissao)
    tecnico.groups.add(grupo)
    tecnico.user_permissions.add(permissao)
    EmailAddress.objects.create(user=solicitante, email='solicitante@example.invalid',
                                primary=True, verified=True)
    app = SocialApp.objects.create(provider='google', name='Ensaio fictício',
                                   client_id='ficticio-sem-oauth-real', secret='ficticio')
    app.sites.add(Site.objects.get(pk=settings.SITE_ID))
    conta = SocialAccount.objects.create(user=solicitante, provider='google', uid='ensaio-001',
                                        extra_data={'ensaio': True, 'rotulos': ['B', 'A']})
    SocialToken.objects.create(app=app, account=conta, token='ficticio-sem-acesso-externo')
    equipe = Equipe.objects.get(triagem_padrao=True)
    IntegranteEquipe.objects.create(equipe=equipe, usuario=tecnico, coordenador=True)
    outra = Equipe.objects.create(nome='[ENSAIO] Equipe inativa', ativa=False)
    IntegranteEquipe.objects.create(equipe=outra, usuario=tecnico)
    from helpdesk.ativos import salvar_ativo, alterar_vinculo
    from helpdesk.models import LocalAtivo
    sala = LocalAtivo.objects.create(nome='[ENSAIO] Sala A')
    sala_b = LocalAtivo.objects.create(nome='[ENSAIO] Sala B')
    dados_ativo = dict(patrimonio='ENSAIO-01', nome='Notebook fictício', tipo='notebook',
        fabricante='Ensaio', modelo='Modelo fictício', numero_serie='FICTICIO-01', status='em_uso',
        local=sala, equipe=equipe, responsavel=solicitante, observacoes='Inventário interno fictício.', versao_atual=0)
    equipamento, _ = salvar_ativo(admin, dados_ativo)
    salvar_ativo(admin, dados_ativo | {'local': sala_b, 'motivo': 'Movimentação fictícia.'}, equipamento.pk)
    reserva, _ = salvar_ativo(admin, dados_ativo | {'patrimonio': 'ENSAIO-02', 'nome': 'Notebook reserva'})
    def vincular_equipamento(chamado, bem):
        chamado.refresh_from_db()
        alterar_vinculo(chamado, tecnico, dict(ativo=bem, motivo='Vínculo fictício.',
            versao_status=chamado.versao_status, versao_atribuicao=chamado.versao_atribuicao,
            versao_ativo=chamado.versao_ativo))
        chamado.refresh_from_db()
    imagem = BytesIO()
    Image.new('RGB', (32, 32), '#17bebb').save(imagem, 'PNG')
    perfil = Perfil.objects.create(usuario=tecnico, cargo='Analista de testes',
                                    departamento='TI', foto_zoom=125)
    perfil.foto.save('ensaio.png', ContentFile(imagem.getvalue()))
    PreferenciaListaChamados.objects.create(usuario=tecnico, ordem=list(reversed(COLUNAS)))
    RespostaPronta.objects.create(nome='[ENSAIO] Orientação', texto='Orientação fictícia: ação e conexão.')
    ativo = Chamado.objects.create(titulo='[ENSAIO] Impressão — ação e conexão',
        descricao='Somente dados fictícios.', solicitante=solicitante, tecnico=tecnico,
        equipe=equipe, status='Em Andamento')
    vincular_equipamento(ativo, equipamento)
    ativo.anexo.save('abertura.png', ContentFile(imagem.getvalue()))
    publico = Comentario.objects.create(chamado=ativo, autor=tecnico, texto='Mensagem pública fictícia.')
    publico.anexo.save('publico.png', ContentFile(imagem.getvalue()))
    interno = Comentario.objects.create(chamado=ativo, autor=admin,
        texto='ENSAIO-NOTA-INTERNA-PRIVADA', interna=True)
    interno.anexo.save('interno.pdf', ContentFile(b'%PDF-1.4\nEvidencia ficticia do ensaio.\n%%EOF'))
    notificar_resposta(interno)
    alterar_situacao(ativo, tecnico, 'Aguardando solicitante', 'Aguardar evidência fictícia.')
    momento = datetime.datetime(2026, 11, 20, 12, 34, 56, 123457, tzinfo=datetime.timezone.utc)
    Chamado.objects.filter(pk=ativo.pk).update(data_criacao=momento)
    concluido = Chamado.objects.create(titulo='[ENSAIO] Dois ciclos', descricao='Reabertura fictícia.',
        solicitante=solicitante, tecnico=tecnico, equipe=equipe, status='Em Andamento')
    from helpdesk.models import CategoriaFechamento
    categoria = CategoriaFechamento.objects.get(nome='Correção de configuração')
    def resultado(numero):
        return {'categoria_fechamento_id': categoria.pk, 'categoria_fechamento_nome': categoria.nome,
            'sintoma': f'Sintoma fictício do ciclo {numero}.',
            'diagnostico': f'Diagnóstico fictício do ciclo {numero}.',
            'causa_confirmada': numero == 1, 'solucao': f'Solução fictícia do ciclo {numero}.'}
    vincular_equipamento(concluido, equipamento)
    alterar_situacao(concluido, tecnico, 'Resolvido', 'Primeira resolução fictícia.', fechamento=resultado(1))
    Comentario.objects.create(chamado=concluido, autor=tecnico, texto='Solução fictícia do ciclo 1.')
    reabrir_atendimento(concluido, solicitante, 'Retorno fictício.',
        versao_esperada=concluido.versao_status, atribuicao_esperada=concluido.versao_atribuicao)
    concluido.refresh_from_db()
    vincular_equipamento(concluido, reserva)
    alterar_situacao(concluido, tecnico, 'Resolvido', 'Segunda resolução fictícia.', fechamento=resultado(2))
    Comentario.objects.create(chamado=concluido, autor=tecnico, texto='Solução fictícia do ciclo 2.')
    from helpdesk.problemas import (criar_problema, editar_problema, registrar_nota,
        transicionar_problema, vincular_problema)
    prb = criar_problema(admin, dict(titulo='[ENSAIO] Investigação de dois ciclos', descricao='Investigação interna fictícia.',
        sintoma='ENSAIO-SINTOMA-PRB-PRIVADO', impacto='Dois equipamentos fictícios.', prioridade='Alta',
        equipe=equipe, responsavel=tecnico, versao_atual=0))
    def prb_dados(**extras):
        prb.refresh_from_db()
        return {'versao_atual': prb.versao, **extras}
    for ticket in (ativo, concluido):
        vincular_problema(prb.pk, tecnico, prb_dados(motivo='Referência fictícia do ensaio.'), 'chamado', ticket.pk)
    for bem in (equipamento, reserva):
        vincular_problema(prb.pk, tecnico, prb_dados(motivo='Equipamento fictício investigado.'), 'ativo', bem.pk)
    registrar_nota(prb.pk, tecnico, prb_dados(texto='ENSAIO-NOTA-PRB-PRIVADA'))
    transicionar_problema(prb.pk, tecnico, prb_dados(destino='investigacao', motivo='Iniciar análise fictícia.'))
    for numero in (1, 2):
        if numero == 2:
            transicionar_problema(prb.pk, tecnico, prb_dados(destino='reabrir', motivo='Retorno fictício da recorrência.'))
        editar_problema(prb.pk, tecnico, prb_dados(diagnostico=f'Diagnóstico PRB ciclo {numero}',
            contorno='Contorno fictício', causa_raiz=f'Causa PRB ciclo {numero}', causa_confirmada=True,
            solucao=f'Solução PRB ciclo {numero}', validacao=f'Evidência PRB ciclo {numero}'), investigacao=True)
        transicionar_problema(prb.pk, tecnico, prb_dados(destino='resolvido', motivo='Validação fictícia concluída.'))
    from scripts.dados_mudancas import preparar_mudancas
    refs_mudancas = preparar_mudancas(admin, tecnico, equipe, prb, equipamento)
    Notificacao.objects.filter(destinatario=solicitante).update(lida_em=momento)
    destino = banco.parent
    (destino / 'dados.json').write_text(exportar(), encoding='utf-8')
    referencias = {'ativo': ativo.pk, 'concluido': concluido.pk,
                   'publico': publico.pk, 'interno': interno.pk, 'problema': prb.pk, **refs_mudancas}
    (destino / 'referencias.json').write_text(json.dumps(referencias), encoding='utf-8')
    connections.close_all()
    verificar_sqlite(banco)
    verificar_anexos(banco, Path(settings.MEDIA_ROOT))
    print(json.dumps({'origem_sha256': digest(banco)}, sort_keys=True))


if __name__ == '__main__':
    if os.environ.get('DJANGO_SETTINGS_MODULE') != 'core.settings_ensaio_sqlite':
        raise SystemExit('O gerador exige o perfil exclusivo do ensaio SQLite.')
    import django
    django.setup()
    preparar_origem()
