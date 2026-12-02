# Chromium com PostgreSQL no Windows — 02/12/2026

[Índice de relatórios](README.md) · [Progresso](../progresso.md) · [CI da entrega](homologacao-postgresql-2026-12-01.md)

**Resultado:** aprovado no Windows/Docker Desktop do operador, conforme a saída de console compartilhada em 02/12/2026. Os 15 cenários HF-01 a HF-15 passaram, o contêiner encerrou com código 0 e o inicializador confirmou a cópia das evidências.

O [PR #72](https://github.com/sonmook/portal-chamados/pull/72) está integrado à `main`, no merge [`15bf294`](https://github.com/sonmook/portal-chamados/commit/15bf294cf4648936fde42ca41a3317ac2c8cbcd2), conferido separadamente no GitHub. A saída local não informa o hash exato do checkout; esse hash não foi inferido do merge. Versão funcional da entrega: 1.17.3.

## Execução observada

O operador executou, na pasta do clone:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar-postgres-teste.ps1 -HomologarNavegador
```

| Evidência da saída | Resultado |
| --- | --- |
| PostgreSQL | `accepting connections` antes de construir o serviço |
| Imagem opcional Chromium | Build concluído e contêiner `navegador` criado |
| HF-01 a HF-13 | Abertura, permissões, anexos, responsável, respostas, notas internas, espera, transferência, dois ciclos, indicadores, CSV/Excel e auditoria aprovados |
| HF-14 | Backup e restauração isolada preservam tabelas e arquivos privados |
| HF-15 | Login, histórico, anexos autorizados e indicadores da aplicação recuperada aprovados |
| Resultado consolidado | `PASS: 15 cenários de homologação funcional no Chromium, incluindo restauração isolada.` |
| Encerramento | `navegador-1 exited with code 0` |
| Cópia para o Windows | Compose informou `Copied`; inicializador exibiu a pasta de evidências |

A pasta informada, relativa ao clone, é `artifacts/homologacao-postgresql/20261202-103248-159/`. O roteiro produz `resultados.json`, capturas PNG e downloads CSV/XLSX. Esses arquivos locais não foram anexados nem inspecionados separadamente neste registro; a confirmação da cópia vem da saída compartilhada. O código exige concluir a limpeza dos bancos próprios antes de registrar aprovação; a execução terminou sem erro de limpeza, mas as contagens internas do JSON não foram conferidas separadamente.

## Mensagens esperadas nos testes de acesso

`Not Found`, `Forbidden` e o traceback de `PermissionDenied` aparecem nas tentativas deliberadas de consultar recursos sem autorização. HF-02 espera 404 para chamado/anexo e 403 para Excel administrativo; HF-05, HF-07 e HF-15 também conferem recursos que devem continuar inacessíveis. Cada cenário apresentou `PASS` depois dessas mensagens.

`Aborting on container exit...` é o encerramento esperado do comando Compose configurado com `--abort-on-container-exit`; nesta execução o contêiner encerrou com código 0. Essas mensagens, nesse contexto e acompanhadas dos resultados aprovados, não indicam uma falha da homologação. [Como interpretar a execução](../homologacao-postgresql.md#mensagens-esperadas).

## Escopo e próxima etapa

Este registro confirma o fluxo automatizado Chromium/PostgreSQL no Docker Desktop do operador, incluindo recuperação e navegação na cópia. A execução Windows não inclui o Open XML SDK: a validação externa dos dois Excel com zero erros pertence à [CI registrada anteriormente](homologacao-postgresql-2026-12-01.md). A regressão Django completa anterior no Windows, com 588 testes, também permanece uma [evidência distinta](regressao-postgresql-2026-12-01.md).

O ambiente usa contas e dados fictícios. A etapa de preparação PostgreSQL continua em andamento para definir a instalação do piloto e validar configuração operacional, acesso HTTPS, backup externo e recuperação, agendamento/retenção e serviços necessários à instalação. SMTP/OAuth reais e carga dependem do escopo escolhido. Após essa base, o planejamento funcional segue para fechamento estruturado por ciclo.
