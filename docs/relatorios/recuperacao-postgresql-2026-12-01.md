# Recuperação PostgreSQL com arquivos — 01/12/2026

**Resultado do ensaio:** aprovado na revisão indicada abaixo. A situação da integração pode ser consultada no PR.  
**Entrega:** [PR #67](https://github.com/sonmook/portal-chamados/pull/67).  
**Commit de código validado:** [`e9f7350`](https://github.com/sonmook/portal-chamados/commit/e9f7350ef5c3e7dd6ae5a68840c85d8307939f83).  
**Versão funcional:** 1.17.3; preparação técnica da etapa 0.

## Resultados observados

| Verificação | Resultado |
| --- | --- |
| Ambiente PostgreSQL e reabertura | 35 testes aprovados na execução PostgreSQL |
| Ensaio SQLite → PostgreSQL | 4 testes aprovados; 223 registros e 4 arquivos conferidos |
| Integridade e recuperação PostgreSQL | 7 testes aprovados em 6,085 s |
| Conteúdo recuperado | 34 tabelas públicas e 4 arquivos conferidos, incluindo sequências |
| Validação local SQLite | 582 testes, `OK (skipped=4)`; os cenários exclusivos de PostgreSQL foram ignorados nesse backend |

Evidência: [execução PostgreSQL 46720228849](https://github.com/sonmook/portal-chamados/actions/runs/46720228849). A [CI principal 46720228820](https://github.com/sonmook/portal-chamados/actions/runs/46720228820) verifica os demais cenários em Linux, Windows, homologação, interface, dependências e Excel. Os tempos descrevem essas execuções e não representam garantia de desempenho.

## Recuperação efetivamente executada

O teste criou sua própria origem fictícia, com os dados do ensaio anterior, e importou-os no PostgreSQL temporário. Gerou um arquivo custom real com `pg_dump` 18.7, reuniu arquivos privados e manifesto e recuperou o conjunto usando `pg_restore` em outro banco e outro diretório.

Foram comparados conteúdo SQL das tabelas públicas, contagens, hashes e estado das sequências antes/depois, incluindo os registros de migração. Os arquivos e as referências de anexos e fotos foram conferidos. A origem e a cópia permaneceram inalteradas.

Um processo Django separado usou o perfil do banco recuperado para repetir login local, grupos/permissões, vínculo social fictício preservado, acesso à foto, sigilo de nota/anexo interno, recusa ao usuário alheio, consulta de dois ciclos, indicadores, CSV e integridade ZIP do Excel. Criou novos usuários, chamados, comentários e ciclos para verificar as sequências de IDs após a recuperação.

## Recusas e falhas verificadas

- Criação exige declaração de escritores parados e recusa diretório existente.
- Manifesto/backend incorretos, caminhos inválidos, links simbólicos, arquivos adicionais e corrupção são recusados.
- Anexo ausente é recusado mesmo quando o manifesto de arquivos foi recalculado sem ele.
- O banco do portal não é aceito como nome de recuperação. Banco de destino existente é recusado sem alterar seu conteúdo.
- Cópia corrompida é recusada antes de criar o banco e o diretório de destino.
- Uma falha injetada no `pg_restore` remove somente o banco e a pasta novos criados pela própria tentativa; a origem e a cópia são preservadas.

O relatório automático `nexaltri-backup-postgresql` publica somente o resumo JSON, com retenção de 14 dias. Dumps, anexos, senhas e tokens não são publicados como artefatos da CI.

## Limites e próximo passo

A execução ocorreu no Compose Linux da CI, com dados fictícios. A validação automatizada não confirma execução do backup na máquina Windows do operador nem recuperação em infraestrutura externa. O guia inclui comandos manuais que ainda devem ser conferidos na instalação escolhida, inclusive a transferência de uma cópia externa e a navegação na porta 8002.

O procedimento exige pausa de todos os escritores para manter banco e arquivos consistentes. Usa banco e pasta novos; não substitui a instalação atual. Roles/grants globais do PostgreSQL e configuração de infraestrutura são preparados separadamente. Agendamento, retenção externa, PITR e homologação operacional continuam pendentes.

Após merge, a sequência recomendada é ampliar a homologação funcional PostgreSQL e conferir configuração, operação e recuperação da instalação escolhida antes da entrega de fechamento estruturado.

Guia: [backup e recuperação PostgreSQL de testes](../backup-postgresql.md).
