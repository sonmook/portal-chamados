# Arquitetura e organização do código

[Índice da documentação](README.md) · [Configuração](configuracao.md) · [Regras de acesso](acesso-auditoria.md)

## Visão geral

A aplicação usa Django com renderização de templates no servidor. Requisições autenticadas passam pelas views e serviços de domínio do app `helpdesk`, que consultam o ORM e verificam o escopo do usuário. O navegador usa sessões e formulários com CSRF. O projeto não publica um contrato REST versionado para integrações externas.

| Componente | Responsabilidade |
| --- | --- |
| `core/` | Settings, URLs raiz, contexto de versão e integração do Django Admin |
| `helpdesk/models.py` e `helpdesk/migrations/` | Modelo relacional e evolução do schema |
| `helpdesk/views.py` e módulos de domínio | Atendimento, equipes, indicadores, notificações, conquistas e perfis |
| `helpdesk/templates/` e `templates/` | Páginas, formulários e telas de autenticação |
| `helpdesk/static/` | CSS, JavaScript, marca, ícones e fontes locais; parte dos recursos de interface também usa CDN |
| `helpdesk/report_templates/` | Modelo do relatório Excel |
| `helpdesk/management/commands/` | Dados fictícios, alertas e comandos de backup |
| `scripts/` | Inicialização, validação, ensaios, auditoria visual e publicação de versões |
| `deploy/` e `Dockerfile` | Homologação SQLite com Gunicorn/Caddy |
| `deploy/postgres-teste/` | Compose PostgreSQL local isolado e imagem com cliente PostgreSQL 18 |
| `.github/workflows/` | Validação, testes PostgreSQL e publicação de Releases |
| `docs/` | Guias, planejamento, relatórios, Releases e imagens históricas |

## Módulos de domínio

| Arquivo | Contrato principal |
| --- | --- |
| [acesso.py](../helpdesk/acesso.py) | Escopo de chamados/equipes, notas internas e permissão de distribuição |
| [atendimento.py](../helpdesk/atendimento.py) | Transições, espera, reabertura e consistência dos ciclos |
| [encaminhamento.py](../helpdesk/encaminhamento.py) | Abertura com decisão de equipe e registro de auditoria |
| [equipes.py](../helpdesk/equipes.py) e [user_security.py](../helpdesk/user_security.py) | Gestão de integrantes, pendências e preservação de administrador ativo |
| [calendario_sla.py](../helpdesk/calendario_sla.py) e [sla.py](../helpdesk/sla.py) | Cálculo dos prazos e filtros de SLA |
| [indicadores.py](../helpdesk/indicadores.py) | Relatório administrativo e exportações |
| [audit.py](../helpdesk/audit.py) e [signals.py](../helpdesk/signals.py) | Identificação do ator e eventos auditados |
| [backups.py](../helpdesk/backups.py) e [backups_postgres.py](../helpdesk/backups_postgres.py) | Cópia, verificação de referências e recuperação por backend |

## Modelo de dados

| Grupo | Modelos e relações |
| --- | --- |
| Atendimento | `Chamado` pertence a solicitante e equipe; pode ter técnico e autor do fechamento. `Comentario` referencia chamado e autor, com indicação de nota interna |
| Histórico | `HistoricoStatus` registra transições e motivos; `CicloAtendimento` guarda resultado de cada ciclo concluído |
| Equipes | `Equipe`, `IntegranteEquipe` e `RegraEncaminhamento` representam triagem, técnicos, coordenação e regra por categoria |
| Pessoas | Usuário Django, grupos/permissões, `Perfil` e vínculos sociais Allauth |
| Operação | `Notificacao`, `PreferenciaListaChamados` e `RespostaPronta` |
| Controle | `RegistroAuditoria` e `JanelaLogin` |
| Conquistas | `PlanoConquista`, `RegraConquista`, `ResolucaoConquista` e `Conquista` |

A fonte do schema é [models.py](../helpdesk/models.py), junto das migrações. Os nomes dos bancos e diretórios por perfil estão em [configuração](configuracao.md). Ainda não existe uma entidade de empresa com isolamento de múltiplos clientes: o piloto é planejado para uma empresa por instalação.

## Consistência das operações

Abertura pelo portal/Admin usa o serviço de encaminhamento; gravar `Chamado` diretamente não executa esse fluxo. Alterações de atribuição, situação e perfil usam controle de versão para recusar formulários antigos, normalmente com HTTP 409. Reabra o formulário e confira os dados atuais; não repita uma atualização antiga sem revisão.

