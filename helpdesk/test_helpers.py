from .models import Equipe, IntegranteEquipe


def fechar_resposta_fixture(resposta):
    """Libera o arquivo sem encerrar a conexão da transação do TestCase.

    Equivale ao cuidado do ClientHandler ao fechar respostas de streaming.
    O encerramento manual também emite request_finished; CONN_MAX_AGE=0 no
    PostgreSQL fecharia a conexão que o framework ainda usa para a fixture.
    """
    from django.core.signals import request_finished
    from django.db import close_old_connections
    if resposta.closed:
        return
    conectada = request_finished.disconnect(close_old_connections)
    try:
        resposta.close()
    finally:
        if conectada:
            request_finished.connect(close_old_connections)


def integrar_triagem(*usuarios):
    """Técnicos das fixtures de atendimento pertencem explicitamente à mesma equipe."""
    equipe = Equipe.objects.get(triagem_padrao=True)
    for usuario in usuarios:
        IntegranteEquipe.objects.get_or_create(equipe=equipe, usuario=usuario)
    return equipe


def dados_atribuicao(chamado):
    chamado.refresh_from_db()
    return {'equipe': chamado.equipe_id, 'equipe_anterior': chamado.equipe_id,
            'versao_atribuicao': chamado.versao_atribuicao}


def dados_situacao(chamado):
    chamado.refresh_from_db()
    return {'versao_status': chamado.versao_status, 'versao_atribuicao': chamado.versao_atribuicao}


def restaurar_migracoes_atuais():
    from django.db import connection
    from django.db.migrations.executor import MigrationExecutor
    executor = MigrationExecutor(connection)
    executor.migrate(executor.loader.graph.leaf_nodes('helpdesk'))


def registrar_resultados_fixture():
    from .atendimento import registrar_ciclo_concluido
    from .models import Chamado
    for chamado in Chamado.objects.filter(status__in=['Resolvido', 'Fechado']):
        registrar_ciclo_concluido(chamado)


def dados_fechamento(chamado):
    from .models import CategoriaFechamento
    categoria, _ = CategoriaFechamento.objects.get_or_create(nome='Correção de configuração', defaults={'ativa': True})
    return {**dados_situacao(chamado), 'categoria_fechamento': categoria.pk, 'sintoma': 'Falha observada no teste.'}
