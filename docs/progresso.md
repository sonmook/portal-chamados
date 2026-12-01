# Progresso da evolução do Nexaltri

**Atualizado em:** 01/12/2026  
**Versão funcional:** 1.17.3  
**Entrega PostgreSQL integrada:** [PR #65](https://github.com/sonmook/portal-chamados/pull/65), commit [`4ab4374`](https://github.com/sonmook/portal-chamados/commit/4ab4374b6cc1593ed76c5daa606ae91f45ea0de4).

## Decisões do projeto

- PostgreSQL é o banco escolhido para a futura instalação operacional.
- O piloto é planejado para uma empresa por instalação. Lojas/locais, departamentos e equipes pertencem a essa empresa; o atendimento de várias empresas na mesma instalação exige uma evolução própria.
- O operador informou que a instalação antiga contém apenas dados de teste. A etapa atual usa origem fictícia, sem solicitar ou importar um banco pessoal.
- A evolução funcional planejada segue a ordem: fechamento estruturado, inventário, problemas e mudanças. Os números de versão abaixo continuam propostos.

## Situação das entregas

| Etapa | Situação em 01/12/2026 | Evidência ou critério de conclusão |
| --- | --- | --- |
| Ambiente PostgreSQL local | Validado e integrado à main | Compose, perfil próprio, porta 8001, dados isolados e inicializador PowerShell; CI aprovada |
| Execução do ambiente no Windows do operador | Validação inicial confirmada | Saída enviada pelo operador: 35 testes, `OK`, banco temporário `test_nexaltri_test` removido |
| Ensaio SQLite → PostgreSQL com origem fictícia | Validado e integrado à main | 223 registros e 4 arquivos comparados; 4 testes do ensaio aprovados na CI |
| Backup/restauração PostgreSQL com arquivos privados | Pendente — próxima entrega | Criar backup completo e recuperar banco/arquivos em destino separado, com integridade e acesso conferidos |
| Homologação PostgreSQL completa e operação | Pendente | Ampliar cenários, validar recuperação, documentar instalação e conferir o ambiente operacional |
| v1.18.0 — fechamento estruturado | Planejado | Sintoma, categoria e diagnóstico preservados por ciclo; relatórios, permissões e recuperação |
| v1.19.0 — inventário | Planejado | Ativos, locais, responsáveis e histórico de chamados |
| v1.20.0 — problemas / PRBs | Planejado | Chamados relacionados, investigação, contorno, causa e validação |
| v1.21.0 — mudanças | Planejado | Plano, risco, aprovação por revisão, execução, validação e reversão |

A etapa 0 de PostgreSQL permanece **em andamento**. O ensaio fictício está concluído; a instalação operacional e sua recuperação ainda dependem das entregas pendentes. A confirmação dos 35 testes no Windows se refere ao ambiente inicial; não há confirmação de execução local do ensaio adicional pelo operador.

## Entrega integrada em 01/12/2026

O PR #65 acrescentou `core.settings_postgres_test`, Compose com PostgreSQL 18.7 e portal, dependências separadas com hashes, inicializador e workflow de testes. A configuração SQLite existente permanece disponível.

O ensaio usa uma origem SQLite temporária com usuários fictícios, grupos/permissões, vínculos sociais sem acesso externo, foto, anexos públicos/internos, notificações e dois ciclos. A importação é limitada a `test_nexaltri_test`; o banco do portal de testes não é o destino do ensaio.

Foram conferidos IDs, campos, relações/M2M, microssegundos e ordem de listas JSON, preservação de histórico e arquivos, login, sigilo de notas/anexos, indicadores, CSV e integridade ZIP do Excel. Novos registros foram criados para conferir as sequências de IDs. Os testes não demonstram ainda uma restauração de backup PostgreSQL nem a importação de um schema antigo.

## Validação e registros

| Registro | Resultado | Referência |
| --- | --- | --- |
| CI PostgreSQL | Aprovada: 35 testes iniciais + 4 testes do ensaio | [Execução 46711047114](https://github.com/sonmook/portal-chamados/actions/runs/46711047114) |
| CI principal | Aprovada: Linux, Windows, dependências, homologação, interface e Excel | [Execução 46711047223](https://github.com/sonmook/portal-chamados/actions/runs/46711047223) |
| Validação local SQLite | Aprovada: 575 testes, 3 cenários PostgreSQL ignorados nesse backend | [Resumo permanente](relatorios/ensaio-postgresql-2026-12-01.md) |
| Operador no Windows | Aprovada: 35 testes em 4,585 s | Saída compartilhada pelo operador em 01/12/2026 |

O [relatório permanente](relatorios/ensaio-postgresql-2026-12-01.md) reúne o escopo e as evidências. O guia [PostgreSQL de testes](postgresql-testes.md) descreve a execução e os limites. O workflow publica o JSON como artefato temporário, com retenção de 14 dias.

## Padrão de acompanhamento

A cada entrega, atualizar este arquivo, o destaque do README e o CHANGELOG. Registrar o resultado do teste realmente executado, seu PR/commit e o próximo passo. Corrigir a situação após merge ou implantação confirmada, mantendo os relatórios anteriores. Seguir também o [guia de versionamento](versionamento.md).
