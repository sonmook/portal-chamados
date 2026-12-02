# Regressão Django com PostgreSQL — 01/12/2026

[Índice](../README.md) · [Progresso](../progresso.md) · [PR #70](https://github.com/sonmook/portal-chamados/pull/70)

**Resultado:** aprovado na CI na revisão [`2c20017`](https://github.com/sonmook/portal-chamados/commit/2c2001766b70240ad27e5be04ab96b69dd3adcb7) e na execução local compartilhada pelo operador, com 588 testes e nenhum ignorado. O PR #70 está integrado. Versão funcional 1.17.3.

## Evidências

| Verificação | Resultado observado |
| --- | --- |
| Suíte Django com PostgreSQL como banco padrão | 588 testes, `OK`, nenhum ignorado; tempo da suíte 123,707 s |
| Ensaio SQLite fictício → PostgreSQL | Aprovado dentro da suíte; 223 registros e 4 arquivos |
| Backup/recuperação PostgreSQL | Aprovado dentro da suíte; 34 tabelas e 4 arquivos |
| Comando real de alertas em PostgreSQL | Execução única e contínua aprovadas, com reciclagem real de conexões, aviso persistido e heartbeat |
| Validação local SQLite | 588 testes em 52,029 s, `OK (skipped=6)`; cenários exclusivos PostgreSQL ignorados nesse backend |
| Testes locais das fixtures ajustadas | 98 testes aprovados |
| CI principal da revisão | Linux, Windows, dependências, homologação HTTPS, interface e Excel aprovados |
| Operador Windows/Docker Desktop — PostgreSQL | 588 testes em 113,357 s, `OK`, nenhum ignorado; banco temporário removido e relatório copiado |

Execuções: [PostgreSQL 46754098597](https://github.com/sonmook/portal-chamados/actions/runs/46754098597) e [CI principal 46754098765](https://github.com/sonmook/portal-chamados/actions/runs/46754098765). Os tempos pertencem a essas execuções; não são garantias de desempenho. A revisão registrada é a cabeça do PR; a CI testa a revisão de merge preparada pelo GitHub, identificada no JSON quando informada ao processo.

## Confirmação na máquina Windows do operador

Em 01/12/2026, o operador compartilhou a saída da suíte completa executada no clone local:

```text
Ran 588 tests in 113.357s

OK
Destroying test database for alias 'default' ('test_nexaltri_test')...
Regressão PostgreSQL: aprovado; 588 testes; 0 ignorados. Relatório: /app/artifacts/postgresql-completo/relatorio.json
```

O Compose confirmou a cópia, e o inicializador informou `artifacts/postgresql-completo/relatorio.json` na pasta local do clone. A evidência é a saída fornecida pelo operador; o JSON não foi anexado nem inspecionado separadamente. O hash exato da revisão local não foi informado nessa saída. A integração do PR #70 foi conferida separadamente no repositório.

O tempo de 113,357 s pertence a essa execução local e é distinto dos tempos de CI e SQLite da tabela. A aprovação confirma a regressão Django no Docker Desktop do operador, incluindo os cenários de migração/recuperação que integram a suíte.

## Escopo executado

O runner descobre toda a suíte Django, sem limitar a seleção aos grupos iniciais. A execução usa PostgreSQL real como banco Django padrão e o banco temporário `test_nexaltri_test`. Inclui autorização, equipes, transferências, ciclos, SLA, notas internas, indicadores, exportações, perfis, conquistas, administração, auditoria, migrações e os testes das ferramentas do projeto.

Alguns testes de helpers SQLite continuam usando arquivos SQLite temporários independentes. Testes de publicação criam repositórios Git fictícios; os cenários de concorrência PostgreSQL usam conexões reais. Isso descreve uma regressão completa do projeto sob esse perfil, sem afirmar que cada teste individual faça uma consulta PostgreSQL.

## Diferenças encontradas e corrigidas

A [primeira execução ampla](https://github.com/sonmook/portal-chamados/actions/runs/46752720859) executou 586 testes e revelou 45 erros concentrados em três causas:

- Fechamento de downloads e limpeza do comando de alertas encerravam a conexão da transação controlada por `TestCase`. As fixtures passaram a preservar a conexão do framework ao liberar respostas; testes unitários isolam a limpeza, e dois testes PostgreSQL em `TransactionTestCase` exercitam o comando real em autocommit.
- A fixture Excel gravava NUL em texto, aceito pelo SQLite e recusado pelo PostgreSQL. A verificação de exportação usa outro controle inválido para XML, persistível nos dois bancos, e NUL continua coberto diretamente no serializador.
- A imagem não possuía Git, exigido pelos testes reais das ferramentas de publicação. Git foi acrescentado à imagem de testes, sem ignorar esses cenários.

Nenhum cenário foi removido para conseguir aprovação. Não foram alteradas regras de atendimento ou migrações para contornar as diferenças das fixtures. Recusas de constraints podem aparecer nos logs do banco durante testes negativos; o resultado consolidado identifica a aprovação da suíte.

## Proteção e relatório

O runner exige o perfil `core.settings_postgres_test`, origem `nexaltri_test` e destino temporário `test_nexaltri_test`. Recusa filtros, keepdb, paralelismo e resultado vazio. A tentativa escreve um novo estado antes de executar, para não reutilizar uma aprovação antiga. Os testes das guardas confirmam recusa antes de preparar o banco e ausência de segredo no JSON.

O relatório em `artifacts/postgresql-completo/relatorio.json` registra versão, revisão informada, tempo, contagem, IDs das falhas/erros e motivos dos ignorados. Não publica mensagens de exceção, tracebacks, credenciais ou fixtures. A CI publica esse resumo como `nexaltri-regressao-postgresql`, junto dos relatórios de migração/backup, por 14 dias. Artefatos locais são excluídos do contexto de build.

## Próxima validação

A suíte `-ValidarCompleto` já foi confirmada no Docker Desktop do operador, conforme a saída acima. O resultado anterior de 7 testes de backup no Windows permanece registrado no [relatório de recuperação](recuperacao-postgresql-2026-12-01.md).

Na revisão deste relatório, o fluxo Chromium ainda usava SQLite. Posteriormente, o [PR #72](https://github.com/sonmook/portal-chamados/pull/72) aprovou o roteiro PostgreSQL na CI, conforme o [novo relatório](homologacao-postgresql-2026-12-01.md); a execução local desse roteiro permanece uma validação própria. SMTP/OAuth reais, carga, cópia externa, retenção, agendamento e configuração operacional continuam separados. [Como executar a suíte](../postgresql-testes.md#regressão-django-completa).
