# Progresso da evolução do Nexaltri

**Pendência em 02/01/2027:** a exceção do Pillow expirou em 02/01 às 00h UTC; a auditoria atual retorna bloqueado e não aplica a exceção. Prazo/política preservados. Os 7/7 checks do PR #102 em 26/12 são históricos. [Evidências da atualização e da auditoria](relatorios/v1.26.0-windows-2027-01-02.md).

**Preservação da implementação em 26/12:** ensaio fictício v1.25 → v1.26 e cópia recuperada mantiveram integralmente os dados; a instalação ainda era v1.25.0 naquela etapa. [Registro histórico](relatorios/v1.26.0-2026-12-26.md). A atualização posterior tem registro próprio abaixo.

**Atualizado em:** 02/01/2027. v1.26.0 integrada no PR #102, publicada e instalada no Docker/Windows. Validações funcionais e preservação aprovadas; auditoria do Pillow bloqueada pela exceção expirada.

**Planejamento v1.26.0 em 26/12/2026:** integrado no [PR #101](https://github.com/sonmook/portal-chamados/pull/101). MEL-M17–20 implementadas nesta entrega: retorno após transferência, retomada, filtro temporal e resumo do conflito. [36 critérios e validações](relatorios/v1.26.0-2026-12-26.md).

**Auditoria do PR #101 em 26/12/2026:** exceção temporária do Pillow autorizada e datada, com prazo máximo 02/01/2027 00:00 UTC. Auditoria completa mantém o alerta explícito e bloqueia alterações fora da triagem; correção definitiva exige a distribuição oficial. [Regras, fontes e evidências](relatorios/triagem-pillow-pr101-2026-12-26.md). Mudança de CI/ferramentas; VERSION, `.env` e instalação mantidos.

**Versão do código:** 1.26.0, integrada no [PR #102](https://github.com/sonmook/portal-chamados/pull/102) conforme o plano do PR #101, publicada e instalada. [Implementação/CI de 26/12](relatorios/v1.26.0-2026-12-26.md) · [Atualização e pendência em 02/01](relatorios/v1.26.0-windows-2027-01-02.md). Resultados conservam revisões/datas próprias.

**Preservação em 16/12:** origem fictícia v1.24.0 e cópia recuperada mantiveram integralmente tabelas/metadados/sequências/arquivo após atualização e suítes. Instalação original continuou parada, com `.env`/checkout preservados e dois volumes idênticos em comparação somente leitura. QA próprio parado mantendo volumes. Sem implantação da v1.25.0 nesta etapa.

**Versão publicada e instalada localmente:** 1.26.0, commit `61519627f18f76b8b604c05c3819943459790dfe`, confirmada em 02/01/2027. `.env`/volumes reutilizados, backup anterior verificado, mesmas 54 tabelas/53 sequências/um arquivo preservados; 911 testes PostgreSQL sem ignorados e 59 cenários. HTTP 200 e app/banco saudáveis. Auditoria do Pillow bloqueada por prazo vencido. [Registro e limites](relatorios/v1.26.0-windows-2027-01-02.md).

**Planejamento v1.25.0 em 15/12/2026:** integrado no [PR #98](https://github.com/sonmook/portal-chamados/pull/98), incluindo as quatro melhorias MEL-M13–16, 32 critérios e preservação. A implementação integrada no PR #99 tem [validações próprias de 16/12](relatorios/v1.25.0-2026-12-16.md); o plano não é evidência antecipada dos testes. Django 6.0.11 da manutenção do PR #98 continua aplicado.

**Correção dos checks do PR #98 em 15/12/2026:** Django 6.0.9 → 6.0.11 no checkout separado, com hashes regenerados, demais versões preservadas e zero vulnerabilidades conhecidas em 17 dependências consultadas. Instalação nova e regressão Linux/SQLite aprovadas; checks da revisão final devem ser conferidos no PR. Preparação técnica sem alterar VERSION, Release ou instalação Docker. [Evidências, comandos e limites locais Windows](relatorios/correcao-dependencias-pr98-2026-12-15.md).

**Instalação anterior:** v1.24.0, instalada em 11/12/2026, com 826 testes/51 cenários e [registro próprio](relatorios/v1.24.0-windows-2026-12-11.md).

**Histórico da instalação v1.23.0:** v1.23.0, [instalada em 11/12/2026](relatorios/v1.23.0-windows-2026-12-11.md); seus 805 testes/47 cenários permanecem separados da instalação v1.24.0 e dos resultados da implementação.

**Exploração em 15/12/2026:** v1.24.0 percorrida com sete contas fictícias em ambiente separado; seis finais, oito revisões, seis decisões, três execuções e 50 eventos conferidos. Duas comparações integrais confirmaram 54 tabelas, 53 sequências, arquivo privado e `.env` da instalação inalterados. MEL-M13–16 propõem conflitos recuperáveis, diagnóstico específico, diferenças localizáveis e orientação de aceite independente. [Relatório, evidências e limites](relatorios/v1.24.0-exploracao-mudancas-2026-12-15.md). O [planejamento da v1.25.0](planejamento-gestao-mudancas-v1.25.0.md) foi integrado no PR #98; a implementação posterior tem registro próprio.

**Exploração em 11/12/2026:** após o merge confirmado do PR #94, sete contas fictícias percorreram seis mudanças em ambiente separado. Sete revisões, seis decisões, três execuções e 47 eventos conferidos; todos os registros finais e instalação original preservada. MEL-M09–12 propõem relato com confirmação fiel, foco/posição após preparar ou recusar, contexto da comparação e condição da janela na fila. [Relatório, capturas e limites](relatorios/v1.23.0-exploracao-mudancas-2026-12-11.md). Os achados fundamentaram o planejamento integrado no PR #95, implementado no PR #96; a instalação posterior tem registro próprio.

**Origem da v1.24.0:** [planejamento MEL-M09–12](planejamento-gestao-mudancas-v1.24.0.md), integrado no PR #95. Os 32 critérios orientaram a implementação, com 21 testes Django novos, MUD-19–22, acessibilidade, sigilo, concorrência PostgreSQL e ensaio de preservação. [Resultados e limites](relatorios/v1.24.0-2026-12-11.md). Implementação integrada no PR #96; publicação e instalação confirmadas no registro acima.

**Histórico da entrega v1.22.0:** [plano aprovado no PR #89](planejamento-gestao-mudancas-v1.22.0.md), implementado no PR #90 e instalado em 07/12. MEL-M01–03 e os rótulos da MEL-M04 foram entregues; MUD-11–14 ampliaram o conjunto daquela versão a 43 cenários. Massas temporárias independentes da instalação.

**Histórico da validação funcional v1.22.0:** revisão `0e988ec` aprovada nos sete checks da CI, com 773 testes PostgreSQL sem ignorados e 43 cenários por backend, recuperação isolada, 45 verificações visuais e quatro downloads Excel sem erros Open XML. Localmente, 66 testes de mudanças e 14 cenários passaram; a suíte completa daquela revisão teve 14 erros de criação Git, preservados como limite. [Fontes e revisões da implementação](relatorios/v1.22.0-2026-12-07.md). O resultado posterior da instalação publicada é independente: 774 testes e 43 cenários aprovados em 07/12, conforme o registro abaixo.

**Continuidade em 06/12/2026:** o operador executou a atualização da v1.21.0 para a v1.21.1. O assistente conferiu os arquivos locais e o portal: `.env` original reutilizado, volumes existentes confirmados, backup íntegro e mesmas 54 tabelas/53 sequências/um arquivo privado preservados após atualização e testes. Aprovados 749 testes PostgreSQL sem falhas/erros/ignorados e 39 cenários Chromium, com os três indicadores do rascunho sem executor, recuperação isolada e seis bancos temporários removidos. HTTP 200 e versão 1.21.1 confirmados. [Evidências e origem](relatorios/v1.21.1-windows-2026-12-06.md).

**Implementação em 11/12/2026:** [v1.23.0 conforme o planejamento](planejamento-gestao-mudancas-v1.23.0.md), incluindo MEL-M05–08 e MUD-15–18. O [registro funcional](relatorios/v1.23.0-2026-12-11.md) conserva critérios, testes e ensaio anterior à publicação; a [atualização Docker](relatorios/v1.23.0-windows-2026-12-11.md) tem execução própria. Sem migração, dependência ou nova configuração.

**Exploração em 10/12/2026:** ciclo de mudanças percorrido pelo assistente com sete contas fictícias independentes, banco/arquivos separados e relógio real. Dezoito pontos conferidos; cinco mudanças finais, seis revisões e 38 eventos, com aprovação/aceite independentes, passagem de executor e desfechos Concluída, Revertida, Falhou e Cancelada. Dados relacionados da massa e instalação original preservados. MEL-M05–08 propõem prontidão de início, ações orientadas, marcos finais claros e comparação de revisões. [Achados e limites](relatorios/v1.22.0-exploracao-mudancas-2026-12-10.md).

**Exploração em 04/12/2026:** o assistente percorreu 18 pontos de Gestão de Mudanças e encontrou falha P1 no detalhe/fila do rascunho sem executor, corrigida na v1.21.1 e mantida na v1.22.0. A MUD fictícia foi cancelada com histórico preservado. Ausência de outro aprovador elegível impediu explorar diretamente aprovação/execução. As quatro melhorias originaram o planejamento implementado na v1.22.0. [Achados, critérios e limites](relatorios/v1.21.0-exploracao-mudancas-2026-12-04.md).

**Histórico da v1.21.1:** v1.21.1, integrada no [PR #87](https://github.com/sonmook/portal-chamados/pull/87), publicada e com [atualização Windows de 06/12/2026](relatorios/v1.21.1-windows-2026-12-06.md). A v1.21.0 de Gestão de Mudanças e a v1.20.0 de PRBs conservam seus [registros de instalação](relatorios/v1.21.0-windows-2026-12-04.md) e [exploração](relatorios/v1.20.0-exploracao-prbs-2026-12-03.md).

**Histórico da v1.19.1:** 1.19.1, integrada no [PR #78](https://github.com/sonmook/portal-chamados/pull/78), [publicada em Releases](https://github.com/sonmook/portal-chamados/releases/tag/v1.19.1) e com regressão PostgreSQL/Chromium aprovados no Windows do operador. [Registro local e limites](relatorios/v1.19.1-windows-2026-12-02.md). O inventário v1.19.0 foi integrado no [PR #77](https://github.com/sonmook/portal-chamados/pull/77) e [publicado em Releases](https://github.com/sonmook/portal-chamados/releases/tag/v1.19.0). A v1.18.0 está integrada no [PR #75](https://github.com/sonmook/portal-chamados/pull/75), [publicada em Releases](https://github.com/sonmook/portal-chamados/releases/tag/v1.18.0) e com validações automatizadas confirmadas no Windows do operador. [Evidências de CI e execução local](relatorios/v1.18.0-2026-12-02.md).

**Entregas PostgreSQL integradas:** [PR #65](https://github.com/sonmook/portal-chamados/pull/65), [PR #67](https://github.com/sonmook/portal-chamados/pull/67), [PR #68](https://github.com/sonmook/portal-chamados/pull/68), [PR #70](https://github.com/sonmook/portal-chamados/pull/70), [PR #72](https://github.com/sonmook/portal-chamados/pull/72) e [PR #75](https://github.com/sonmook/portal-chamados/pull/75).

**Revisão local informada na correção do clone:** [`31a7318`](https://github.com/sonmook/portal-chamados/commit/31a7318565f8e24530fed97a7a9033293ccfda43).

## Decisões do projeto

**Exploração concluída em 26/12/2026:** v1.25.0 percorrida com sete contas fictícias independentes e seis finais, sete revisões, seis decisões, três execuções e 48 eventos. Duas comparações integrais confirmaram `.env`, 54 tabelas, 53 sequências e arquivo privado originais preservados. MEL-M17–20 propõem confirmação após transferência que retira acesso, retomada de reprovação, filtro temporal e comparação do rascunho em conflito. [Relatório, capturas, fontes e limites](relatorios/v1.25.0-exploracao-mudancas-2026-12-26.md). Registro incorporado ao [planejamento da v1.26.0](planejamento-gestao-mudancas-v1.26.0.md); sem implementação, publicação ou nova atualização Docker.

- PostgreSQL é o banco escolhido para a futura instalação operacional.
- Em 02/12/2026, o operador definiu uso individual e local no próprio Windows, com Docker/PostgreSQL e dados fictícios. Outras pessoas testarão em uma etapa futura, quando o acesso for planejado. A evolução funcional segue no ambiente local; a preparação da instalação operacional permanece planejada para adoção futura.
- O piloto é planejado para uma empresa por instalação. Lojas/locais, departamentos e equipes pertencem a essa empresa; o atendimento de várias empresas na mesma instalação exige uma evolução própria.
- O operador informou que a instalação antiga contém apenas dados de teste. A etapa atual usa origem fictícia, sem solicitar ou importar um banco pessoal.
- A sequência funcional fechamento estruturado, inventário, problemas e mudanças foi entregue até a v1.21.0, com a correção v1.21.1 e a evolução v1.22.0 instaladas. A [proposta original](planejamento-gestao-mudancas.md) e o [plano v1.22.0](planejamento-gestao-mudancas-v1.22.0.md) permanecem como referência histórica; o comportamento implementado está no guia atual.

## Situação das entregas

| Etapa | Situação registrada em 11/12/2026 | Evidência ou critério de conclusão |
| --- | --- | --- |
| Organização profissional da documentação | Validada e integrada à main no PR #69 | README, índices, guias e modelo de PR; [relatório da revisão](relatorios/revisao-documentacao-2026-12-01.md) |
| Regressão Django inteira com PostgreSQL | Integrada no PR #70 e ampliada até a v1.24.0 | Windows em 11/12: 826 testes em 225,469 s no relatório, zero falhas/erros/ignorados; [evidência local](relatorios/v1.24.0-windows-2026-12-11.md). Execuções anteriores preservadas no histórico |
| Ambiente PostgreSQL local | Validado e integrado à main | Compose, perfil próprio, porta 8001, dados isolados e inicializador PowerShell; CI aprovada |
| Execução do ambiente no Windows do operador | Inicialização corrigida e confirmada | Saída inicial: 35 testes, `OK`; após clone/atualização, PostgreSQL e aplicação Healthy no Docker Desktop |
| Ensaio SQLite → PostgreSQL com origem fictícia | Validado e integrado à main | 223 registros e 4 arquivos comparados; 4 testes do ensaio aprovados na CI |
| Backup/restauração PostgreSQL com arquivos privados | Integrado e validado na CI e no Windows | 7 testes locais em 7,122 s, `OK`, banco temporário removido e relatório copiado; CI confere 34 tabelas e 4 arquivos |
| Chromium com PostgreSQL e cópia recuperada | Integrado no [PR #72](https://github.com/sonmook/portal-chamados/pull/72); validado na CI e no Windows do operador | Windows: 15 cenários aprovados, código 0 e cópia das evidências confirmada; [registro local](relatorios/homologacao-postgresql-windows-2026-12-02.md). CI: limpeza de dois bancos e dois Excel com zero erros Open XML |
| Uso individual no próprio computador | Confirmado pelo operador em 02/12/2026 | Docker Desktop/PostgreSQL em `http://127.0.0.1:8001/`; dados fictícios e testes locais |
| Operação PostgreSQL, acesso de outros testadores e recuperação externa | Planejados para etapa futura | Definir a instalação e o acesso, conferir cópia externa/recuperação e documentar a operação antes da adoção operacional |
| v1.18.0 — fechamento estruturado | Integrado no [PR #75](https://github.com/sonmook/portal-chamados/pull/75), publicado e validado na CI e no Windows do operador | Windows: 617 testes sem ignorados e 15 cenários Chromium, código 0 e evidências copiadas. Excel/Open XML permanece validação da CI; [registro](relatorios/v1.18.0-2026-12-02.md) |
| v1.19.0 — inventário | Integrado no [PR #77](https://github.com/sonmook/portal-chamados/pull/77) e publicado em Releases | [Guia](inventario-ativos.md) · [Evidências](relatorios/v1.19.0-2026-12-02.md): CI com 649 testes PG sem ignorados e 21 cenários por backend |
| v1.19.1 — acesso e consulta do inventário | Integrada no [PR #78](https://github.com/sonmook/portal-chamados/pull/78), publicada e validada na CI e no Windows | 650 testes locais sem ignorados e 21 cenários Chromium, código 0 e cópia confirmada; [registro](relatorios/v1.19.1-windows-2026-12-02.md) |
| v1.20.0 — problemas / PRBs | Integrado, publicado e validado no Windows | Cadastro, investigação, notas, vínculos, ciclos, acesso, CSV e recuperação; [guia](problemas-prb.md) |
| Exploração direta dos PRBs em 03/12/2026 | Executada pelo assistente na interface local | 14 pontos conferidos com conta administrativa, dois ciclos e chamado preservados; [origem e limites](relatorios/v1.20.0-exploracao-prbs-2026-12-03.md) |
| v1.21.0 — mudanças | Integrada no PR #84, publicada e instalada no Docker/Windows | Migração aditiva 0033, backup verificado, dados/arquivo privado preservados, 745 testes e 39 cenários aprovados; [registro da atualização](relatorios/v1.21.0-windows-2026-12-04.md) |
| v1.21.1 — rascunho sem executor | Integrada no PR #87, publicada e instalada no Docker/Windows | Sem migração nova; `.env`, 54 tabelas/53 sequências e um arquivo preservados. 749 testes/39 cenários aprovados, incluindo detalhe/fila e atribuição posterior; [atualização e limites](relatorios/v1.21.1-windows-2026-12-06.md) |
| v1.22.0 — preparação e revisão | Integrada no PR #90, publicada e instalada no Docker/Windows em 07/12 | `.env` e volumes reutilizados, backup íntegro, dados preservados, 774 testes/43 cenários e indicadores de preparação/revisão aprovados; [atualização e limites](relatorios/v1.22.0-windows-2026-12-07.md) |
| v1.23.0 — execução e revisões | Integrada nos PRs #93/#91, publicada e instalada no Docker/Windows em 11/12 | Dados preservados, 805 testes/47 cenários aprovados; [registro anterior](relatorios/v1.23.0-windows-2026-12-11.md) |
| v1.24.0 — relatos e consultas | Integrada no PR #96, publicada e instalada no Docker/Windows em 11/12 | `.env`/volumes reutilizados, backup anterior íntegro, 54 tabelas/53 sequências/um arquivo preservados; 826 testes/51 cenários e recuperação isolada aprovados; [registro atual](relatorios/v1.24.0-windows-2026-12-11.md) |
| Exploração direta de Mudanças em 04/12/2026 | Executada; falha prioritária e melhorias registradas | 18 pontos, rascunho sem executor falha em duas telas, contorno e cancelamento conferidos; [relatório](relatorios/v1.21.0-exploracao-mudancas-2026-12-04.md) |

A base PostgreSQL para os **testes locais individuais está validada**. A instalação foi atualizada para a v1.24.0 em 11/12/2026, com `.env` e volumes existentes reutilizados e backup verificado com a imagem anterior antes da troca de código. A comparação integral confirmou as mesmas 54 tabelas, 53 sequências e um arquivo privado após atualização e testes. Aprovados 826 testes e 51 cenários em três processos independentes. [Resultado, evidências e limites](relatorios/v1.24.0-windows-2026-12-11.md). Validações anteriores permanecem históricas. Instalação operacional e recuperação externa continuam como etapas futuras.

## Entregas integradas em 01/12/2026

O PR #65 acrescentou `core.settings_postgres_test`, Compose com PostgreSQL 18.7 e portal, dependências separadas com hashes, inicializador e workflow de testes. A configuração SQLite existente permanece disponível.

O ensaio usa uma origem SQLite temporária com usuários fictícios, grupos/permissões, vínculos sociais sem acesso externo, foto, anexos públicos/internos, notificações e dois ciclos. A importação é limitada a `test_nexaltri_test`; o banco do portal de testes não é o destino do ensaio.

Foram conferidos IDs, campos, relações/M2M, microssegundos e ordem de listas JSON, preservação de histórico e arquivos, login, sigilo de notas/anexos, indicadores, CSV e integridade ZIP do Excel. Novos registros foram criados para conferir as sequências de IDs. O ensaio do PR #65 não é um importador de schemas antigos ou arbitrários.

O PR #67 acrescentou backup lógico PostgreSQL com arquivos privados e manifesto, recuperação em banco/pasta novos, comparação de tabelas/sequências/arquivos e navegação automatizada na cópia. A suíte também recusa corrupção, referência de arquivo ausente e destino existente, e confere a limpeza de uma tentativa de recuperação que falha.

O PR #68 corrigiu CRLF no script Linux após clone Windows e acrescentou logs automáticos na falha de inicialização. A CI constrói deliberadamente com CRLF e confere a normalização dentro do contêiner. Após atualizar o clone, o operador confirmou a inicialização e aprovou a suíte de backup/restauração no Docker Desktop.

O PR #72 acrescentou o roteiro Chromium com PostgreSQL, bancos temporários próprios e navegação na cópia restaurada. Em 02/12/2026, o operador confirmou a execução dos 15 cenários no Docker Desktop, encerramento com código 0 e cópia das evidências para uma pasta nova. Os detalhes estão no [registro Windows](relatorios/homologacao-postgresql-windows-2026-12-02.md).

## Validação e registros

Exploração direta mais recente: **ciclo da v1.24.0 em 15/12/2026**, com sete sessões independentes e banco/arquivos novos. Seis estados finais, oito revisões, seis decisões e 50 eventos; instalação e relacionados preservados. Quatro propostas MEL-M13–16 para planejar a v1.25.0. [Origem e limites](relatorios/v1.24.0-exploracao-mudancas-2026-12-15.md). As explorações anteriores permanecem históricas.

Última regressão completa local da implementação: **826 testes PostgreSQL sem ignorados e 826 SQLite/Linux com 29 exclusivos PostgreSQL ignorados**, revisão funcional `5631eac4cdd7006a9681e4e3ddf71ff5d2821ba8`, seguida de **51 cenários Chromium por backend**. [Comandos, fontes, ensaio e preservação](relatorios/v1.24.0-2026-12-11.md). A instalação na tag oficial `ce5a70f` aprovou outros **826 testes PostgreSQL em 225,469 s e 51 cenários**, com seis bancos temporários removidos; [registro Docker próprio](relatorios/v1.24.0-windows-2026-12-11.md). Os 805 testes/47 cenários da v1.23.0 permanecem históricos.

Regressão anterior: **774 testes PostgreSQL em 222,445 s conforme o relatório, zero falhas/erros/ignorados**, seguida de **43 cenários Chromium** em 07/12/2026. O assistente executou a atualização, acompanhou a saída e conferiu JSONs, backup e os dois inventários posteriores. A transcrição contém somente os marcos do atualizador. HTTP 200/versão 1.22.0 e checkout limpo foram confirmados ao término. [Registro de 07/12](relatorios/v1.22.0-windows-2026-12-07.md); commit `6100a2f378b0b2fbf9acc232d2529b9d312d3945`. Os [749 testes/39 cenários da v1.21.1](relatorios/v1.21.1-windows-2026-12-06.md) permanecem como evidência anterior.

| Registro | Resultado | Referência |
| --- | --- | --- |
| Assistente no Windows — atualização v1.24.0 em 11/12/2026 | `.env`/volumes reutilizados, backup anterior íntegro, 54 tabelas/53 sequências/um arquivo preservados; 826 testes/51 cenários, recuperação isolada e seis bancos temporários removidos | [Fontes locais, hashes e HTTP 200/versão 1.24.0 ao término](relatorios/v1.24.0-windows-2026-12-11.md) |
| Assistente no Windows — atualização v1.22.0 em 07/12/2026 | `.env`/volumes reutilizados, backup íntegro, 54 tabelas/53 sequências e um arquivo preservados; 774 testes/43 cenários, preparação/revisão e recuperação isolada aprovados | [Fontes locais, hashes e HTTP 200/versão 1.22.0 ao término](relatorios/v1.22.0-windows-2026-12-07.md) |
| Operador no Windows — atualização v1.21.1 em 06/12/2026 | `.env` reutilizado, backup íntegro, 54 tabelas/53 sequências e um arquivo privado preservados; 749 testes sem ignorados, 39 cenários e rascunho sem executor confirmado | [Arquivos conferidos pelo assistente, hashes e HTTP 200/versão 1.21.1](relatorios/v1.21.1-windows-2026-12-06.md) |
| Assistente na interface local — Mudanças em 04/12/2026 | 18 pontos; uma falha reproduzida no detalhe/fila, contorno confirmado, cancelamento e preservação visível dos relacionados; quatro propostas de melhoria | [Exploração direta e limites](relatorios/v1.21.0-exploracao-mudancas-2026-12-04.md) |
| Operador no Windows — atualização v1.21.0 em 04/12/2026 | Backup verificado, registros de 42 tabelas/41 sequências e um arquivo privado preservados; 745 testes sem ignorados, 39 cenários e HTTP 200/versão 1.21.0 | [Arquivos inspecionados, hashes e limites](relatorios/v1.21.0-windows-2026-12-04.md) |
| Assistente na interface local — PRBs em 03/12/2026 | 14 pontos conferidos, sem defeito funcional no recorte; dois ciclos, vínculos e chamado preservados | [Exploração direta e limites](relatorios/v1.20.0-exploracao-prbs-2026-12-03.md) |
| Operador no Windows — v1.20.0 | 693 testes, zero ignorados; 29 cenários Chromium, código 0 e cópias confirmadas | [Registro local e limites](relatorios/v1.20.0-windows-2026-12-02.md) |
| CI PostgreSQL após correção CRLF | Aprovada: 35 testes iniciais + 4 do ensaio + 7 de backup/recuperação | [Execução 46744123436](https://github.com/sonmook/portal-chamados/actions/runs/46744123436) |
| CI principal da mesma revisão | Aprovada: Linux, Windows, dependências, homologação, interface e Excel | [Execução 46744123492](https://github.com/sonmook/portal-chamados/actions/runs/46744123492) |
| Validação local SQLite da entrega de backup | Aprovada: 582 testes, 4 cenários PostgreSQL ignorados nesse backend | [Relatório de recuperação](relatorios/recuperacao-postgresql-2026-12-01.md) |
| Operador no Windows — ambiente inicial | Aprovada: 35 testes em 4,585 s | Saída compartilhada pelo operador em 01/12/2026 |
| Operador no Windows — inicialização após clone | Banco e aplicação Healthy | Saída do build após atualização até `31a7318` |
| Operador no Windows — backup/recuperação | Aprovada: 7 testes em 7,122 s; limpeza do banco e cópia do JSON confirmadas | Saída compartilhada pelo operador em 01/12/2026; JSON local não anexado nem inspecionado separadamente |
| CI — regressão Django inteira no PostgreSQL | Aprovada: 588 testes, nenhum ignorado | [Execução 46754098597](https://github.com/sonmook/portal-chamados/actions/runs/46754098597) |
| CI — Chromium com PostgreSQL e regressão ampliada | Aprovada: 15 cenários, dois bancos temporários removidos, dois Excel com zero erros; 593 testes Django sem ignorados | [Execução 46786186152](https://github.com/sonmook/portal-chamados/actions/runs/46786186152) · [Relatório](relatorios/homologacao-postgresql-2026-12-01.md) |
| Operador no Windows — Chromium com PostgreSQL | Aprovado: 15 cenários, código 0 e cópia das evidências confirmada | [Saída compartilhada em 02/12/2026](relatorios/homologacao-postgresql-windows-2026-12-02.md); JSON/capturas/downloads locais não inspecionados separadamente |
| CI — v1.18.0, fechamento estruturado | Aprovada: 617 testes PostgreSQL, 15 cenários por backend, recuperação e Excel | [Relatório e capturas](relatorios/v1.18.0-2026-12-02.md) |
| Operador no Windows — v1.18.0 | Aprovada: 617 testes em 105,126 s, nenhum ignorado; 15 cenários Chromium e código 0 | [Saídas compartilhadas em 02/12/2026](relatorios/v1.18.0-2026-12-02.md); limpeza/cópias confirmadas, JSONs/arquivos locais não inspecionados separadamente |
| Operador no Windows — regressão inteira | Aprovada: 588 testes em 113,357 s, nenhum ignorado | Saída fornecida pelo operador; banco temporário removido e relatório copiado; JSON local não anexado nem inspecionado separadamente |

Os relatórios permanentes de [migração fictícia](relatorios/ensaio-postgresql-2026-12-01.md) e [recuperação PostgreSQL](relatorios/recuperacao-postgresql-2026-12-01.md) reúnem o escopo e as evidências. O guia [PostgreSQL de testes](postgresql-testes.md) descreve a execução e os limites. O workflow publica os JSONs como artefatos temporários, com retenção de 14 dias.

## Próxima etapa

Revisar/integrar o [planejamento da **v1.25.0**](planejamento-gestao-mudancas-v1.25.0.md), com 32 critérios de aceite e testes previstos para MEL-M13–16, junto da [exploração incorporada](relatorios/v1.24.0-exploracao-mudancas-2026-12-15.md). Após aprovação, implementar em PR funcional próprio, com ensaio em cópia fictícia da v1.24.0, verificações integrais, revisão/backend e contagens reais. Nenhuma melhoria futura foi implementada por este plano.

Código, Release e instalação continuam na **v1.24.0**. Os 826 testes/51 cenários da atualização de 11/12 conservam sua execução própria, sem repetição nesta exploração. Preparação operacional, recuperação externa e entrada de outros testadores têm planejamento próprio.

## Padrão de acompanhamento

A cada entrega, atualizar este arquivo, o destaque do README e o CHANGELOG. Registrar o resultado do teste realmente executado, seu PR/commit e o próximo passo. Corrigir a situação após merge ou implantação confirmada, mantendo os relatórios anteriores. Preservar os destaques antigos no [histórico](historico-atualizacoes.md) e manter o [índice de versões](releases/README.md). Seguir também o [guia de versionamento](versionamento.md).

## Planejamento de Problemas/PRBs — 02/12/2026

O operador autorizou iniciar o planejamento do próximo módulo. O [plano do MVP v1.20.0](planejamento-problemas-prb.md) define cadastro e investigação interna, equipe/responsável, contorno, causa confirmada, solução validada, vínculos a vários chamados/ativos, estados, cancelamento e reabertura por ciclo.

A proposta inclui matriz de acesso, regras de revogação após transferências, proteção de pendências, concorrência, CSV administrativo e recuperação. Vinte critérios de aceite e oito cenários de navegador são propostos; o novo roteiro usará outra massa temporária, preservando os 21 cenários atuais e as contagens do atendimento. Resolver PRB não encerra chamados nem modifica seus prazos/conversas.

Sequência definida: domínio e migração aditiva; telas/vínculos; consulta/recuperação; validação integrada; PR funcional e Release após merge. O uso continua individual/local no PostgreSQL de testes. Naquela revisão documental, a versão permaneceu 1.19.1 e os modelos ainda não estavam implementados. A etapa funcional está registrada abaixo. O registro das validações Windows permanece no [PR #79](https://github.com/sonmook/portal-chamados/pull/79), acompanhado separadamente deste plano.

## Implementação de Problemas/PRBs — 02/12/2026

Implementação funcional integrada no PR #81 e publicada em 02/12/2026, a partir do plano aprovado no PR #80. Migração 0032 acrescenta seis modelos sem inferir investigações de chamados legados. Fila, formulários, notas, atribuição/transferência, vínculos, investigação, transições, ciclos e CSV têm autorização atual e proteção de versão.

A validação local da atualização aprovou metadados, dependências, configuração, migrações e 693 testes SQLite em 99,711 s, com 13 exclusivos de PostgreSQL ignorados nesse backend. A revisão `ceaeb05` foi aprovada na CI: 693 testes PostgreSQL sem ignorados, 29 cenários Chromium por backend, 45 verificações visuais e quatro downloads Excel sem erros Open XML. Migração: 333 registros/quatro arquivos; backup: 45 tabelas/quatro arquivos. [Relatório e limites](relatorios/v1.20.0-2026-12-02.md). O ambiente local não disponibilizou o download do Chromium; por isso não se declara execução local desses cenários.

A documentação do PR #79 foi incorporada na integração do PR #81, mantendo a evidência Windows anterior de 650 testes/21 cenários e seus limites. A nova saída do operador confirma 693 testes/29 cenários para a atualização orientada da v1.20.0; o hash do clone não foi inferido do merge remoto.

As capturas da v1.20.0 usam a fonte PostgreSQL `d35d3bd`/integração `a03bb8d`, com PNGs originais e manifesto de hashes. A revisão posterior amplia a conferência de sequências e os testes negativos do resumo; a origem das imagens permanece identificada. Os ajustes finais de documentação e mensagens do inicializador não equivalem, por si, a uma nova execução. O operador forneceu depois a [saída de sua execução Windows](relatorios/v1.20.0-windows-2026-12-02.md).

## Planejamento de Gestão de Mudanças — 03/12/2026

O operador autorizou preparar o plano e abrir um PR com o registro das validações. A [proposta da v1.21.0](planejamento-gestao-mudancas.md) define mudanças normais por equipe, impacto/risco, janela, planos, aprovação independente vinculada à revisão, execução, validação, reversão/falha e histórico. Relaciona PRBs/ativos com acesso atual e preserva atendimento, inventário e resultados anteriores.

São 24 critérios de aceite e dez cenários de navegador propostos, além dos 29 existentes, sem aprovação antecipada de implementação ou de testes. A [exploração administrativa dos PRBs](relatorios/v1.20.0-exploracao-prbs-2026-12-03.md) fica registrada separadamente da regressão Windows anterior. Este planejamento preserva VERSION 1.20.0, código, migrações, dependências, workflows, notas publicadas e imagens.

## Implementação de Gestão de Mudanças — 03/12/2026

O [PR #84](https://github.com/sonmook/portal-chamados/pull/84) implementa o plano aprovado no PR #83. A revisão funcional `2fe3402`, testada como merge `3fc3253`, aprovou 742 testes PostgreSQL sem ignorados e 39 cenários Chromium em cada backend, preservando os 29 anteriores. Linux e Windows aprovaram 742 testes SQLite com 19 exclusivos de PostgreSQL ignorados. Ensaio: 460 registros/quatro arquivos; backup: 54 tabelas/quatro arquivos. Os nove modelos novos e suas sequências integram a recuperação.

Os seis jobs principais e o ambiente PostgreSQL passaram, com 45 verificações visuais e quatro Excel sem erros Open XML. [Relatório, revisões e limites](relatorios/v1.21.0-2026-12-03.md). Capturas próprias de Chromium/SQLite têm manifesto e foram revisadas em desktop/celular. Na preparação desta implementação, o PR ainda estava sem merge e a instalação local não havia sido atualizada; o resultado posterior está registrado abaixo.

**Reforços finais da v1.21.0:** revisão `177f96a` / merge de teste `d8fa625`: 745 testes PostgreSQL em 235,652 s, nenhum ignorado; 745 testes SQLite em Linux/Windows com 21 exclusivos de PostgreSQL ignorados. Restrição de janela parcial reforçada e oito disputas novas, incluindo equipes/inventário em paralelo. [Revisões e checks](relatorios/v1.21.0-2026-12-03.md#reforços-finais-e-nova-regressão).

## Atualização da v1.21.0 no Docker/Windows — 04/12/2026

O PR #84 foi integrado e a Release v1.21.0 publicada em 03/12/2026, no commit `d3b8195b521d235c45753ededbcdf0d99472c2dd`. Em 04/12, o operador executou o atualizador local: aplicação pausada, backup da v1.20.0 criado/verificado e copiado, reconstrução da aplicação e migração 0033 confirmada. O `.env` original foi reutilizado; o projeto Compose e os volumes configurados permaneceram os mesmos.

O assistente conferiu os arquivos locais: 45 tabelas antes e 54 depois, com os nove modelos novos; registros de 42 tabelas e 41 sequências anteriores idênticos. As três tabelas de metadados Django e suas sequências admitem os acréscimos da migração/permissões. O dump e um arquivo privado listados no manifesto tiveram hashes conferidos; o arquivo privado manteve nome relativo e conteúdo.

Regressão PostgreSQL aprovada: 745 testes em 205,74 s, zero falhas/erros/ignorados. Chromium: 21 casos de atendimento/inventário, oito de PRBs e dez de mudanças, recuperação isolada e seis bancos temporários criados/removidos. Resultado final `aprovado`; portal com HTTP 200 e versão 1.21.0. [Relatório permanente e resumo sem dados privados](relatorios/v1.21.0-windows-2026-12-04.md).

## Fechamento da correção v1.21.1 — 06/12/2026

A revisão funcional `093ad54`, validada como merge `f7aa845`, aprovou os sete checks em 04/12: 749 testes PostgreSQL sem ignorados, 749 testes SQLite em Linux/Windows com 21 exclusivos de PostgreSQL ignorados, 39 cenários Chromium por backend e recuperação. O novo percurso de rascunho sem executor e atribuição posterior foi confirmado nos dois backends. Capturas e digests dos artefatos foram conferidos. Localmente, quatro regressões e os 45 testes do módulo passaram; as tentativas ampliadas locais ficaram reprovadas por restrições de acesso a temporários e são registradas separadamente. [Fontes e limites](relatorios/v1.21.1-2026-12-04.md). Esse registro antecede a instalação: o PR #87 foi integrado em 06/12 e a atualização posterior tem evidência própria abaixo.

## Atualização da v1.21.1 no Docker/Windows — 06/12/2026

Após merge e publicação, o operador executou o atualizador preparado pelo assistente no Windows. Backup da v1.21.0 criado/verificado com a imagem anterior e copiado antes da reconstrução. O `.env` original e os mesmos volumes foram reutilizados. As 54 tabelas, incluindo metadados Django, 53 sequências e um arquivo privado ficaram idênticos ao backup após a atualização e após as validações.

O assistente conferiu as fontes locais e o portal: 749 testes PostgreSQL em 203,511 s no relatório, zero falhas/erros/ignorados; 39 cenários Chromium, com os três indicadores do rascunho sem executor, recuperação isolada e seis bancos temporários removidos. HTTP 200 e versão 1.21.1 no commit `9e8dd46f6daf5eebe79e151cd310ded479ba7fb3`. [Relatório, resumo sanitizado e limites](relatorios/v1.21.1-windows-2026-12-06.md).

## Planejamento da v1.22.0 — 06/12/2026

Após confirmação do merge documental do PR #88, preparado [plano de preparação e revisão de mudanças](planejamento-gestao-mudancas-v1.22.0.md) sobre a main `0e03fb8e805115ffcf82fc0f59ee55a811344614`. As quatro melhorias da exploração foram confrontadas com serviços, formulários, consultas, templates e marcadores históricos atuais. O escopo inclui MEL-M01–03 e a parte de rótulos da MEL-M04, sem armazenar diferenças completas de valores.

Proposta define diagnóstico compartilhado sem escrita, revalidação transacional na submissão, carregamento POST sem perder valores/versão, orientação acessível e compatibilidade com eventos antigos. Vinte critérios de aceite e quatro novos cenários MUD guiam a implementação futura. Este trabalho é documental em checkout separado: VERSION, notas publicadas, Docker, `.env`, volumes e dados da instalação não foram alterados.

## Atualização da v1.22.0 no Docker/Windows — 07/12/2026

Após merge do PR #90 e publicação, o assistente executou o atualizador no Windows. O `.env` existente foi mantido e conferido por hash; os mesmos volumes foram confirmados. Backup criado/verificado com a imagem v1.21.1 e copiado antes da troca do código. A imagem anterior foi preservada. As 54 tabelas, incluindo metadados Django, 53 sequências e um arquivo privado ficaram idênticos ao backup após atualização e novamente após testes.

A regressão aprovou 774 testes PostgreSQL em 222,445 s, zero falhas/erros/ignorados. O Chromium aprovou 43 cenários, com três indicadores de rascunho, quatro de preparação/revisão, recuperação isolada e seis bancos temporários removidos. HTTP 200/versão 1.22.0 e checkout limpo no commit `6100a2f378b0b2fbf9acc232d2529b9d312d3945` confirmados ao término. [Relatório, resumo sanitizado e limites](relatorios/v1.22.0-windows-2026-12-07.md). Registro documental preparado em 10/12 com reconferência dos arquivos históricos, sem repetir a atualização ou as suítes.

## Exploração completa de Gestão de Mudanças — 10/12/2026

Planejamento e atribuição posterior, vínculos/nota, decisões independentes, reprovação/revisão 2, invalidação explícita, ciência de irreversibilidade, janela real, passagem de executor, relato parcial, validação, restauração, falha e cancelamento percorridos pela interface. Filtros/CSV e recusas para outra equipe/solicitante conferidos. Cinco mudanças finais, seis decisões e 38 eventos; o revisor que iniciou reversão não pôde aceitá-la.

MEL-M05–08 registram quatro oportunidades de clareza, sem alteração das regras. O projeto isolado foi parado mantendo seus volumes fictícios. Instalação original: 54 tabelas, 53 sequências, um arquivo privado e `.env` idênticos antes/depois, HTTP 200/versão 1.22.0 ao término. [Relatório, evidências e limites](relatorios/v1.22.0-exploracao-mudancas-2026-12-10.md). Os 774 testes/43 cenários de 07/12 permanecem históricos, sem repetição neste trabalho.

## Planejamento da v1.23.0 — 11/12/2026

A exploração com sete contas e cinco mudanças fundamenta quatro melhorias de orientação e leitura. O plano inclui prontidão para iniciar com relógio do servidor e regras transacionais, preparação de ação sem gravar e com requisitos compartilhados, apresentação de marcos sem preencher nulos e comparação de dois snapshots da mesma mudança com autorização atual e referências redigidas.

Foram definidos 28 critérios e quatro novos casos Chromium propostos, além de domínio/HTTP/formulários, disputas PostgreSQL, legados e ensaio de preservação/recuperação. Nenhuma suíte funcional foi repetida por esta revisão documental. VERSION, modelos, migrações, configuração, dados e notas publicadas permanecem preservados. [Plano, matriz e testes previstos](planejamento-gestao-mudancas-v1.23.0.md).
