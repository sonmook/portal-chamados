"""Verificações de integração executadas somente contra PostgreSQL real."""
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from io import StringIO
from pathlib import Path
import tempfile
from threading import Barrier
from unittest import skipUnless
from unittest.mock import patch

from django.contrib.auth.models import User
from django.core.management import call_command
from django.db import close_old_connections, connection, connections
from django.test import TransactionTestCase
from django.urls import reverse
from django.utils import timezone

from .atendimento import ConflitoStatus, alterar_situacao
from .models import Chamado, Equipe, HistoricoStatus, IntegranteEquipe, Notificacao


@skipUnless(connection.vendor == 'postgresql', 'Requer o ambiente PostgreSQL de testes.')
class AmbientePostgresTests(TransactionTestCase):
    def setUp(self):
        self.equipe, _ = Equipe.objects.get_or_create(triagem_padrao=True,
            defaults={'nome': 'Triagem PostgreSQL', 'ativa': True})
        self.solicitante = User.objects.create_user('pg.solicitante', password='Teste-PG-uma-conta-784!')
        self.tecnico = User.objects.create_user('pg.tecnico', is_staff=True)
        IntegranteEquipe.objects.create(equipe=self.equipe, usuario=self.tecnico)
        self.chamado = Chamado.objects.create(titulo='Teste PostgreSQL', descricao='Dados fictícios.',
            solicitante=self.solicitante, tecnico=self.tecnico, equipe=self.equipe)

    def test_conexao_real_login_e_visibilidade(self):
        with connection.cursor() as cursor:
            cursor.execute('SELECT current_database(), version()')
            banco, versao = cursor.fetchone()
        self.assertEqual(banco, 'test_nexaltri_test')
        self.assertIn('PostgreSQL', versao)
        self.assertTrue(self.client.login(username='pg.solicitante', password='Teste-PG-uma-conta-784!'))
        self.assertEqual(self.client.get(reverse('detalhes_chamado', args=[self.chamado.pk])).status_code, 200)
        alheio = User.objects.create_user('pg.alheio')
        self.client.force_login(alheio)
        self.assertEqual(self.client.get(reverse('detalhes_chamado', args=[self.chamado.pk])).status_code, 404)

    def test_duas_conexoes_disputam_a_mesma_transicao_sem_duplicar_historico(self):
        barreira = Barrier(2)
        chamado_id, autor_id = self.chamado.pk, self.tecnico.pk

        def disputar():
            close_old_connections()
            try:
                chamado = Chamado.objects.get(pk=chamado_id)
                autor = User.objects.get(pk=autor_id)
                barreira.wait(timeout=10)
                try:
                    alterar_situacao(chamado, autor, 'Aguardando solicitante', 'Aguardar evidência.',
                        versao_esperada=chamado.versao_status,
                        atribuicao_esperada=chamado.versao_atribuicao, notificar=False)
                    return 'gravou'
                except ConflitoStatus:
                    return 'conflito'
            finally:
                connections['default'].close()

        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = [executor.submit(disputar) for _ in range(2)]
            resultados = [f.result(timeout=20) for f in futures]
        self.assertCountEqual(resultados, ['gravou', 'conflito'])
        self.chamado.refresh_from_db()
        self.assertEqual(self.chamado.status, 'Aguardando solicitante')
        self.assertEqual(self.chamado.versao_status, 1)
        self.assertEqual(HistoricoStatus.objects.filter(chamado=self.chamado).count(), 1)

    def preparar_alerta(self):
        Chamado.objects.filter(pk=self.chamado.pk).update(
            data_vencimento=timezone.now()+timedelta(minutes=30))

    def test_comando_real_recicla_conexoes_em_autocommit_e_preserva_aviso(self):
        self.preparar_alerta()
        self.assertFalse(connection.in_atomic_block)
        with patch('helpdesk.management.commands.processar_alertas_sla.close_old_connections',
                   wraps=close_old_connections) as limpar:
            call_command('processar_alertas_sla', stdout=StringIO())
        self.assertEqual(limpar.call_count, 2)
        self.assertEqual(Notificacao.objects.filter(
            chamado=self.chamado, destinatario=self.tecnico, tipo='sla_proximo').count(), 1)

    def test_comando_continuo_real_grava_heartbeat_e_encerra_preservando_aviso(self):
        self.preparar_alerta()
        with tempfile.TemporaryDirectory() as tmp, \
                patch('helpdesk.management.commands.processar_alertas_sla.tempfile.gettempdir', return_value=tmp), \
                patch('helpdesk.management.commands.processar_alertas_sla.time.sleep', side_effect=KeyboardInterrupt), \
                patch('helpdesk.management.commands.processar_alertas_sla.close_old_connections',
                      wraps=close_old_connections) as limpar:
            call_command('processar_alertas_sla', continuo=True, intervalo=5, stdout=StringIO())
            self.assertTrue((Path(tmp) / 'portal-sla-heartbeat').is_file())
        self.assertEqual(limpar.call_count, 2)
        self.assertEqual(Notificacao.objects.filter(
            chamado=self.chamado, destinatario=self.tecnico, tipo='sla_proximo').count(), 1)