Transações agrupam operações críticas e auditoria. Reaberturas preservam resultados de ciclos anteriores; uma transferência não reinicia o prazo. Notas internas não atualizam a interação pública. As regras completas estão em [equipes](equipes-encaminhamento.md), [ciclos](reabertura-chamados.md) e [auditoria](acesso-auditoria.md).

SQL direto, operações em lote e gravações que evitem os serviços podem não executar as mesmas validações/sinais. Uma integração deve respeitar esses contratos, a autorização e a transação; não basta inserir linhas nas tabelas.

## Dados persistentes e execução

Código e estáticos versionados são separados do banco, uploads e configuração local. SQLite fica em arquivo; PostgreSQL de testes usa volume do Compose. Fotos e anexos ficam em `MEDIA_ROOT` privado e são servidos pelas views autorizadas, sem publicação direta de `/media/`.

O portal local SQLite pode ser supervisionado junto do comando de alertas por `scripts/iniciar_local.py`. No Compose HTTPS, `app`, `alertas_sla` e `proxy` são serviços separados. O Compose PostgreSQL inicia `app` e `banco`; o servidor é `runserver`, destinado a testes. O serviço opcional `navegador`, perfil `homologacao`, usa a imagem Chromium para o roteiro funcional em bancos próprios, sem publicar portas ou montar os uploads do portal.

Não há troca automática de SQLite para PostgreSQL. Os ensaios geram dados fictícios próprios e não importam a base existente do operador. [Estado da evolução](progresso.md).

## Fechamento estruturado — v1.18.0

`CategoriaFechamento` mantém o catálogo administrável e uma chave Unicode para unicidade entre os bancos. `CicloAtendimento` referencia a categoria e guarda seu nome histórico, sintoma, diagnóstico, causa confirmada e solução. A view de conclusão bloqueia a categoria após validar o formulário e grava resultado/solução na transação existente. [Guia](fechamento-estruturado.md).

## Inventário de ativos — v1.19.0

[Guia do módulo](inventario-ativos.md). `LocalAtivo`, `Ativo`, `HistoricoAtivo` e `HistoricoAtivoChamado` registram cadastros, movimentações e vínculos. Edição e CSV são administrativos; consulta é por equipe ativa, e responsabilidade de uso não concede acesso. Chamados e ciclos preservam patrimônio/nome históricos. O painel Django permite somente consulta dos novos modelos.

## Investigação de Problemas/PRBs

A v1.20.0 acrescenta [models_problemas.py](../helpdesk/models_problemas.py), registrado pelo módulo de modelos do app, e [problemas.py](../helpdesk/problemas.py) para serviços transacionais. [Formulários](../helpdesk/forms_problemas.py) e [views](../helpdesk/views_problemas.py) aplicam escopo por equipe e apresentação autorizada de referências.

Seis modelos separam cadastro, notas, eventos, resultado de ciclo e pares de vínculo com chamados/ativos. Não há tabela de notificações ou SLA de PRB. Resolver o problema não chama os serviços de transição do atendimento. Resultados congelam campos técnicos, autoria/equipe e referências; a apresentação dos chamados é reavaliada conforme o acesso atual.

[homologar_navegador.py](../scripts/homologar_navegador.py) executa os roteiros de atendimento/inventário e PRBs em processos e massas independentes. O relatório conjunto só aprova depois dos dois processos e das verificações de recuperação/limpeza. O [guia](problemas-prb.md) descreve o protocolo de bloqueios e os limites.

## Gestão de Mudanças — v1.21.0

[models_mudancas.py](../helpdesk/models_mudancas.py) separa planejamento, revisão, decisão, execução, participantes, notas/eventos e pares de referência em nove modelos. [mudancas.py](../helpdesk/mudancas.py) centraliza autorização, versão, transação e auditoria. Ordem dos bloqueios: equipes por PK, mudança/revisões/execução, PRBs, ativos, administradores e demais usuários por PK. Alterações em usuários/equipes compartilham os bloqueios que protegem executores pendentes.

O início revalida a revisão exata, decisão e elegibilidade atuais, janela e referências. Autores não aprovam o plano; participantes não aceitam o próprio resultado. Consultas redigem referências sem acesso e não escrevem pela passagem do tempo. Não há transição automática de PRB/atendimento ou movimentação de ativos. O orquestrador exige três processos e 39 casos, com origem/cópia próprias. [Guia](gestao-mudancas.md) · [Validações](relatorios/v1.21.0-2026-12-03.md).
