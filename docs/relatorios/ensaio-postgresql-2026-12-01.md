# Ensaio SQLite → PostgreSQL — 01/12/2026

**Situação:** aprovado na CI e integrado à main.

**PR:** [#65 — PostgreSQL de testes e ensaio de migração SQLite](https://github.com/sonmook/portal-chamados/pull/65).

**Commit validado:** [`fe8d208`](https://github.com/sonmook/portal-chamados/commit/fe8d208eb04e536f405ef0a2b7f1e24d683aac94).

**Merge confirmado:** [`4ab4374`](https://github.com/sonmook/portal-chamados/commit/4ab4374b6cc1593ed76c5daa606ae91f45ea0de4), em 01/12/2026.

**Versão funcional:** 1.17.3, sem nova Release por esta preparação.

## Execuções e resultados

| Verificação | Resultado observado |
| --- | --- |
| Ambiente/reabertura no PostgreSQL da CI | 35 testes aprovados; execução registrada em 3,949 s |
| Serialização, proteção do destino e ensaio SQLite → PostgreSQL | 4 testes aprovados; execução registrada em 5,266 s |
| Comparação da origem fictícia e destino | 223 registros e 4 arquivos conferidos |
| CI principal | Linux, Windows, dependências, homologação, interface e Excel aprovados |
| Validação local no SQLite | 575 testes, `OK (skipped=3)`; casos exclusivos de PostgreSQL não executados nesse backend |
| Execução inicial no Windows do operador | 35 testes aprovados em 4,585 s, conforme saída compartilhada; banco temporário removido ao final |

**Evidências originais:** [CI PostgreSQL](https://github.com/sonmook/portal-chamados/actions/runs/46711047114) e [CI principal](https://github.com/sonmook/portal-chamados/actions/runs/46711047223). Os tempos descrevem essas execuções, não uma garantia de desempenho.

## Dados e verificações do ensaio

A origem foi criada pela automação em diretório temporário próprio e contém somente dados fictícios. Inclui quatro usuários, grupo e permissões, vínculos sociais fictícios, foto, anexos públicos/internos, notificações, preferências, respostas prontas e dois ciclos de atendimento. Os 223 registros incluem os cadastros e permissões gerados pelas migrações.

A carga ocorreu no banco temporário `test_nexaltri_test`, com recusa explícita de importação no banco do portal `nexaltri_test`. Foram comparados os modelos gerenciados da aplicação, com IDs, campos e relações, incluindo associações de grupos/permissões. A serialização preservou microssegundos e a ordem das listas de campos JSON; a reconstrução de vínculos não acrescentou eventos à auditoria original.

Os quatro arquivos foram copiados e comparados por hash. A navegação posterior à carga verificou login local, grupos/permissões, vínculo social preservado, foto, anexo público, anexo interno, recusa ao usuário alheio e sigilo da nota interna para o solicitante. Os dois ciclos e a preferência de colunas foram conferidos.

Indicadores, CSV e Excel foram solicitados após a importação. O Excel desse ensaio passou por verificação de integridade ZIP; a validação Open XML completa pertence ao workflow principal, executado separadamente. Novos usuários, chamados, comentários e ciclos foram criados para verificar ausência de colisão de IDs. O hash da origem SQLite e os arquivos de origem permaneceram inalterados.

## Relatório automático

O workflow publicou `nexaltri-ensaio-migracao`, com o arquivo `relatorio.json`. O JSON contém situação, contagens por modelo, total de registros/arquivos, hash da representação comparada e verificações realizadas. Não contém senhas, tokens ou conteúdo de chamados. A retenção do artefato na CI é de 14 dias; este resumo versionado mantém o registro da entrega.

## Limites e sequência

Este resultado valida o ensaio com origem fictícia na revisão atual do schema. Não representa transferência dos dados da máquina do operador, importação de schemas arbitrários ou antigos, restauração de backup PostgreSQL, homologação completa de produção ou implantação operacional.

Na conclusão deste ensaio, o próximo passo era backup e restauração PostgreSQL com arquivos privados. Essa entrega foi posteriormente integrada nos PRs #67 e #68 e sua suíte de recuperação foi aprovada na máquina Windows do operador. O [relatório de recuperação](recuperacao-postgresql-2026-12-01.md) registra a evidência posterior; acompanhar o [progresso](../progresso.md) e o [guia de testes](../postgresql-testes.md).
