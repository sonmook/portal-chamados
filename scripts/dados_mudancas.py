"""Massa fictícia de mudanças usada no ensaio e na prova de sequências."""
from datetime import timedelta
from unittest.mock import patch


def preparar_mudancas(admin, executor, equipe, prb, ativo, sufixo='origem'):
    from django.contrib.auth.models import User
    from django.utils import timezone
    from helpdesk.models import IntegranteEquipe
    from helpdesk.mudancas import (criar_mudanca, editar_mudanca, transicionar_mudanca,
        distribuir_mudanca, vincular_mudanca, registrar_nota_mudanca)

    revisor = User.objects.create_user('ensaio.revisor.'+sufixo, is_staff=True)
    sucessor = User.objects.create_user('ensaio.executor.'+sufixo, is_staff=True)
    IntegranteEquipe.objects.create(equipe=equipe, usuario=revisor, coordenador=True)
    IntegranteEquipe.objects.create(equipe=equipe, usuario=sucessor)
    inicio = timezone.now()+timedelta(minutes=10)
    def criar(titulo):
        return criar_mudanca(admin, dict(titulo=titulo, objetivo='ENSAIO-PLANO-MUD-PRIVADO',
            escopo='Laboratório fictício', impacto='Interrupção simulada', risco='medio',
            justificativa_risco='Restrito à massa do ensaio', janela_inicio=inicio,
            janela_fim=inicio+timedelta(hours=1), plano_execucao='Aplicar configuração fictícia',
            plano_validacao='Conferir conectividade fictícia', plano_reversao='Restaurar configuração fictícia',
            equipe=equipe, responsavel=executor, versao_atual=0))
    def dados(m, **extras):
        m.refresh_from_db()
        return {'versao_atual': m.versao, **extras}
    def agir(m, acao, u=admin, **extras):
        return transicionar_mudanca(m.pk, u, dados(m, acao=acao, motivo='Evidência fictícia do ensaio', **extras))
    def aprovar(m):
        agir(m, 'submeter')
        agir(m, 'aprovar', revisor)
    def iniciar(m):
        with patch('helpdesk.mudancas.timezone.now', return_value=inicio):
            agir(m, 'iniciar', executor)

    m = criar('[ENSAIO] Duas revisões — '+sufixo)
    for tipo, alvo in (('problema', prb), ('ativo', ativo)):
        vincular_mudanca(m.pk, admin, dados(m, motivo='Referência fictícia'), tipo, alvo.pk)
    registrar_nota_mudanca(m.pk, admin, dados(m, texto='ENSAIO-NOTA-MUD-PRIVADA'))
    aprovar(m)
    agir(m, 'replanejar')
    editar_mudanca(m.pk, admin, dados(m, objetivo='ENSAIO-PLANO-MUD-PRIVADO — revisão 2'))
    aprovar(m)
    iniciar(m)
    distribuir_mudanca(m.pk, revisor, dados(m, equipe=equipe, responsavel=sucessor, motivo='Passagem fictícia'))
    agir(m, 'validar', sucessor, relato_execucao='Configuração aplicada no laboratório fictício')
    agir(m, 'concluir', revisor, validacao='Conexões fictícias verificadas com sucesso', resultado_confirmado=True)
    refs = {'mudanca': m.pk}
    for resultado in ('revertida', 'falhou'):
        outra = criar('[ENSAIO] '+resultado+' — '+sufixo)
        aprovar(outra)
        iniciar(outra)
        agir(outra, 'reverter', executor, relato_execucao='Intervenção fictícia com erro')
        agir(outra, resultado, revisor, relato_reversao='Configuração anterior tentada no laboratório',
            validacao='Resultado fictício conferido', resultado_confirmado=True,
            impacto_residual='Serviço fictício indisponível', encaminhamento='Investigar em atendimento separado')
        refs['mudanca_'+resultado] = outra.pk
    refs['mudanca_rascunho'] = criar('[ENSAIO] Planejamento — '+sufixo).pk
    return refs
