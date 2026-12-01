# Recuperação PostgreSQL com arquivos — 01/12/2026

**Resultado do ensaio:** aprovado na CI e na execução local compartilhada pelo operador; entrega integrada à main.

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

## Validação na máquina Windows do operador

Em 01/12/2026, o operador atualizou o clone até `31a7318`, após os merges dos PRs #67 e #68. O Docker Desktop reconstruiu a imagem e apresentou banco e aplicação `Healthy`; o inicializador informou o portal disponível na porta 8001. Isso confirma a inicialização corrigida no ambiente do operador.

Na sequência, executou `iniciar-postgres-teste.ps1 -ValidarBackup` e compartilhou:

```text
Ran 7 tests in 7.122s

OK
Destroying test database for alias 'default' ('test_nexaltri_test')...
```

O Compose confirmou a cópia de `relatorio.json`, e o inicializador informou `artifacts/backup-postgresql/relatorio.json` na pasta local do clone. A evidência é a saída do terminal fornecida pelo operador; o JSON não foi anexado nem inspecionado separadamente. Os 7 testes aprovados correspondem à suíte automatizada de criação/verificação/recuperação, com origem fictícia, bancos e diretórios temporários.

A [CI PostgreSQL posterior à correção CRLF](https://github.com/sonmook/portal-chamados/actions/runs/46744123436) também aprovou 35 testes iniciais, 4 de migração e 7 de backup/recuperação. Conferiu 223 registros e 4 arquivos no ensaio e 34 tabelas e 4 arquivos na recuperação. A [CI principal da mesma revisão](https://github.com/sonmook/portal-chamados/actions/runs/46744123492) foi aprovada. Essas contagens detalhadas provêm da CI; a saída local compartilhada comprova os 7 testes, seu tempo, limpeza do banco e cópia do relatório.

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

A suíte foi aprovada no Compose Linux da CI e no Docker Desktop da máquina Windows do operador, com dados fictícios. Isso valida o procedimento automatizado local de testes; a transferência de uma cópia externa, a navegação manual na porta 8002 e a recuperação da instalação operacional ainda devem ser conferidas separadamente.

O procedimento exige pausa de todos os escritores para manter banco e arquivos consistentes. Usa banco e pasta novos; não substitui a instalação atual. Roles/grants globais do PostgreSQL e configuração de infraestrutura são preparados separadamente. Agendamento, retenção externa, PITR e homologação operacional continuam pendentes.

A sequência recomendada é ampliar a homologação funcional PostgreSQL e conferir configuração, operação e recuperação da instalação escolhida antes da entrega de fechamento estruturado.

Guia: [backup e recuperação PostgreSQL de testes](../backup-postgresql.md).
