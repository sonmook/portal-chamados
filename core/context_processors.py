from .version import VERSION


def portal(request):
    from helpdesk.notificacoes import notificacoes_visiveis
    total = notificacoes_visiveis(request.user).filter(lida_em__isnull=True).count()
    from helpdesk.administracao import SECOES
    pagina = getattr(request.resolver_match, 'url_name', None)
    return {'portal_version': VERSION, 'notificacoes_nao_lidas': total,
            'secao_administrativa': SECOES.get(pagina, ''),
            'central_administrativa': pagina == 'central_administracao',
            'secao_mudancas': bool(pagina and (pagina.endswith('_mudanca') or pagina in ('listar_mudancas', 'exportar_mudancas'))),
            'secao_problemas': pagina in ('listar_problemas', 'criar_problema', 'editar_problema', 'detalhe_problema',
                'investigar_problema', 'distribuir_problema', 'nota_problema', 'assumir_problema', 'situacao_problema',
                'vincular_chamado_problema', 'vincular_ativo_problema', 'remover_chamado_problema', 'remover_ativo_problema'),
            'secao_inventario': pagina in ('listar_ativos', 'criar_ativo', 'editar_ativo', 'detalhe_ativo',
                'gerenciar_locais_ativos', 'criar_local_ativo', 'editar_local_ativo')}
