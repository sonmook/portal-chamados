from django.urls import path
from . import construtor_conquistas as construtor
from . import conquistas
from . import perfis
from . import notificacoes
from . import respostas_prontas, categorias_fechamento
from . import colunas
from . import auditoria
from . import indicadores
from . import administracao
from . import views
from . import inventario
from . import views_problemas
from . import views_mudancas
from . import equipes
from . import regras_encaminhamento

# Define as rotas (URLs) do aplicativo Helpdesk.
# Cada path vincula um endereço web a uma função específica no arquivo views.py.
urlpatterns = [
    path('mudancas/', views_mudancas.listar, name='listar_mudancas'),
    path('mudancas/nova/', views_mudancas.editar, name='criar_mudanca'),
    path('mudancas/exportar.csv', views_mudancas.exportar, name='exportar_mudancas'),
    path('mudancas/<int:mudanca_id>/', views_mudancas.detalhe, name='detalhe_mudanca'),
    path('mudancas/<int:mudanca_id>/comparar/', views_mudancas.comparar, name='comparar_revisoes_mudanca'),
    path('mudancas/<int:mudanca_id>/editar/', views_mudancas.editar, name='editar_mudanca'),
    path('mudancas/<int:mudanca_id>/distribuir/', views_mudancas.distribuir, name='distribuir_mudanca'),
    path('mudancas/<int:mudanca_id>/acao/', views_mudancas.agir, {'acao': 'transicao'}, name='acao_mudanca'),
    path('mudancas/<int:mudanca_id>/nota/', views_mudancas.agir, {'acao': 'nota'}, name='nota_mudanca'),
    path('mudancas/<int:mudanca_id>/problemas/', views_mudancas.vincular, {'tipo': 'problema'}, name='vincular_problema_mudanca'),
    path('mudancas/<int:mudanca_id>/ativos/', views_mudancas.vincular, {'tipo': 'ativo'}, name='vincular_ativo_mudanca'),
    path('mudancas/<int:mudanca_id>/problemas/<int:vinculo_id>/remover/', views_mudancas.vincular, {'tipo': 'problema'}, name='remover_problema_mudanca'),
    path('mudancas/<int:mudanca_id>/ativos/<int:vinculo_id>/remover/', views_mudancas.vincular, {'tipo': 'ativo'}, name='remover_ativo_mudanca'),
    path('problemas/', views_problemas.listar, name='listar_problemas'),
    path('problemas/novo/', views_problemas.editar, name='criar_problema'),
    path('problemas/exportar.csv', views_problemas.exportar, name='exportar_problemas'),
    path('problemas/<int:problema_id>/', views_problemas.detalhe, name='detalhe_problema'),
    path('problemas/<int:problema_id>/editar/', views_problemas.editar, name='editar_problema'),
    path('problemas/<int:problema_id>/investigacao/', views_problemas.editar, {'investigacao': True}, name='investigar_problema'),
    path('problemas/<int:problema_id>/distribuir/', views_problemas.distribuir, name='distribuir_problema'),
    path('problemas/<int:problema_id>/nota/', views_problemas.agir, {'acao': 'nota'}, name='nota_problema'),
    path('problemas/<int:problema_id>/assumir/', views_problemas.agir, {'acao': 'assumir'}, name='assumir_problema'),
    path('problemas/<int:problema_id>/situacao/', views_problemas.agir, {'acao': 'situacao'}, name='situacao_problema'),
    path('problemas/<int:problema_id>/chamados/', views_problemas.vincular, {'tipo': 'chamado'}, name='vincular_chamado_problema'),
    path('problemas/<int:problema_id>/ativos/', views_problemas.vincular, {'tipo': 'ativo'}, name='vincular_ativo_problema'),
    path('problemas/<int:problema_id>/chamados/<int:vinculo_id>/remover/', views_problemas.vincular, {'tipo': 'chamado'}, name='remover_chamado_problema'),
    path('problemas/<int:problema_id>/ativos/<int:vinculo_id>/remover/', views_problemas.vincular, {'tipo': 'ativo'}, name='remover_ativo_problema'),
    path('inventario/', inventario.listar, name='listar_ativos'),
    path('inventario/novo/', inventario.editar, name='criar_ativo'),
    path('inventario/exportar.csv', inventario.exportar, name='exportar_ativos'),
    path('inventario/locais/', inventario.locais, name='gerenciar_locais_ativos'),
    path('inventario/locais/novo/', inventario.editar_local, name='criar_local_ativo'),
    path('inventario/locais/<int:local_id>/editar/', inventario.editar_local, name='editar_local_ativo'),
    path('inventario/<int:ativo_id>/', inventario.detalhe, name='detalhe_ativo'),
    path('inventario/<int:ativo_id>/editar/', inventario.editar, name='editar_ativo'),
    path('chamado/<int:chamado_id>/ativo/', inventario.vincular, name='vincular_ativo_chamado'),
    path('administracao/indicadores/', indicadores.painel, name='indicadores_administracao'),
    path('administracao/indicadores/exportar.csv', indicadores.exportar_csv, name='exportar_indicadores_csv'),
    path('administracao/indicadores/exportar.xlsx', indicadores.exportar_excel, name='exportar_indicadores_excel'),
    path('administracao/categorias-fechamento/', categorias_fechamento.gerenciar, name='gerenciar_categorias_fechamento'),
    path('administracao/categorias-fechamento/nova/', categorias_fechamento.editar, name='criar_categoria_fechamento'),
    path('administracao/categorias-fechamento/<int:categoria_id>/editar/', categorias_fechamento.editar, name='editar_categoria_fechamento'),
    path('administracao/respostas-prontas/', respostas_prontas.gerenciar, name='gerenciar_respostas_prontas'),
    path('administracao/respostas-prontas/nova/', respostas_prontas.editar, name='criar_resposta_pronta'),
    path('administracao/respostas-prontas/<int:resposta_id>/editar/', respostas_prontas.editar, name='editar_resposta_pronta'),
    path('chamado/<int:chamado_id>/respostas-prontas/<int:resposta_id>/', respostas_prontas.obter, name='obter_resposta_pronta'),
    path('preferencias/colunas-chamados/', colunas.salvar_ordem, name='salvar_ordem_colunas'),
    path('administracao/auditoria/', auditoria.listar_auditoria, name='listar_auditoria'),
    path('administracao/auditoria/<int:registro_id>/', auditoria.detalhe_auditoria, name='detalhe_auditoria'),
    path('administracao/', administracao.central_administracao, name='central_administracao'),
    path('notificacoes/', notificacoes.listar_notificacoes, name='listar_notificacoes'),
    path('notificacoes/ler-todas/', notificacoes.ler_todas_notificacoes, name='ler_todas_notificacoes'),
    path('notificacoes/<int:notificacao_id>/ler/', notificacoes.ler_notificacao, name='ler_notificacao'),
    path('conquistas/nova/',construtor.editar_plano,name='criar_plano'),
    path('conquistas/planos/<int:plano_id>/editar/',construtor.editar_plano,name='editar_plano'),
    path('conquistas/planos/<int:plano_id>/',construtor.prever_plano,name='prever_plano'),
    path('conquistas/planos/<int:plano_id>/publicar/',construtor.publicar_plano,name='publicar_plano'),
    path('conquistas/planos/<int:plano_id>/pausar/',construtor.pausar_plano,name='pausar_plano'),
    path('conquistas/planos/<int:plano_id>/aparencia/',construtor.aparencia_plano,name='aparencia_plano'),
    path('conquistas/', conquistas.minhas_conquistas, name='minhas_conquistas'),
    path('conquistas/gerenciar/', conquistas.gerenciar_conquistas, name='gerenciar_conquistas'),
    path('conquistas/gerenciar/<int:regra_id>/', conquistas.editar_conquista, name='editar_conquista'),
    path('meu-perfil/foto-base/', perfis.foto_base_perfil, name='foto_base_perfil'),
    path('meu-perfil/editar/', perfis.editar_perfil, name='editar_perfil'),
    path('meu-perfil/', perfis.meu_perfil, name='meu_perfil'),
    path('perfil/foto/<int:usuario_id>/', perfis.foto_perfil, name='foto_perfil'),
    path('equipes/encaminhamento/', regras_encaminhamento.listar_regras, name='listar_regras_encaminhamento'),
    path('equipes/encaminhamento/nova/', regras_encaminhamento.editar_regra, name='criar_regra_encaminhamento'),
    path('equipes/encaminhamento/<int:regra_id>/editar/', regras_encaminhamento.editar_regra, name='editar_regra_encaminhamento'),
    path('equipes/', equipes.gerenciar_equipes, name='gerenciar_equipes'),
    path('equipes/nova/', equipes.editar_equipe, name='criar_equipe'),
    path('equipes/<int:equipe_id>/editar/', equipes.editar_equipe, name='editar_equipe'),
    # --- Painel e Listagem ---
    path('', views.lista_chamados, name='lista_chamados'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # --- Gestão de Chamados ---
    path('chamado/<int:id>/anexo/', views.baixar_anexo, name='baixar_anexo'),
    path('chamado/<int:id>/comentario/<int:comentario_id>/anexo/', views.baixar_anexo, name='baixar_anexo_comentario'),
    path('novo/', views.novo_chamado, name='novo_chamado'),
    path('chamado/<int:id>/', views.detalhes_chamado, name='detalhes_chamado'),
    path('chamado/<int:id>/status/', views.atualizar_status, name='atualizar_status'), 
    path('chamado/<int:id>/notas-internas/', views.adicionar_nota_interna, name='adicionar_nota_interna'),
    path('chamado/<int:id>/reabrir/', views.reabrir_chamado, name='reabrir_chamado'),
    path('chamado/<int:id>/fechar/', views.fechar_chamado, name='fechar_chamado'),
    path('chamado/<int:chamado_id>/assumir/', views.assumir_chamado, name='assumir_chamado'),
    path('chamado/<int:chamado_id>/devolver/', views.devolver_chamado, name='devolver_chamado'),
    path('chamado/<int:id>/redistribuir/', views.redistribuir_chamado, name='redistribuir_chamado'),
    
    # --- Gestão de Usuários (Admin) ---
    path('usuarios/', views.gerenciar_usuarios, name='gerenciar_usuarios'),
    path('novo-usuario/', views.criar_usuario, name='criar_usuario'),
    path('usuarios/editar/<int:user_id>/', views.editar_usuario, name='editar_usuario'),
    path('usuarios/status/<int:user_id>/', views.alternar_status_usuario, name='alternar_status_usuario'),
]
