# Nexaltri — Gestão de chamados e atendimento de TI

![Marca Nexaltri](helpdesk/static/helpdesk/brand/logo.svg)

**Versão do código: 1.26.0** · [Notas da versão](docs/releases/v1.26.0.md) · [Releases oficiais](https://github.com/sonmook/portal-chamados/releases) · [Documentação](docs/README.md) · [Progresso](docs/progresso.md)

Portal de atendimento de TI desenvolvido com Python e Django. Reúne chamados, equipes, inventário, investigação de problemas, gestão de mudanças, prazos de SLA, conversas, notas internas, indicadores e auditoria em uma aplicação web em português.

## Por onde começar

| Objetivo | Guia |
| --- | --- |
| Testar no Windows com PostgreSQL e Docker | [Ambiente PostgreSQL de testes](docs/postgresql-testes.md) |
| Desenvolver com Python e SQLite | [Desenvolvimento local](docs/desenvolvimento.md) |
| Atualizar um clone ou substituir o pacote ZIP | [Atualização e recuperação](docs/atualizacao.md) |
| Conhecer módulos, dados e regras | [Arquitetura](docs/arquitetura.md) · [Acesso e auditoria](docs/acesso-auditoria.md) |
| Operar uma instalação ou preparar homologação HTTPS | [Operação](docs/operacao.md) · [Homologação](docs/homologacao.md) |
| Contribuir e abrir um PR | [Guia de contribuição](CONTRIBUTING.md) |

## Estado atual

| Área | Situação |
| --- | --- |
| Versão publicada | [v1.26.0](docs/releases/v1.26.0.md), integrada no [PR #102](https://github.com/sonmook/portal-chamados/pull/102), [publicada](https://github.com/sonmook/portal-chamados/releases/tag/v1.26.0) e [instalada no Docker em 02/01/2027](docs/relatorios/v1.26.0-windows-2027-01-02.md) |
| Produto | Gestão de Mudanças com retorno autorizado após transferência, retomada da reprovação, filtro temporal e comparação do rascunho; v1.26.0 publicada e instalada |
| Desenvolvimento local | SQLite, perfil `core.settings`, porta 8000 |
| PostgreSQL | Ambiente isolado de testes na porta 8001; banco, migração fictícia e recuperação automatizada validados |
| Homologação Docker/HTTPS existente | Gunicorn e Caddy com SQLite; depende da infraestrutura e configuração do operador |
| Instalação local | v1.26.0 no Docker desde 02/01/2027, `.env`/volumes reutilizados, backup anterior verificado e dados preservados. [Atualização e pendência de auditoria](docs/relatorios/v1.26.0-windows-2027-01-02.md) |
| Exploração de Mudanças | v1.25.0 em 26/12/2026: sete contas fictícias, seis finais, sete revisões, seis decisões e 48 eventos; dados originais preservados e MEL-M17–20 registradas. [Relatório, capturas e limites](docs/relatorios/v1.25.0-exploracao-mudancas-2026-12-26.md) |
| Entrega atual | v1.26.0 integrada no PR #102, publicada e instalada; [implementação/CI](docs/relatorios/v1.26.0-2026-12-26.md) e [atualização Docker](docs/relatorios/v1.26.0-windows-2027-01-02.md) com registros próprios |
| Planejamento atual | [v1.26.0](docs/planejamento-gestao-mudancas-v1.26.0.md), integrado no PR #101 e implementado nesta entrega; MEL-M17–20 e MUD-27–30 |
| Plano da entrega | [Planejamento v1.26.0](docs/planejamento-gestao-mudancas-v1.26.0.md), integrado no PR #101; 36 critérios implementados no PR #102 e instalação com [evidências próprias](docs/relatorios/v1.26.0-windows-2027-01-02.md) |
| Validação da implementação | v1.26.0: 911 testes PostgreSQL sem ignorados; 911 Linux/SQLite com 37 exclusivos PostgreSQL ignorados; 59 cenários por backend. [Revisões e limites](docs/relatorios/v1.26.0-2026-12-26.md) |
| Validação da instalação | v1.26.0: 911 testes PostgreSQL sem ignorados, 59 cenários Chromium, recuperação e dados preservados. [Registro Windows](docs/relatorios/v1.26.0-windows-2027-01-02.md). Auditoria do Pillow bloqueada pela exceção expirada |

O perfil `core.settings_production` ainda usa SQLite. A preparação PostgreSQL não muda automaticamente o banco de uma instalação existente. O uso atual é individual e local, com dados fictícios. A v1.26.0 foi instalada em 02/01/2027, reutilizando `.env` e volumes, com backup anterior verificado e dados preservados; 911 testes e 59 cenários aprovados. A auditoria do Pillow ficou bloqueada pela exceção vencida, sem renovação. [Registro local e limites](docs/relatorios/v1.26.0-windows-2027-01-02.md). A entrada de outros testadores e a preparação operacional continuam em etapas próprias.

## Atualizações do projeto

### 02/01/2027 — Atualização da v1.26.0 no Docker/Windows

Tag oficial instalada com `.env` e volumes existentes, backup verificado pela imagem v1.25.0 antes da troca do código e reconstrução. Mesmas 54 tabelas, 53 sequências e um arquivo privado preservados após atualização e após **911 testes PostgreSQL e 59 cenários Chromium**. App/banco saudáveis e HTTP 200/versão 1.26.0. **Auditoria do Pillow bloqueada pela exceção expirada, sem prorrogação.** [Registro, evidências e limites](docs/relatorios/v1.26.0-windows-2027-01-02.md). Este PR documenta a execução concluída.

### 26/12/2026 — Implementação da v1.26.0

Quatro melhorias MEL-M17–20 implementadas conforme o PR #101: transferência com confirmação em destino permitido, parecer/retomada de Reprovada, filtro de janela na fila/CSV e resumo entre rascunho enviado e versão salva. **911 testes PostgreSQL e Linux/SQLite; 59 cenários por backend**, com recuperação isolada. [36 critérios, comandos, medições e limites](docs/relatorios/v1.26.0-2026-12-26.md) · [Capturas](docs/imagens/v1.26.0/README.md). `.env` e instalação atual mantidos; a versão publicada/instalada continua 1.25.0. O alerta do Pillow permanece sob a exceção temporária já aprovada, com prazo original.

### 26/12/2026 — Exceção temporária controlada do Pillow no PR #101

Ativação autorizada e datada para o único alerta CVE-2026-137940/GHSA-rr9w-vmjp-9cg9 em Pillow 13.0.0. Auditoria integral com hashes, alerta visível, aprovação/prazo e guardas para publicação da correção, mudança de fontes/dependências, novos alertas e falhas de consulta. Validade máxima: **02/01/2027 00:00 UTC**, ou antes conforme as condições. [Triagem, limites e validações](docs/relatorios/triagem-pillow-pr101-2026-12-26.md). Esta manutenção altera a CI e acrescenta testes; Pillow, VERSION 1.25.0, `.env` e instalação permanecem mantidos.

### 26/12/2026 — Planejamento da v1.26.0 e exploração da v1.25.0

[Plano para revisão](docs/planejamento-gestao-mudancas-v1.26.0.md): retorno após transferência que retira acesso, retomada de reprovação, filtro temporal da fila/CSV e diferenças entre rascunho e versão salva. São 36 critérios e quatro cenários novos previstos, com projeção futura de 30 MUD/59 globais. Incorpora a [exploração com sete contas fictícias](docs/relatorios/v1.25.0-exploracao-mudancas-2026-12-26.md), 48 eventos e dados preservados. O planejamento original foi somente documental; o mesmo PR incorpora a manutenção de auditoria descrita acima. VERSION, código funcional, `.env`, volumes, notas publicadas e instalação permanecem mantidos.

### 19/12/2026 — Atualização da v1.25.0 no Docker/Windows

Atualização para a tag oficial, reutilizando `.env` e os dois volumes existentes. Backup criado/verificado com a imagem v1.24.0 antes da troca do código, com cópia local e imagem anterior preservadas. Mesmas 54 tabelas, 53 sequências e um arquivo privado após atualização e novamente após **855 testes PostgreSQL sem ignorados e 55 cenários Chromium**. HTTP 200/versão 1.25.0 e app/banco saudáveis confirmados. [Registro e evidências](docs/relatorios/v1.25.0-windows-2026-12-19.md). Documentação em checkout separado, sem repetir a instalação.


### 16/12/2026 — Implementação da v1.25.0

MEL-M13–16 entregam conflito recuperável com versão salva independente, diagnóstico causal de autorização/janela, recorte de diferenças e orientação de aceite. **855 testes PostgreSQL sem ignorados, 855 SQLite/Linux com 34 exclusivos PostgreSQL ignorados e 55 cenários Chromium por backend**. Ensaio v1.24.0/recuperação e volumes originais preservados; instalação permanece na versão publicada. [Relatório, critérios e limites](docs/relatorios/v1.25.0-2026-12-16.md) · [Cinco capturas reais](docs/imagens/v1.25.0/README.md). Implementação integrada no PR #99 e publicada; a instalação posterior tem [registro próprio](docs/relatorios/v1.25.0-windows-2026-12-19.md).

### 15/12/2026 — Correção da auditoria do PR #98

Django atualizado de 6.0.9 para **6.0.11** no checkout do PR, com hashes regenerados e demais versões preservadas. Auditoria: 17 dependências e zero vulnerabilidades conhecidas. Instalação nova com hashes e regressão Linux/SQLite aprovadas; situação da CI na revisão final do PR. [Resultados e limites locais Windows](docs/relatorios/correcao-dependencias-pr98-2026-12-15.md). Preparação técnica junto ao planejamento, sem nova Release ou atualização do Docker instalado e de seus dados.

### 15/12/2026 — Planejamento da v1.25.0

Proposta para as quatro melhorias da exploração: recuperar conflitos do planejamento, distinguir causas de autorização/janela, localizar diferenças e explicar impedimento de aceite independente. O [plano](docs/planejamento-gestao-mudancas-v1.25.0.md) define 32 critérios de aceite, testes de domínio/HTTP/acessibilidade/concorrência e MUD-23–26, com previsão de 26 cenários de mudanças/55 no conjunto. Preserva versões, transações, independência, dados e CSV de dez colunas; ensaio em cópia v1.24.0 e backup anterior são exigidos para a futura entrega. A exploração e seu JSON sanitizado são incorporados ao PR. Código, Release e Docker permanecem na v1.24.0.

### 15/12/2026 — Exploração da v1.24.0 para planejar a v1.25.0

Seis mudanças percorridas com sete contas independentes em banco/arquivos separados: Concluída, Revertida, Falhou e três Canceladas. Oito revisões, seis decisões, três execuções e 50 eventos conferidos por leitura. Mesmas 54 tabelas, 53 sequências, arquivo privado e `.env` da instalação antes/depois; somente serviços fictícios parados. Propostas MEL-M13–16: recuperar conflitos do planejamento, explicar causas de autorização/janela, localizar diferenças entre revisões e orientar o aceite independente. [Relatório e evidências](docs/relatorios/v1.24.0-exploracao-mudancas-2026-12-15.md). VERSION, Release e Docker permanecem na v1.24.0; planejamento ainda próprio.

### 11/12/2026 — Atualização da v1.24.0 no Docker/Windows

Tag oficial instalada após o merge do PR #96. `.env` e volumes originais reutilizados; backup criado/verificado com a imagem v1.23.0, copiado localmente e imagem anterior preservada antes da reconstrução. Mesmas 54 tabelas, 53 sequências e um arquivo privado após atualização e novamente após 826 testes e 51 cenários aprovados. HTTP 200/versão 1.24.0 e serviços saudáveis ao término. [Relatório e resumo sanitizado](docs/relatorios/v1.24.0-windows-2026-12-11.md). Este registro documental reconfere fontes históricas, sem repetir a atualização.

### 11/12/2026 — Implementação da v1.24.0

MEL-M09–12 entregues conforme o plano integrado no PR #95: relatos opcionais visíveis e confirmação fiel, retomada acessível da ação, contexto de submissão/decisão e condição temporal na fila. Vinte e um testes novos, 826 testes PostgreSQL sem ignorados, 826 SQLite/Linux com 29 exclusivos PostgreSQL ignorados e 51 cenários Chromium por backend. Ensaio da v1.23.0 e cópia restaurada preservados integralmente; instalação habitual, `.env` e dados inalterados. [Relatório, fontes e limites](docs/relatorios/v1.24.0-2026-12-11.md) · [Capturas](docs/imagens/v1.24.0/README.md). Implementação integrada no PR #96, sem migração/configuração/dependência nova; a atualização Docker posterior tem [registro próprio](docs/relatorios/v1.24.0-windows-2026-12-11.md).

### 11/12/2026 — Planejamento da v1.24.0

Proposta para as quatro melhorias da exploração: relatos visíveis com confirmação fiel, retomada acessível do formulário, contexto das revisões/decisões e condição temporal na fila. O [plano](docs/planejamento-gestao-mudancas-v1.24.0.md) define 32 critérios de aceite, testes de domínio/HTTP/concorrência e MUD-19–22, com previsão de 22 cenários de mudanças/51 no conjunto. Preserva o contrato de dez colunas do CSV e as regras de autorização/independência. Sem migração/configuração/dependência esperada; exige ensaio isolado, backup anterior e comparação integral dos dados para a futura atualização. A exploração com evidências e seis capturas é incorporada ao PR. Na etapa do planejamento, código, Release e Docker continuavam na v1.23.0.

### 11/12/2026 — Exploração para planejar a v1.24.0

Seis mudanças fictícias percorridas com sete contas independentes em ambiente separado: Concluída, Revertida, Falhou e três Canceladas. Sete revisões, seis decisões e 47 eventos conferidos por leitura; instalação e dados relacionados preservados. Registradas quatro propostas MEL-M09–12: relato com confirmação fiel, posição/foco após preparar ou recusar, contexto das revisões na comparação e condição da janela na fila. Uma mensagem de sucesso foi reproduzida sem inclusão efetiva no histórico ao salvar relato inalterado. [Relatório, capturas e limites](docs/relatorios/v1.23.0-exploracao-mudancas-2026-12-11.md). VERSION permanece 1.23.0; planejamento e implementação terão entregas próprias.

### 11/12/2026 — Atualização da v1.23.0 no Docker/Windows

Atualização executada pelo assistente para a tag oficial, mantendo `.env`, volumes e dados. Backup criado/verificado com a imagem anterior antes da troca do código, com cópia local e imagem preservada. Mesmas 54 tabelas, 53 sequências e um arquivo privado após reconstrução e novamente após 805 testes e 47 cenários aprovados. HTTP 200/versão 1.23.0 confirmados. [Relatório e evidências](docs/relatorios/v1.23.0-windows-2026-12-11.md). Registro documental, sem repetir a atualização.

### 11/12/2026 — Implementação da v1.23.0

Entrega das quatro melhorias MEL-M05–08 do [plano](docs/planejamento-gestao-mudancas-v1.23.0.md). Condições de início compartilham as regras transacionais; Preparar ação preserva valores e versão sem gravar; encerramento distingue envio para validação, reversão e aceite; duas revisões podem ser comparadas com sigilo e tratamento de legados. Sem migração, dependência ou nova configuração. [Notas](docs/releases/v1.23.0.md) · [Testes, ensaio de preservação e limites](docs/relatorios/v1.23.0-2026-12-11.md). Esse registro funcional antecede a atualização Docker da v1.23.0 documentada acima.

### 11/12/2026 — Planejamento da v1.23.0

Proposta baseada na exploração do ciclo completo: prontidão para iniciar, campos/requisitos conforme a ação, marcos de encerramento claros e comparação autorizada entre revisões congeladas. O [plano](docs/planejamento-gestao-mudancas-v1.23.0.md) define 28 critérios, testes de domínio/HTTP/formulário/concorrência e MUD-15–18, com previsão de 47 cenários no conjunto. Preserva dados, independência e histórico, sem backfill ou migração esperada. No planejamento, código, Release e instalação permaneciam na v1.22.0; implementação e atualização tiveram entregas próprias.

### 10/12/2026 — Exploração do ciclo completo de Gestão de Mudanças

O assistente percorreu 18 pontos com sete contas fictícias em ambiente separado: planejamento, decisões independentes, passagem de executor, validação, reversão, falha, cancelamento, filtros e CSV. Cinco mudanças terminaram em estados finais, com seis revisões e 38 eventos conferidos por leitura do banco. Instalação original preservada: mesmas 54 tabelas, 53 sequências, um arquivo privado e `.env`. Quatro melhorias candidatas ao planejamento da v1.23.0: prontidão para iniciar, formulário orientado pela ação, marcos de encerramento claros e comparação entre revisões congeladas. [Relatório, evidências e limites](docs/relatorios/v1.22.0-exploracao-mudancas-2026-12-10.md). Registro de exploração; VERSION permanece 1.22.0.

### 10/12/2026 — Registro da atualização Docker/Windows da v1.22.0

Atualização executada pelo assistente em 07/12, com `.env` mantido, mesmos volumes e backup verificado antes da troca do código. Preservadas as 54 tabelas, 53 sequências e um arquivo privado após a atualização e novamente após as validações. Aprovados 774 testes PostgreSQL e 43 cenários Chromium, incluindo MUD-11–14 e recuperação isolada. HTTP 200/versão 1.22.0 confirmados ao término. [Relatório, hashes e limites](docs/relatorios/v1.22.0-windows-2026-12-07.md). Registro somente documental, sem repetir a atualização.

### v1.22.0 — Preparação e revisão de mudanças

Checklist agregado do planejamento salvo, com correções autorizadas e submissão revalidada no servidor. Carregamento de executores preserva formulário/motivo/versão e funciona sem JavaScript; só Salvar grava. Histórico identifica campos alterados sem reescrever eventos antigos. Quatro novos cenários MUD ampliam o conjunto a 43, com recuperação isolada preservada. Integrada no PR #90, publicada e instalada localmente em 07/12/2026, sem nova migração ou dependência. [Notas](docs/releases/v1.22.0.md) · [Validações da implementação](docs/relatorios/v1.22.0-2026-12-07.md) · [Atualização Windows](docs/relatorios/v1.22.0-windows-2026-12-07.md).

### 06/12/2026 — Planejamento da v1.22.0

Proposta baseada em MEL-M01–04 da exploração de Gestão de Mudanças: checklist de todas as pendências do plano salvo, carregamento de executores sem perder o formulário, orientação sobre aprovador independente e nomes dos campos alterados no histórico. O [plano](docs/planejamento-gestao-mudancas-v1.22.0.md) define limites, 20 critérios de aceite, proteção dos dados e quatro cenários Chromium novos propostos, levando o conjunto futuro a 43. Comparação completa de valores/revisões fica para uma evolução própria. Esta etapa é documental; código, Release e instalação continuam na v1.21.1.

### 06/12/2026 — v1.21.1 instalada e validada no Docker do operador

Atualização executada pelo operador e conferida pelo assistente nos arquivos locais e no portal. Backup anterior íntegro, `.env` original reutilizado e dados de 54 tabelas, 53 sequências e um arquivo privado preservados após a atualização e as validações. **749 testes PostgreSQL e 39 cenários Chromium aprovados**, incluindo cadastro/detalhe, fila e atribuição posterior do rascunho sem executor. HTTP 200 e versão 1.21.1 confirmados. [Registro, resumo JSON e limites](docs/relatorios/v1.21.1-windows-2026-12-06.md).

### v1.21.1 — Rascunho de mudança sem executor

O detalhe e a fila apresentam o planejamento mínimo sem tentar ler o nome de um responsável ausente. Atribuição posterior preservada e executor ainda exigido na submissão. Quatro testes de regressão e percurso Chromium ampliado para criação sem executor, detalhe, fila e atribuição posterior. Sem migração ou mudança dos dados existentes. Integrada no PR #87, publicada e instalada localmente em 06/12/2026. [Notas e atualização](docs/releases/v1.21.1.md) · [Validações da correção](docs/relatorios/v1.21.1-2026-12-04.md) · [Capturas](docs/imagens/v1.21.1/README.md) · [Atualização Windows](docs/relatorios/v1.21.1-windows-2026-12-06.md).

### 04/12/2026 — Exploração de Mudanças e melhorias para a próxima entrega

Exploração direta pela interface local com dados fictícios: 18 pontos observados, incluindo cadastro, validação de janela, vínculos, nota, filtros, CSV e cancelamento. **Falha prioritária:** salvar planejamento sem executor cria o registro, mas quebra a apresentação do detalhe e da fila. A atribuição de executor recuperou as telas; a MUD fictícia terminou Cancelada com histórico preservado. Aprovação/execução não foram exploradas por falta de outro aprovador elegível. Registradas propostas de checklist, preservação do preenchimento, orientação de aprovação e histórico legível. [Reprodução, prioridades e critérios propostos](docs/relatorios/v1.21.0-exploracao-mudancas-2026-12-04.md). A correção P1 é candidata à v1.21.1 antes do planejamento da v1.22.0; nenhuma implementação nesta revisão documental.

### 04/12/2026 — v1.21.0 instalada e validada no Docker do operador

Atualização da instalação local PostgreSQL com o `.env` existente e os mesmos volumes configurados. Backup anterior verificado; registros de 42 tabelas anteriores, 41 sequências e um arquivo privado preservados. As três tabelas de metadados Django recebem a migração e as permissões novas. **745 testes PostgreSQL em 205,74 s, zero falhas/erros/ignorados e 39 cenários Chromium aprovados**, com recuperação isolada e limpeza de seis bancos temporários. O assistente inspecionou os relatórios locais e confirmou HTTP 200 e versão 1.21.0 no portal. [Evidências, origem e limites](docs/relatorios/v1.21.0-windows-2026-12-04.md).

### v1.21.0 — Gestão de Mudanças

Planejamento gradual, aprovação independente por revisão, janela autorizada, execução, validação/reversão e histórico privado. Vínculos com PRBs e ativos preservam o atendimento e o inventário. Migração aditiva 0033 e dez cenários Chromium em um terceiro processo isolado. Integrada no [PR #84](https://github.com/sonmook/portal-chamados/pull/84) e [publicada em Releases](https://github.com/sonmook/portal-chamados/releases/tag/v1.21.0). [Guia](docs/gestao-mudancas.md) · [Validações da implementação](docs/relatorios/v1.21.0-2026-12-03.md) · [Atualização Windows](docs/relatorios/v1.21.0-windows-2026-12-04.md).

### 03/12/2026 — Planejamento de mudanças e exploração dos PRBs

Registro histórico da proposta da **v1.21.0 — Gestão de Mudanças**, com planos, impacto/risco, janela, aprovação independente por revisão, execução, validação e reversão. O [planejamento](docs/planejamento-gestao-mudancas.md) define permissões, vínculos com PRBs/ativos, 24 critérios de aceite e dez cenários de navegador propostos. Naquele momento, a funcionalidade ainda seria implementada e a versão do código era **1.20.0**.

A exploração direta do portal local conferiu **14 pontos do fluxo de PRBs**: cadastro, vínculos, investigação, recusa de resolução incompleta, aceite, reabertura e dois resultados preservados. O chamado relacionado manteve situação, ciclo e prazo. [Registro, origem e limites](docs/relatorios/v1.20.0-exploracao-prbs-2026-12-03.md). Essa exploração administrativa é distinta dos 693 testes/29 cenários anteriores; o backend e o commit do processo local não foram identificados independentemente.

### v1.20.0 — Problemas / PRBs

Investigação interna por equipe, contorno, causa confirmada e solução validada, com notas, múltiplos chamados/ativos e resultados preservados por ciclo. Cancelamento e reabertura próprios, controle de pendências, CSV administrativo e recuperação. Resolver um PRB preserva o atendimento e o SLA dos chamados relacionados. [Guia do módulo](docs/problemas-prb.md) · [Notas e atualização](docs/releases/v1.20.0.md). Integrada no [PR #81](https://github.com/sonmook/portal-chamados/pull/81) e [publicada em Releases](https://github.com/sonmook/portal-chamados/releases/tag/v1.20.0). **Windows confirmado em 02/12/2026:** 693 testes em 151,939 s, zero ignorados; 29 cenários Chromium, código 0 e cópia das evidências confirmada. [Registro local e limites](docs/relatorios/v1.20.0-windows-2026-12-02.md). Os 21 cenários anteriores são preservados e recebem oito cenários independentes de PRBs. **CI aprovada:** 693 testes PostgreSQL sem ignorados, 29 cenários Chromium por backend, 45 verificações visuais e os quatro downloads Excel sem erros Open XML. [Revisões, evidências e limites](docs/relatorios/v1.20.0-2026-12-02.md).

### v1.19.1 — Acesso e consulta do inventário

O painel Django preserva o sigilo do ativo para solicitantes com permissão de consulta e evita revelar o cadastro atual de um equipamento movido para outra equipe. Tabela do inventário com rolagem no celular, paginação ajustada, capturas reais e evidências organizadas. [Notas da correção](docs/releases/v1.19.1.md). Integrada no [PR #78](https://github.com/sonmook/portal-chamados/pull/78) e publicada. **Windows confirmado em 02/12/2026:** 650 testes em 126,278 s, nenhum ignorado; 21 cenários Chromium aprovados, código 0 e cópia das evidências confirmada. [Registro local e limites](docs/relatorios/v1.19.1-windows-2026-12-02.md).

### v1.19.0 — Inventário de ativos

Cadastro de equipamentos, locais e responsáveis, histórico de movimentações, consulta por equipe e vínculo aos chamados com referência preservada por ciclo. Busca, filtros e CSV administrativo. [Guia](docs/inventario-ativos.md) · [Notas e atualização](docs/releases/v1.19.0.md). [Evidências de validação](docs/relatorios/v1.19.0-2026-12-02.md) e [capturas reais](docs/imagens/v1.19.0/README.md). Integrado no [PR #77](https://github.com/sonmook/portal-chamados/pull/77) e [publicado em Releases](https://github.com/sonmook/portal-chamados/releases/tag/v1.19.0). A validação local da correção v1.19.1 está no [registro Windows](docs/relatorios/v1.19.1-windows-2026-12-02.md).

### v1.18.0 — Fechamento estruturado por ciclo

Novas conclusões registram sintoma, categoria de fechamento e diagnóstico, com indicação de causa confirmada e solução pública. O histórico preserva os dados de cada ciclo; o catálogo permite renomear/desativar categorias sem mudar resultados anteriores. Indicadores, CSV e Excel incorporam os dados técnicos com acesso administrativo. [Guia](docs/fechamento-estruturado.md) · [Notas e atualização](docs/releases/v1.18.0.md). **Validado na CI no [PR #75](https://github.com/sonmook/portal-chamados/pull/75):** 617 testes PostgreSQL sem ignorados, 15 cenários Chromium em cada backend e Excel sem erros Open XML. [Evidências](docs/relatorios/v1.18.0-2026-12-02.md) · [Capturas v1.18.0](docs/imagens/v1.18.0/README.md). **Windows do operador confirmado em 02/12/2026:** 617 testes em 105,126 s, nenhum ignorado; 15 cenários Chromium aprovados, código 0 e evidências copiadas para `artifacts/homologacao-postgresql/20261202-121633-511/`. O PR #75 está integrado e a [Release v1.18.0 está publicada](https://github.com/sonmook/portal-chamados/releases/tag/v1.18.0). [Registro local e limites](docs/relatorios/v1.18.0-2026-12-02.md).

### 02/12/2026 — Continuidade local e próxima entrega funcional

O operador confirmou testes somente no próprio computador por enquanto. O ambiente continua em `http://127.0.0.1:8001/`, com Docker/PostgreSQL e dados fictícios. Esse registro histórico antecede o fechamento estruturado, implementado na v1.18.0. O [plano original](docs/planejamento-fechamento-estruturado.md) foi preservado; o comportamento atual está no [guia de fechamento](docs/fechamento-estruturado.md). Hospedagem e entrada de outros testadores permanecem para uma etapa futura.

### 02/12/2026 — Chromium com PostgreSQL aprovado no Windows

O operador executou `-HomologarNavegador` no Docker Desktop e aprovou **os 15 cenários**, incluindo backup, recuperação e navegação na cópia restaurada. O contêiner terminou com **código 0**, e o inicializador confirmou a cópia para `artifacts/homologacao-postgresql/20261202-103248-159/`. O PR #72 está integrado à `main`. Os avisos de acesso negado são esperados nos testes de permissões. [Evidência local e limites](docs/relatorios/homologacao-postgresql-windows-2026-12-02.md). A confirmação posterior de uso individual/local e a próxima entrega estão no [planejamento](docs/progresso.md#próxima-etapa).

### 01/12/2026 — Homologação funcional no Chromium com PostgreSQL

O inicializador oferece `-HomologarNavegador`: os 15 cenários do atendimento usam bancos PostgreSQL temporários próprios, incluindo backup e navegação na cópia recuperada. A imagem opcional instala Chromium dentro do Docker e copia capturas, JSON, CSV e Excel para uma pasta nova por execução. [Execução, isolamento e limites](docs/homologacao-postgresql.md). **CI aprovada no [PR #72](https://github.com/sonmook/portal-chamados/pull/72):** 593 testes Django sem ignorados, 15 cenários Chromium com recuperação e os dois Excel sem erros Open XML. Entrega integrada; a [execução Windows foi confirmada em 02/12/2026](docs/relatorios/homologacao-postgresql-windows-2026-12-02.md). [Relatório permanente](docs/relatorios/homologacao-postgresql-2026-12-01.md).

### 01/12/2026 — Regressão Django completa com PostgreSQL

O inicializador oferece `-ValidarCompleto` para executar toda a suíte Django com PostgreSQL como banco padrão, incluindo migração fictícia e recuperação. Um relatório identifica revisão, contagens, falhas e casos ignorados; o runner recusa outros perfis/bancos e filtros de testes. O escopo é regressão Django; navegação Chromium e preparação operacional continuam etapas próprias. [Execução e limites](docs/postgresql-testes.md#regressão-django-completa).

**CI aprovada:** 588 testes, nenhum ignorado, com migração e recuperação incluídas. [Relatório permanente](docs/relatorios/regressao-postgresql-2026-12-01.md) · [Entrega integrada no PR #70](https://github.com/sonmook/portal-chamados/pull/70).

**Windows do operador confirmado:** a saída compartilhada de `-ValidarCompleto` aprovou **588 testes em 113,357 s, nenhum ignorado**, com remoção de `test_nexaltri_test` e cópia do relatório para `artifacts/postgresql-completo/relatorio.json`. Essa evidência local complementa a CI; o JSON não foi anexado para inspeção separada.

### 01/12/2026 — Documentação organizada por finalidade

README reorganizado como entrada do projeto, com índice de guias, arquitetura, configuração, desenvolvimento, atualização e contribuição. Os destaques antigos e a tabela de versões foram preservados em [histórico de atualizações](docs/historico-atualizacoes.md) e [notas por versão](docs/releases/README.md). [Escopo da revisão](docs/relatorios/revisao-documentacao-2026-12-01.md).

### 01/12/2026 — PostgreSQL e recuperação aprovados no Windows

Os PRs #65, #67 e #68 integraram o ambiente de testes PostgreSQL, o ensaio SQLite → PostgreSQL com dados fictícios, o backup com anexos e a correção de CRLF após clone no Windows. O operador confirmou aplicação/banco Healthy e **7 testes de recuperação aprovados em 7,122 s**. A CI conferiu **223 registros e 4 arquivos** na migração e **34 tabelas e 4 arquivos** na recuperação. [Progresso](docs/progresso.md) · [Evidências](docs/relatorios/recuperacao-postgresql-2026-12-01.md).

### v1.17.3 — Responsável pelo atendimento

O detalhe identifica o técnico responsável e orienta a resposta conforme o acesso do usuário. A versão corrige o aviso de bloqueio encontrado na homologação anterior, com validação de solicitante, técnico e administrador. [Notas da v1.17.3](docs/releases/v1.17.3.md).

## Próxima evolução

Revisar a implementação da v1.22.0 conforme o [plano aprovado no PR #89](docs/planejamento-gestao-mudancas-v1.22.0.md), com seus testes e resultados identificados. Após merge/publicação, preparar atualização própria da instalação com backup e comparação dos dados. A Release e a instalação confirmadas continuam na v1.21.1; preparação operacional e entrada de outros testadores permanecem futuras.

## Funcionalidades

- [Inventário de ativos](docs/inventario-ativos.md): equipamentos, locais, responsáveis, movimentações e vínculos com chamados.

| Módulo | Recursos e documentação |
| --- | --- |
| Gestão de Mudanças | [Planos, revisão e aprovação independente, janela, execução, validação e reversão](docs/gestao-mudancas.md) |
| Problemas / PRBs | [Investigação interna, causa, contorno, vínculos e resultados por ciclo](docs/problemas-prb.md) |
| Chamados | Abertura com anexo, busca, filtros, prioridades, responsável, conversas e [fechamento estruturado por ciclo](docs/fechamento-estruturado.md) |
| Fila de atendimento | [Minha fila](docs/minha-fila.md), [resumo operacional](docs/resumo-operacional.md), [colunas personalizáveis](docs/ordem-colunas.md) e [respostas prontas](docs/respostas-prontas.md) |
| Equipes | Integrantes, coordenadores, triagem, encaminhamento por categoria e transferência auditada; [regras](docs/equipes-encaminhamento.md) |
| Ciclos | [Espera por solicitante/fornecedor](docs/estados-espera.md) e [reabertura com histórico](docs/reabertura-chamados.md) |
| SLA | [Calendário](docs/calendario-sla.md), prioridades e [alertas](docs/alertas-sla.md); espera não pausa o prazo |
| Colaboração | [Notas e anexos internos](docs/notas-internas.md) e [notificações](docs/notificacoes.md) conforme o acesso atual |
| Indicadores | Dashboard e [relatório administrativo](docs/indicadores-administracao.md), com CSV e [Excel formatado](docs/relatorio-excel.md) |
| Pessoas | [Perfil com foto](docs/perfis.md), [conquistas](docs/conquistas.md) e [administração](docs/administracao.md) |
| Controle e recuperação | [Acesso e auditoria](docs/acesso-auditoria.md), backup SQLite e [backup PostgreSQL de testes](docs/backup-postgresql.md) |

## Prévia da v1.20.0

Fila real de Problemas/PRBs, capturada no Chromium/PostgreSQL com dados fictícios. [Galeria, captura no celular e origem](docs/imagens/v1.20.0/README.md).

![Fila de Problemas/PRBs — v1.20.0](docs/imagens/v1.20.0/fila-problemas-desktop.png)

## Prévia da v1.18.0

Formulário real de fechamento, com dados fictícios, capturado no Chromium/PostgreSQL da CI. [Galeria da versão e origem](docs/imagens/v1.18.0/README.md).

![Fechamento estruturado de chamado — v1.18.0](docs/imagens/v1.18.0/fechamento-desktop.png)

## Prévias anteriores do portal

As capturas usam dados fictícios. As telas abaixo pertencem à **v1.15.0**; a prévia Excel pertence à **v1.17.0**. Elas documentam essas revisões e não são novas capturas da v1.17.3. Todas as imagens anteriores permanecem na [evolução visual](docs/evolucao-visual.md).

![Fila de chamados com filtros e SLA — v1.15.0](docs/imagens/v1.15.0/chamados-1440.png)

![Detalhe do atendimento e conversa — v1.15.0](docs/imagens/v1.15.0/detalhe-1440.png)

![Resumo Excel com identidade Nexaltri — v1.17.0](docs/imagens/v1.17.0/relatorio-excel-resumo.png)

## Iniciar no Windows com PostgreSQL

Pré-requisitos: Git e Docker Desktop aberto, com WSL 2 e contêineres Linux. Esse caminho instala as dependências dentro do contêiner; não exige PostgreSQL ou Python instalados no Windows.

No PowerShell, na pasta onde deseja guardar o projeto, execute **um comando por vez e pare se houver erro**:

```powershell
git clone --branch main https://github.com/sonmook/portal-chamados.git nexaltri-git
cd .\nexaltri-git
```

Se já usava outro checkout ou ZIP do ambiente de testes, siga [a troca de pasta](docs/atualizacao.md#trocar-um-zip-por-um-clone) antes de iniciar. É necessário preservar `deploy/postgres-teste/.env` para reutilizar os volumes existentes.

Em uma instalação nova:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar-postgres-teste.ps1
```

Abra **http://127.0.0.1:8001/**. Para criar o administrador de teste:

```powershell
docker compose --env-file deploy/postgres-teste/.env -f deploy/postgres-teste/compose.yml exec app python manage.py createsuperuser
```

Contas e chamados fictícios podem ser acrescentados com o comando [criar_dados_demo](docs/dados-demonstracao.md), usando o mesmo prefixo `docker compose ... exec app python`. O login local funciona sem configurar Google.

Para validar a recuperação automatizada:

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar-postgres-teste.ps1 -ValidarBackup
```

O [guia PostgreSQL](docs/postgresql-testes.md) também explica `-Validar`, `-EnsaiarMigracao`, `-Parar`, dados persistentes e diagnóstico. O perfil de testes não envia e-mails reais nem inicia um serviço contínuo de alertas de SLA.

## Desenvolvimento com Python

Use **Python 3.12**, conforme [.python-version](.python-version). O ambiente de desenvolvimento usa SQLite e dependências fixadas com hashes. O passo a passo para Windows, Linux/macOS, criação de conta e execução dos alertas está em [desenvolvimento local](docs/desenvolvimento.md).

No Windows, depois de preparar a `.venv`, inicie portal e alertas juntos com:

```powershell
.\iniciar-portal.cmd
```

Esse inicializador usa a porta 8000 e verifica dependências/migrações. O [guia Windows](docs/inicializacao-windows.md) explica os erros e parâmetros disponíveis.

## Validação

| Finalidade | Execução |
| --- | --- |
| Metadados, dependências, checks, migrações e suíte Django | `python scripts/validar_atualizacao.py`, com o Python da venv |
| Ambiente PostgreSQL e reabertura | Inicializador PostgreSQL com `-Validar` |
| Toda a suíte Django com PostgreSQL | Inicializador PostgreSQL com `-ValidarCompleto`; relatório de falhas/ignorados |
| Ensaio SQLite → PostgreSQL | Inicializador PostgreSQL com `-EnsaiarMigracao` |
| Backup/recuperação PostgreSQL | Inicializador PostgreSQL com `-ValidarBackup` |
| 29 cenários Chromium com PostgreSQL e recuperação (21 de atendimento/inventário + 8 PRBs) | Inicializador PostgreSQL com `-HomologarNavegador`; [guia](docs/homologacao-postgresql.md) |
| Interface e fluxo no navegador | [Auditoria visual](docs/auditoria-visual.md) e [homologação funcional](docs/homologacao-funcional.md) |
| Docker/HTTPS, e-mail e operação | [Homologação](docs/homologacao.md) e [evidências permanentes](docs/relatorios/README.md) |

O workflow [Validação](.github/workflows/ci.yml) confere Linux, Windows, dependências, homologação, interface e Excel. O workflow [PostgreSQL de testes](.github/workflows/postgres-test.yml) executa os cenários do novo banco nas alterações relevantes ou por acionamento manual. Confira o backend e o commit de cada relatório: o workflow principal usa SQLite no navegador; o de PostgreSQL acrescenta o mesmo roteiro no novo banco e valida os dois downloads Excel. OAuth real, SMTP externo e capacidade de produção exigem validação da instalação.

## Arquitetura e configuração

Django renderiza as páginas e centraliza autenticação, autorização e persistência. O frontend usa templates, Bootstrap e Chart.js; Gunicorn/Caddy fazem parte da preparação de homologação. [Arquitetura e estrutura de diretórios](docs/arquitetura.md) · [Perfis e variáveis](docs/configuracao.md).

Anexos e fotos são privados e passam por autorização. Cadastros de usuários são administrados; o cadastro público está fechado. O projeto possui trilha de auditoria de negócio e proteção de formulários concorrentes, com limites descritos em [acesso e auditoria](docs/acesso-auditoria.md). MFA ainda não está implementado.

## Histórico e evolução

- [CHANGELOG completo](CHANGELOG.md): mudanças técnicas e funcionais.
- [27 versões com notas, v1.1.0 a v1.21.1](docs/releases/README.md): resumos e notas de atualização.
- [Destaques históricos](docs/historico-atualizacoes.md): conteúdo anterior de atualizações do README.
- [Progresso](docs/progresso.md): entregas implementadas, validadas e pendentes.
- [Guia de contribuição](CONTRIBUTING.md) e [versionamento](docs/versionamento.md): fluxo das próximas entregas.

Inventário está disponível desde a v1.19.0. Problemas/PRBs da v1.20.0 estão integrados, publicados e com validação automatizada no Windows e exploração local registradas. Gestão de Mudanças v1.21.0 foi integrada no [PR #84](https://github.com/sonmook/portal-chamados/pull/84), publicada e instalada no Windows/Docker Desktop do operador, com [guia](docs/gestao-mudancas.md), [capturas](docs/imagens/v1.21.0/README.md), [validações da implementação](docs/relatorios/v1.21.0-2026-12-03.md) e [registro da atualização com dados preservados](docs/relatorios/v1.21.0-windows-2026-12-04.md). A definição de uma licença de distribuição e de um canal privado para relatos de segurança permanece pendente de decisão do mantenedor.
