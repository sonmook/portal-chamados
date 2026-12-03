# Progresso da evolução do Nexaltri

**Atualizado em:** 03/12/2026

**Versão do código:** 1.21.0 em revisão ([guia](gestao-mudancas.md), [validações](relatorios/v1.21.0-2026-12-03.md)); versão publicada: 1.20.0, Problemas/PRBs integrados no [PR #81](https://github.com/sonmook/portal-chamados/pull/81), [publicados em Releases](https://github.com/sonmook/portal-chamados/releases/tag/v1.20.0) e com regressão/navegador aprovados no Windows. [Guia](problemas-prb.md) · [Notas](releases/v1.20.0.md) · [Registro local e limites](relatorios/v1.20.0-windows-2026-12-02.md).

**Continuidade em 03/12/2026:** [exploração dos PRBs registrada](relatorios/v1.20.0-exploracao-prbs-2026-12-03.md) e [planejamento de mudanças](planejamento-gestao-mudancas.md) aprovado no PR #83. A implementação v1.21.0 está no [PR #84](https://github.com/sonmook/portal-chamados/pull/84), com 745 testes PostgreSQL e 39 cenários por backend aprovados; ainda sem merge ou publicação.

**Versão anterior:** 1.19.1, integrada no [PR #78](https://github.com/sonmook/portal-chamados/pull/78), [publicada em Releases](https://github.com/sonmook/portal-chamados/releases/tag/v1.19.1) e com regressão PostgreSQL/Chromium aprovados no Windows do operador. [Registro local e limites](relatorios/v1.19.1-windows-2026-12-02.md). O inventário v1.19.0 foi integrado no [PR #77](https://github.com/sonmook/portal-chamados/pull/77) e [publicado em Releases](https://github.com/sonmook/portal-chamados/releases/tag/v1.19.0). A v1.18.0 está integrada no [PR #75](https://github.com/sonmook/portal-chamados/pull/75), [publicada em Releases](https://github.com/sonmook/portal-chamados/releases/tag/v1.18.0) e com validações automatizadas confirmadas no Windows do operador. [Evidências de CI e execução local](relatorios/v1.18.0-2026-12-02.md).

**Entregas PostgreSQL integradas:** [PR #65](https://github.com/sonmook/portal-chamados/pull/65), [PR #67](https://github.com/sonmook/portal-chamados/pull/67), [PR #68](https://github.com/sonmook/portal-chamados/pull/68), [PR #70](https://github.com/sonmook/portal-chamados/pull/70), [PR #72](https://github.com/sonmook/portal-chamados/pull/72) e [PR #75](https://github.com/sonmook/portal-chamados/pull/75).

**Revisão local informada na correção do clone:** [`31a7318`](https://github.com/sonmook/portal-chamados/commit/31a7318565f8e24530fed97a7a9033293ccfda43).

## Decisões do projeto

- PostgreSQL é o banco escolhido para a futura instalação operacional.
- Em 02/12/2026, o operador definiu uso individual e local no próprio Windows, com Docker/PostgreSQL e dados fictícios. Outras pessoas testarão em uma etapa futura, quando o acesso for planejado. A evolução funcional segue no ambiente local; a preparação da instalação operacional permanece planejada para adoção futura.
- O piloto é planejado para uma empresa por instalação. Lojas/locais, departamentos e equipes pertencem a essa empresa; o atendimento de várias empresas na mesma instalação exige uma evolução própria.
- O operador informou que a instalação antiga contém apenas dados de teste. A etapa atual usa origem fictícia, sem solicitar ou importar um banco pessoal.
- A evolução funcional planejada segue a ordem: fechamento estruturado, inventário, problemas e mudanças. As versões já implementadas estão identificadas na tabela; gestão de mudanças tem [proposta documentada para a v1.21.0](planejamento-gestao-mudancas.md), com revisão antes da implementação.

## Situação das entregas

| Etapa | Situação em 03/12/2026 | Evidência ou critério de conclusão |
| --- | --- | --- |
| Organização profissional da documentação | Validada e integrada à main no PR #69 | README, índices, guias e modelo de PR; [relatório da revisão](relatorios/revisao-documentacao-2026-12-01.md) |
| Regressão Django inteira com PostgreSQL | Integrada no PR #70 e ampliada até a v1.20.0; validada na CI e no Windows do operador | Windows: 693 testes em 151,939 s, nenhum ignorado, limpeza e cópia confirmadas; [evidência atual](relatorios/v1.20.0-windows-2026-12-02.md). Execuções anteriores preservadas no histórico |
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
| v1.21.0 — mudanças | Implementação em revisão; sem publicação | [Plano](planejamento-gestao-mudancas.md): risco/janela, aprovação independente por revisão, execução, validação/reversão, 24 critérios e dez cenários propostos |

A base PostgreSQL para os **testes locais individuais está validada**. A preparação da instalação operacional permanece planejada para uma etapa futura. O ambiente de testes e a suíte Django inteira, incluindo migração fictícia e recuperação automatizada, estão validados na CI e no Windows do operador. As saídas locais registram os 35 testes iniciais, os 7 de backup e, depois, os 588 testes completos sem ignorados. O PR #72 foi integrado; o roteiro Chromium com PostgreSQL passou na CI e teve os 15 cenários aprovados no Windows do operador em 02/12/2026, com código 0 e cópia das evidências confirmada. A instalação operacional e a recuperação externa continuam pendentes para a adoção futura; a próxima evolução funcional será desenvolvida e validada no ambiente local.

## Entregas integradas em 01/12/2026

O PR #65 acrescentou `core.settings_postgres_test`, Compose com PostgreSQL 18.7 e portal, dependências separadas com hashes, inicializador e workflow de testes. A configuração SQLite existente permanece disponível.

O ensaio usa uma origem SQLite temporária com usuários fictícios, grupos/permissões, vínculos sociais sem acesso externo, foto, anexos públicos/internos, notificações e dois ciclos. A importação é limitada a `test_nexaltri_test`; o banco do portal de testes não é o destino do ensaio.

Foram conferidos IDs, campos, relações/M2M, microssegundos e ordem de listas JSON, preservação de histórico e arquivos, login, sigilo de notas/anexos, indicadores, CSV e integridade ZIP do Excel. Novos registros foram criados para conferir as sequências de IDs. O ensaio do PR #65 não é um importador de schemas antigos ou arbitrários.

O PR #67 acrescentou backup lógico PostgreSQL com arquivos privados e manifesto, recuperação em banco/pasta novos, comparação de tabelas/sequências/arquivos e navegação automatizada na cópia. A suíte também recusa corrupção, referência de arquivo ausente e destino existente, e confere a limpeza de uma tentativa de recuperação que falha.

O PR #68 corrigiu CRLF no script Linux após clone Windows e acrescentou logs automáticos na falha de inicialização. A CI constrói deliberadamente com CRLF e confere a normalização dentro do contêiner. Após atualizar o clone, o operador confirmou a inicialização e aprovou a suíte de backup/restauração no Docker Desktop.

O PR #72 acrescentou o roteiro Chromium com PostgreSQL, bancos temporários próprios e navegação na cópia restaurada. Em 02/12/2026, o operador confirmou a execução dos 15 cenários no Docker Desktop, encerramento com código 0 e cópia das evidências para uma pasta nova. Os detalhes estão no [registro Windows](relatorios/homologacao-postgresql-windows-2026-12-02.md).

## Validação e registros

Exploração direta mais recente: **14 pontos do fluxo de PRBs conferidos em 03/12/2026** pelo assistente na interface local, após autenticação administrativa pelo operador. Dois ciclos encerrados com soluções distintas; vínculos/nota preservados e chamado com situação, ciclo e prazo originais. [Registro e limites](relatorios/v1.20.0-exploracao-prbs-2026-12-03.md). Versão 1.20.0 observada; backend e commit local não identificados independentemente.

Última regressão completa compartilhada: **693 testes PostgreSQL em 151,939 s, zero ignorados**, ensaio de 333 registros/quatro arquivos, backup de 45 tabelas/quatro arquivos e 29 cenários Chromium com código 0. [Evidências do operador em 02/12/2026](relatorios/v1.20.0-windows-2026-12-02.md). Os JSONs e arquivos locais não foram inspecionados separadamente; o hash Git do clone não consta da transcrição. A exploração de 03/12 não repetiu essa suíte nem valida antecipadamente o módulo de mudanças.

| Registro | Resultado | Referência |
| --- | --- | --- |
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

Revisar a [implementação da Gestão de Mudanças no PR #84](https://github.com/sonmook/portal-chamados/pull/84), com [guia](gestao-mudancas.md), [evidências](relatorios/v1.21.0-2026-12-03.md) e [capturas](imagens/v1.21.0/README.md). Após merge, acompanhar a publicação e validar a atualização no Windows do operador.

A versão do código é 1.21.0; a versão publicada continua 1.20.0 até a integração e a publicação. Preparação operacional e entrada de outros testadores continuam etapas futuras.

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

Os seis jobs principais e o ambiente PostgreSQL passaram, com 45 verificações visuais e quatro Excel sem erros Open XML. [Relatório, revisões e limites](relatorios/v1.21.0-2026-12-03.md). Capturas próprias de Chromium/SQLite têm manifesto e foram revisadas em desktop/celular. O PR permanece sem merge e a instalação local do operador não foi atualizada.

**Reforços finais da v1.21.0:** revisão `177f96a` / merge de teste `d8fa625`: 745 testes PostgreSQL em 235,652 s, nenhum ignorado; 745 testes SQLite em Linux/Windows com 21 exclusivos de PostgreSQL ignorados. Restrição de janela parcial reforçada e oito disputas novas, incluindo equipes/inventário em paralelo. [Revisões e checks](relatorios/v1.21.0-2026-12-03.md#reforços-finais-e-nova-regressão).
