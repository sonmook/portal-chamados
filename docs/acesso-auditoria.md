# Acesso, arquivos privados e auditoria

[Índice](README.md) · [Equipes](equipes-encaminhamento.md) · [Operação](operacao.md)

## Papéis e escopo

A [Gestão de Mudanças](gestao-mudancas.md) usa equipe atual, revisão autorizada e independência: criador, executor e autores não aprovam; participantes da execução não aceitam o próprio resultado. Transferências redigem referências sem acesso atual. Planos/notas ficam no histórico privado e a auditoria geral registra somente objeto, ação e marcadores. Os modelos de mudanças no Admin são somente consulta administrativa.

| Papel | Acesso no portal |
| --- | --- |
| Solicitante | Abre e acompanha seus próprios chamados e a conversa pública |
| Técnico ativo (`is_staff`) | Consulta chamados das equipes ativas a que pertence e seus próprios chamados como solicitante |
| Coordenador | Técnico com coordenação no vínculo da equipe; pode distribuir os chamados ativos dessa equipe |
| Administrador ativo (`is_superuser`) | Consulta geral e gestão administrativa, conforme as verificações das ações |

Vínculo com equipe, conta ativa e estado do chamado são revalidados pelo servidor. Ser administrador não concede automaticamente todas as ações de atendimento: responder como equipe/encerrar exige ser o responsável elegível. A reabertura tem regras próprias de solicitante ou responsável. [Regras dos ciclos](reabertura-chamados.md).

Fila, detalhes, indicadores e anexos compartilham o escopo. Notas internas são acessíveis a administradores e técnicos elegíveis da equipe atual; ser solicitante ou autor anterior não concede acesso interno. Transferências e remoções de vínculo podem revogar esse acesso. [Notas internas](notas-internas.md).

## Contas e autenticação

Novas contas são cadastradas por administradores no portal ou Django Admin. Os adapters fecham o cadastro público local/social. Login local funciona sem Google; OAuth exige configuração e validação do provedor na instalação. [Configuração](configuracao.md).

Login do portal (`/contas/login/`) e do Django Admin (`/admin/login/`) compartilham contadores por conta/IP e por IP no banco. POSTs que passam pelo CSRF contam, inclusive logins bem-sucedidos: **10 por conta/IP e 50 por IP**, em janelas fixas de **15 minutos**. O excesso retorna HTTP 429 com `Retry-After`; não é um bloqueio permanente. GETs e POSTs recusados por CSRF não consomem a cota. OAuth não é coberto por esse limitador; MFA ainda não está implementado.

O middleware aceita `X-Real-IP` apenas de redes confiáveis configuradas; o proxy deve substituir esse cabeçalho. `X-Forwarded-For` não é usado como identidade por esse fluxo. Sem a configuração correta, vários usuários podem compartilhar o IP do proxy. [Perfil operacional](operacao.md).

Antes de desativar/rebaixar um técnico, redistribua seus chamados pendentes. As telas preservam pelo menos um administrador ativo com acesso ao Admin (`is_active`, `is_staff`, `is_superuser`). Usuários referenciados pelo histórico têm exclusão protegida; desativação preserva os vínculos. SQL direto não oferece as mesmas proteções de negócio.

## Anexos e fotos

Anexos novos de abertura, comentário e resolução aceitam PNG, JPEG e PDF, até **10 MB**, com extensão e assinatura básica compatíveis. Essa verificação não é um antivírus nem uma decodificação completa. Arquivos antigos não são revalidados/removidos automaticamente.

Downloads usam as rotas autorizadas `/chamado/<id>/anexo/` e `/chamado/<id>/comentario/<id>/anexo/`, como conteúdo binário e sem cache compartilhado. Mantenha `MEDIA_ROOT` privado, separado dos estáticos públicos. Não configure alias público para uploads. O Compose HTTPS bloqueia `/media/` no proxy.

Fotos de perfil possuem validação e normalização próprias: formatos, tamanho, recorte, metadados e rota autenticada estão descritos em [perfis](perfis.md). Não aplique o limite de anexos como se fosse o limite de foto.

## Histórico e ações administrativas

Chamados concluídos preservam as soluções e ciclos anteriores; retomada ocorre por reabertura. O Django Admin restringe edição de concluídos e não oferece exclusão de chamados/comentários nem edição de comentários. Equipe/responsável seguem o fluxo de transferência auditado do portal.

`ultima_interacao_em` acompanha a conversa pública, incluindo solução e reabertura. Alterações administrativas não equivalem a uma mensagem; notas internas não atualizam a atividade pública. Registros históricos e campos com ausência conhecida não recebem datas inventadas.

## Trilha de auditoria

O registro contém data, ator, origem (portal/admin/sistema), objeto e alterações. Status, IDs de vínculos/papéis, ativação e datas podem guardar antes/depois. Nomes, e-mail, senha, textos de descrição/comentário e caminhos de anexos são indicados como campos alterados, sem copiar esses conteúdos. Senhas e hashes não são armazenados nessa trilha.

Mudanças de grupos/permissões registram os IDs. Sem requisição identificada, o ator pode ficar vazio e a origem ser sistema. A coleta não reconstrói retroativamente todos os eventos anteriores. Administradores consultam os registros, sem botões de criação/edição/exclusão na interface.

A trilha não é imutável contra administradores do banco. SQL direto, `QuerySet.update`, `bulk_create` e alterações externas podem evitar sinais; integrações devem usar transações e auditoria explícita quando necessário. O conjunto banco + uploads + auditoria integra o backup. [Arquitetura](arquitetura.md) · [Backup PostgreSQL](backup-postgresql.md).

## Limites e decisões operacionais

A política de retenção/anonimização, armazenamento externo protegido, controles de tráfego, capacidade, MFA e canal privado de relatos de segurança dependem de decisões próprias. Os controles documentados descrevem o código atual e os testes indicados; não constituem uma auditoria completa de segurança da infraestrutura.

## Fechamento estruturado — v1.18.0

Categoria de fechamento, sintoma e diagnóstico do ciclo são internos e seguem a mesma elegibilidade de acesso às notas. A solução continua pública aos perfis autorizados a consultar o chamado. O catálogo e suas exportações são administrativos. A auditoria dos novos resultados registra os campos alterados sem duplicar o conteúdo técnico. [Regras e limites](fechamento-estruturado.md).

## Inventário de ativos — v1.19.0

[Guia do módulo](inventario-ativos.md). `LocalAtivo`, `Ativo`, `HistoricoAtivo` e `HistoricoAtivoChamado` registram cadastros, movimentações e vínculos. Edição e CSV são administrativos; consulta é por equipe ativa, e responsabilidade de uso não concede acesso. Chamados e ciclos preservam patrimônio/nome históricos. O painel Django permite somente consulta dos novos modelos.
