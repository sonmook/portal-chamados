# Histórico de atualizações

## Documentação — v1.26.0 no Docker/Windows (02/01/2027)

- Publicação integrada no PR #102 instalada com `.env`/volumes existentes e backup criado/verificado pela imagem v1.25.0 antes do checkout/rebuild; imagem anterior e cópia local mantidas.
- Igualdade integral de 54 tabelas/53 sequências/um arquivo após atualização e testes; **911 testes PostgreSQL sem ignorados e 59 cenários Chromium**, recuperação isolada e seis bancos temporários removidos. [Evidências e limites](docs/relatorios/v1.26.0-windows-2027-01-02.md).
- Auditoria real do Pillow **bloqueada** após expirar a exceção em 02/01/2027 00h UTC; alerta explícito, política/prazo mantidos. Documentação não altera dependências, guardas, VERSION ou instalação.

## v1.26.0 — Navegação e recuperação em Gestão de Mudanças (26/12/2026)

- MEL-M17–20: destino autorizado após transferência, parecer e retorno explícito do plano reprovado, filtro temporal na fila/CSV e resumo dos valores enviados no conflito.
- MUD-27–30, indicadores estritamente booleanos `navegacao_planejamento`, testes de permissões, CSV, consultas e concorrência; 911 testes PostgreSQL sem ignorados, 911 Linux/SQLite com 37 exclusivos PostgreSQL ignorados e 59 cenários por backend. [Relatório e 36 critérios](docs/relatorios/v1.26.0-2026-12-26.md).
- Sem migração, dependência ou configuração nova. `.env` e instalação atual preservados. [Notas](docs/releases/v1.26.0.md).

## Manutenção — exceção temporária controlada do Pillow no PR #101 (26/12/2026)

- Ativação explicitamente autorizada para Pillow 13.0.0 / CVE-2026-137940, com alias GHSA-rr9w-vmjp-9cg9; alerta preservado no relatório, sem declarar dependência corrigida.
- Auditoria completa com hashes e política datada, válida no máximo até 02/01/2027 00:00 UTC; publicação da correção, novo alerta, alteração de dependências/fontes, erro ou consulta inconclusiva bloqueiam a exceção.
- 27 testes de condições de segurança aprovados na preparação; auditoria real da ativação e checks da revisão têm registros próprios no PR. [Triagem e limites](docs/relatorios/triagem-pillow-pr101-2026-12-26.md).
- Manutenção na CI/ferramentas, sem implementação da v1.26.0, troca do Pillow/lockfiles, migração ou atualização Docker. `.env` atual mantido; registros anteriores conservam sua data/revisão.


## Planejamento — navegação e recuperação em Mudanças v1.26.0 (26/12/2026)

- MEL-M17–20: confirmar transferência que retira acesso, orientar retomada após reprovação, filtrar fila/CSV pela condição temporal e destacar diferenças no rascunho em conflito.
- [Plano](docs/planejamento-gestao-mudancas-v1.26.0.md) com 36 critérios, testes de domínio/HTTP/CSV/consultas/acessibilidade/concorrência e MUD-27–30 previstos; projeção futura de 30 MUD/59 globais. Não são funcionalidades ou testes já executados.
- Incorpora a [exploração da v1.25.0](docs/relatorios/v1.25.0-exploracao-mudancas-2026-12-26.md): sete contas fictícias independentes, seis finais, sete revisões, seis decisões e 48 eventos; oito capturas, 17 fontes locais e 19 arquivos da imagem conferidos. Achado de retorno 404 após transferência bem-sucedida registrado, com regras de acesso preservadas.
- A revisão original do planejamento foi somente documental, com VERSION 1.25.0 e instalação preservados. A manutenção posterior da auditoria está registrada acima e não faz parte de suas contagens históricas. Implementação da v1.26.0, publicação e atualização Docker terão registros próprios.


## Documentação — atualização Docker/Windows da v1.25.0 (19/12/2026)

- Instalada a tag oficial, com `.env`/volumes reutilizados e backup criado/verificado pela imagem v1.24.0 antes da troca do código. Cópia local e imagem anterior preservadas.
- Mesmas 54 tabelas/53 sequências/um arquivo após atualização e testes; 855 testes PostgreSQL sem ignorados, 55 cenários Chromium, recuperação isolada, seis bancos temporários removidos e HTTP 200/versão 1.25.0. [Registro e evidências](docs/relatorios/v1.25.0-windows-2026-12-19.md).
- Documentação em checkout separado, sem nova implementação, atualização ou mudança de VERSION/notas publicadas.


## v1.25.0 — Conflitos, diagnósticos e leitura de mudanças (16/12/2026)

- MEL-M13–16 implementadas conforme o plano integrado no PR #98: resumo acessível e versão salva no conflito, diagnóstico causal da autorização, recorte das comparações e orientação de aceite independente.
- MUD-23–26 e indicadores `orientacao_consulta` consumidos no orquestrador e CI; regressões de domínio, HTTP, consultas e concorrência. 855 testes PostgreSQL sem ignorados, 855 SQLite/Linux com 34 exclusivos PostgreSQL ignorados e 55 cenários Chromium por backend. [Relatório, critérios, preservação e limites](docs/relatorios/v1.25.0-2026-12-16.md) · [Notas](docs/releases/v1.25.0.md).
- Sem migração, dependência ou configuração nova; instalação, `.env` e volumes existentes preservados em ambiente separado. A manutenção Django 6.0.11 do PR #98 continua aplicada.


## Manutenção — correção da auditoria do PR #98 (15/12/2026)

- Django 6.0.9 → 6.0.11 e hashes regenerados; piso seguro na série 6.0, com demais dependências e complemento PostgreSQL preservados. Corrige o bloqueio de nove vulnerabilidades conhecidas sem desativar a auditoria.
- Instalação com hashes, auditoria sem vulnerabilidades conhecidas e regressão Linux/SQLite aprovadas. [Comandos, evidências, contagens e limites locais Windows](docs/relatorios/correcao-dependencias-pr98-2026-12-15.md); checks da revisão final registrados no PR.
- Preparação técnica junto ao planejamento, sem implementação da v1.25.0, mudança de VERSION/Release ou atualização da instalação Docker. `.env`, checkout instalado e volumes preservados.

## Planejamento — conflitos, diagnósticos e leitura de mudanças v1.25.0 (15/12/2026)

- MEL-M13/M14 (P2) planejam recuperação orientada de conflito no planejamento e diagnóstico causal de autorização/janela; MEL-M15/M16 (P3) planejam recorte das diferenças e orientação de aceite independente.
- [Plano](docs/planejamento-gestao-mudancas-v1.25.0.md) com 32 critérios de aceite, testes de domínio/HTTP/formulários/acessibilidade/concorrência e MUD-23–26 previstos. Projeção de 26 MUD/55 cenários; funcionalidades e testes futuros ainda não executados.
- PR incorpora a exploração da v1.24.0 com relatório e JSON sanitizado; README, progresso, guias e índices alinhados. Preserva VERSION 1.24.0, código funcional de mudanças, notas publicadas, `.env`, volumes e dados existentes. O PR também inclui a manutenção do Django descrita acima. Filtro temporal da fila e replanejamento por atalho ficam fora do escopo.

## Documentação — exploração da v1.24.0 e propostas para a v1.25.0 (15/12/2026)

- Fluxo completo com sete contas fictícias em ambiente separado: seis finais, oito revisões, seis decisões, três execuções e 50 eventos conferidos; decisões/aceites independentes e relacionados preservados.
- MEL-M13–16 propõem recuperação orientada de conflitos, diagnóstico específico de autorização/janela, localização das diferenças e orientação de aceite impedido. Prioridades P2/P3 sugeridas; planejamento e implementação terão etapas próprias.
- [Relatório e resumo sanitizado](docs/relatorios/v1.24.0-exploracao-mudancas-2026-12-15.md), com 15 fontes locais e 18 arquivos de código conferidos. Instalação original: 54 tabelas, 53 sequências, arquivo privado e `.env` iguais antes/depois; serviços fictícios parados mantendo seus volumes. Suítes de 826 testes/51 cenários não repetidas; VERSION, código e notas publicadas preservados.

## Documentação — atualização Docker/Windows da v1.24.0 (11/12/2026)

- Atualização da v1.23.0 para a tag oficial v1.24.0 após o merge do PR #96, com `.env` e volumes originais reutilizados. Backup criado/verificado com a imagem anterior antes da troca do código, com cópia local e imagem preservada.
- Mesmas 54 tabelas, 53 sequências e um arquivo privado após reconstrução e após validações. Aprovados 826 testes PostgreSQL sem ignorados e 51 cenários Chromium, com MUD-19–22, recuperação isolada e seis bancos temporários removidos.
- [Relatório](docs/relatorios/v1.24.0-windows-2026-12-11.md) e JSON sanitizado com hashes de 16 fontes; README, progresso, guias e índices alinhados à versão publicada/instalada. Conferência documental sem repetir a atualização; código, VERSION, notas publicadas e registros anteriores preservados.

## v1.24.0 — relatos, navegação, revisões e janela (11/12/2026)

- Salvar relato apresenta os cinco relatos opcionais e informa se houve gravação efetiva, sem criar evento/versão quando nada mudou. Resultado decidido pelo serviço sob os bloqueios e verificações existentes; retorno anterior dos chamadores preservado.
- Preparação e recusas retomam a ação com âncora, resumo navegável de erros e foco progressivo; preenchimento e conflito 409 preservados, com alternativa sem JavaScript.
- Comparação apresenta submissão, situação da revisão e decisão preservada separadamente; identidades atuais explicitadas, ausência de metadados tratada e singular/plural corrigido, sem reconstruir snapshots.
- Fila apresenta condição temporal das linhas Aprovadas, com instante único do servidor e classificação compartilhada com o detalhe, sem N+1 ou promessa de prontidão. CSV mantém seus filtros e dez colunas.
- MUD-19–22 e indicadores consumidos pelo orquestrador levam o conjunto a 22 mudanças/51 cenários; testes de domínio/HTTP/concorrência e preservação. Sem migração/dependência/configuração nova. [Validações e limites](docs/relatorios/v1.24.0-2026-12-11.md). Implementação integrada no PR #96 e publicada; a [atualização Docker posterior](docs/relatorios/v1.24.0-windows-2026-12-11.md) tem registro próprio.

## Planejamento — relatos, navegação, revisões e janela v1.24.0 (11/12/2026)

- Proposta MEL-M09–12: campos opcionais visíveis e confirmação conforme a gravação efetiva; posição/foco após preparar/recusar; contexto de submissão/decisão sem reconstruir nomes históricos; janela futura/aberta/encerrada na fila sem confundir com prontidão.
- [Plano](docs/planejamento-gestao-mudancas-v1.24.0.md) com 32 critérios, testes de domínio/HTTP/formulário/acessibilidade/concorrência e MUD-19–22 previstos. Previsão de 22 MUD/51 no conjunto; testes futuros ainda não executados. CSV mantém dez colunas e não ganha filtro temporal nesta entrega.
- Sem migração/dependência/configuração esperadas; preservação integral em ensaio fictício e futura atualização própria, com `.env`/volumes mantidos, backup verificado com imagem anterior antes da troca de código e comparação de tabelas/metadados/sequências/arquivos após atualização/testes.
- PR documental inclui a exploração de origem, JSON sanitizado e seis capturas reais; README, guia, progresso e índices atualizados. VERSION 1.23.0, código, notas publicadas, Docker e dados existentes preservados.

## Documentação — exploração da v1.23.0 e propostas para a v1.24.0 (11/12/2026)

- Sete contas fictícias independentes em ambiente separado; seis mudanças finais, sete revisões, seis decisões, três execuções e 47 eventos conferidos. Aprovação/aceites independentes, passagem, reversão/falha, cancelamento, conflito entre abas, sigilo após transferência e CSV observados.
- Reproduzida confirmação de histórico ao salvar relato sem alteração, sem evento/versão novos; outras propostas tratam de retomada do formulário, contexto das revisões e leitura da janela na fila.
- [Relatório, evidências e limites](docs/relatorios/v1.23.0-exploracao-mudancas-2026-12-11.md), com seis capturas reais. Instalação original manteve 54 tabelas, 53 sequências, arquivo privado e `.env`; somente serviços fictícios foram parados. Suítes anteriores de 805 testes/47 cenários não repetidas pela exploração.

## Documentação — atualização Docker/Windows da v1.23.0 (11/12/2026)

- Atualização da tag oficial executada pelo assistente, reutilizando o `.env` sem regravação e os mesmos volumes. Backup criado/verificado com a imagem anterior antes da troca do código; cópia local e imagem anterior preservadas.
- Igualdade das 54 tabelas, 53 sequências e um arquivo privado após reconstrução e após os testes, incluindo metadados Django. Aprovados 805 testes PostgreSQL sem ignorados e 47 cenários Chromium, com 18 MUD e seis bancos temporários removidos.
- [Relatório](docs/relatorios/v1.23.0-windows-2026-12-11.md) e JSON sanitizado com hashes de 13 fontes; índices, README, progresso e guia alinhados à versão publicada/instalada. Registro documental sem repetir a atualização; código, VERSION, notas publicadas, Docker, configuração e dados preservados.

## v1.23.0 — execução, encerramento e comparação de mudanças (11/12/2026)

- Condições para iniciar com versão, horário São Paulo, janela e pendências; consulta e transação compartilham regras, com revalidação após bloqueios.
- Preparar ação e Registrar ação são intenções explícitas. Preparação conserva todos os valores e a versão sem gravar; campos principais e pendências agregadas seguem os requisitos atuais de cada ação.
- Resumo apresenta resultado, encerramento e finalizador independente, distinguindo envio para validação e início de reversão, sem preencher datas antigas.
- Comparação autorizada de revisões congeladas, incluindo revisões antigas, mesma revisão e ordem inversa; campos permitidos, legados, escape e referências com acesso atual, sem gravação ou reconstrução de nomes.
- Testes de domínio, HTTP, formulários, concorrência e orquestrador; MUD-15–18 ampliam a homologação a 18 MUD/47 no conjunto. Sem migração/dependência/configuração nova. [Validações da implementação](docs/relatorios/v1.23.0-2026-12-11.md); a [atualização Docker posterior](docs/relatorios/v1.23.0-windows-2026-12-11.md) tem registro próprio.

## Planejamento — execução, encerramento e comparação de mudanças v1.23.0 (11/12/2026)

- Proposta inclui MEL-M05–08: condições para iniciar com horário do servidor e revalidação transacional; preparar/registrar ação sem perder valores/versão e sem novas exigências de negócio; marcos finais por leitura; comparação autorizada de dois snapshots existentes.
- Vinte e oito critérios de aceite, matriz dos requisitos atuais e testes de domínio, HTTP, formulários, concorrência e legados. MUD-15–18 propostos levam a previsão a 18 cenários MUD/47 no conjunto, mantendo os 43 existentes e recuperação isolada; resultados anteriores não são atribuídos à versão planejada.
- Plano exige igualdade dos dados anteriores em ensaio isolado e futura atualização: `.env`/volumes mantidos, backup verificado com imagem anterior antes da troca do código e comparações após atualização/testes. Sem migração, dependência ou mudança de armazenamento esperadas; nenhum backfill de datas/histórico.
- [Planejamento](docs/planejamento-gestao-mudancas-v1.23.0.md) e relatório/JSON sanitizado da exploração incorporados; README, progresso, guia e índices alinhados. Revisão apenas documental em checkout separado, baseada no PR #91 ainda aberto na consulta; VERSION 1.22.0, notas publicadas, Docker e dados da instalação preservados.

## Documentação — exploração completa de Mudanças e propostas para a v1.23.0 (10/12/2026)

- Sete contas fictícias em projeto Docker separado, sem importar dados do operador. Interface percorrida em 18 pontos; cinco mudanças finais, seis revisões/decisões, três execuções e 38 eventos conferidos.
- Aprovação e aceite independentes, passagem com participantes preservados, reprovação/nova revisão/invalidação, ciência de irreversibilidade, recusas de campos incompletos, isolamento de equipe/solicitante, filtros e CSV verificados. Mesmas 54 tabelas, 53 sequências, um arquivo privado e `.env` da instalação original.
- Propostas MEL-M05–08: prontidão para iniciar, orientação de campos por ação, encerramento/marcos coerentes e comparação autorizada de revisões congeladas. Prioridades sugeridas P2/P3; planejamento da v1.23.0 ainda próprio, sem implementação.
- [Relatório e resumo sanitizado](docs/relatorios/v1.22.0-exploracao-mudancas-2026-12-10.md), com hashes de oito fontes. Apenas documentação, preservando código, VERSION 1.22.0, notas publicadas e evidências anteriores. Suítes completas de 774 testes/43 cenários não repetidas nem atribuídas à exploração.

## Documentação — atualização Docker/Windows da v1.22.0 (10/12/2026)

- Registrados o merge do PR #90, a publicação e a atualização local executada pelo assistente em 07/12/2026, no commit `6100a2f378b0b2fbf9acc232d2529b9d312d3945`.
- `.env` existente mantido e conferido por hash; mesmos volumes, backup da v1.21.1 verificado/copiado antes da troca de código e imagem anterior preservada. Mesmas 54 tabelas, 53 sequências e um arquivo privado após atualização e testes, incluindo metadados Django.
- PostgreSQL: 774 testes em 222,445 s no relatório, zero falhas/erros/ignorados. Chromium: 43 cenários aprovados (21 + 8 + 14), três indicadores do rascunho e quatro de preparação/revisão, recuperação isolada e seis bancos temporários removidos. HTTP 200/versão 1.22.0 ao término da atualização.
- [Relatório permanente e resumo sanitizado](docs/relatorios/v1.22.0-windows-2026-12-07.md), com hashes de 12 fontes locais. README, progresso, guias, plano e índices alinhados; apenas documentação, sem alterar VERSION, notas publicadas, evidências anteriores, configuração ou dados. A transcrição contém marcos do atualizador, sem saída completa dos processos filhos; resultados conferidos nos JSONs.

## v1.22.0 — Preparação e revisão de mudanças

- Avaliação de prontidão reúne pendências do plano salvo, janela, equipe, executor, referências e aprovador independente, com versão/horário e correções autorizadas. A submissão reutiliza as regras sob transação e bloqueios, recusando POST direto ou diagnóstico antigo sem efeitos parciais.
- Carregar executores usa intenção POST separada de Salvar, com CSRF, preservação dos textos/datas/motivo e da versão recebida. Funciona sem JavaScript, conserva executor elegível e limpa somente seleção incompatível; equipes alheias não expõem candidatos.
- Histórico apresenta rótulos dos campos marcados em “Plano atualizado”, sem chaves internas, valores antigos inventados ou regravação dos eventos. Legados, dados desconhecidos, paginação e edição sem mudança são cobertos.
- Seletor exige escolher uma ação explicitamente, evitando que o navegador selecione cancelamento quando a submissão está indisponível; recusa sem efeitos e seleção vazia cobertas em HTTP e Chromium.
- Testes de domínio/HTTP/formulário e duas verificações PostgreSQL entre conexões acrescentados; MUD-11–14 cobrem checklist, preenchimento, independência e histórico. Conjunto Chromium passa a 43 cenários, mantendo os dez MUD anteriores, demais módulos e recuperação isolada.
- Roteiro fecha conexões também no contexto Playwright e na thread do servidor, permitindo remover os bancos SQLite temporários no Windows. Sem migração, dependência ou alteração de dados/configuração da instalação. [Validações, origem e limites](docs/relatorios/v1.22.0-2026-12-07.md).

## Planejamento — preparação e revisão de mudanças v1.22.0 (06/12/2026)

- Confirmado o merge do PR #88. Proposta baseada em MEL-M01–04: checklist agregado do plano salvo, troca de equipe/carregamento de executores sem perder valores, elegibilidade independente explicada junto à submissão e nomes dos campos alterados no histórico.
- Plano define avaliação compartilhada com revalidação transacional, carregamento por POST sem gravação e com suporte sem JavaScript, versão preservada, autorização atual e uso dos marcadores históricos existentes. Comparação completa antes/depois, novo armazenamento de rascunhos e mudanças nas regras de aprovação ficam fora do escopo.
- Vinte critérios de aceite e quatro novos cenários MUD propostos: previsão de 14 MUD/43 no conjunto, mantendo os cenários atuais e a recuperação. As contagens 749/39 da v1.21.1 continuam como evidência anterior, sem atribuição à versão planejada.
- Novo `docs/planejamento-gestao-mudancas-v1.22.0.md`; README, progresso, índice e guia apontam para a proposta. Revisão apenas documental; VERSION/Release/instalação permanecem na v1.21.1, sem alteração de código, modelos, migrações, configuração ou dados.

## Documentação — atualização Docker/Windows da v1.21.1 (06/12/2026)

- Registrados o merge do PR #87, a Release v1.21.1 e a instalação local do commit `9e8dd46f6daf5eebe79e151cd310ded479ba7fb3`, executada pelo operador no Windows e conferida pelo assistente nos arquivos locais e no portal.
- `.env` original reutilizado, volumes existentes confirmados e backup da v1.21.0 criado/verificado antes da reconstrução, com cópia local íntegra. Mesmas 54 tabelas, incluindo metadados Django, 53 sequências e um arquivo privado preservados após a atualização e novamente após os testes, sem migração nova.
- PostgreSQL: 749 testes em 203,511 s no relatório, zero falhas/erros/ignorados. Chromium: 39 cenários aprovados, três indicadores do rascunho sem executor confirmados, recuperação isolada e seis bancos temporários removidos. Portal com HTTP 200 e versão 1.21.1.
- Relatório permanente e resumo sanitizado com hashes de origem em `docs/relatorios/v1.21.1-windows-2026-12-06.md`. README, progresso, guias e índices alinhados; revisão somente documental, mantendo VERSION 1.21.1, notas publicadas e evidências históricas.

## v1.21.1 — Rascunho de mudança sem executor

- Detalhe e fila verificam a existência do responsável antes de acessar nome/username. O planejamento mínimo abre com “A definir”/“Sem executor”, mantendo a atribuição opcional no rascunho e obrigatória na submissão.
- Quatro testes de regressão: criação e redirecionamento, fila mista sem gravações de dados/eventos, nome completo/username e recusa de submissão sem executor. Detalhe/fila cobertos com DEBUG ligado/desligado e com técnico/administrador.
- Validação funcional da revisão `093ad54`: sete checks aprovados; 749 testes PostgreSQL sem ignorados, 39 cenários por backend, recuperação e capturas verificadas. [Registro e limites](docs/relatorios/v1.21.1-2026-12-04.md).
- MUD-01 no Chromium passa a criar sem executor, conferir HTTP 200 no detalhe/fila e atribuir o responsável depois, mantendo os dez cenários de mudanças e 39 do conjunto. Correção de apresentação sem migração, dependência ou alteração de dados existentes.

## Documentação — exploração de Mudanças e propostas de evolução (04/12/2026)

- Assistente explorou a v1.21.0 pela interface local autenticada, com dados fictícios e 18 pontos registrados. Identificada falha P1 no planejamento mínimo sem executor: criação persiste, mas detalhe e fila apresentam `VariableDoesNotExist`; contorno pela atribuição de executor confirmou a recuperação das telas. Correção candidata à v1.21.1, sem implementação nesta revisão.
- Plano, janela inválida/válida, referências a PRB/ativo, nota, busca/filtros, CSV e cancelamento conferidos. MUD #1 terminou Cancelada, revisão 0, com uma nota, dois vínculos e sete eventos; chamado, PRB e ativo anteriores preservados no recorte visível. Aprovação independente/execução não exploradas por falta de aprovador elegível; nenhuma conta/permissão alterada.
- Registradas quatro propostas para o planejamento da v1.22.0: checklist de prontidão, troca de equipe preservando textos, orientação da aprovação e campos alterados legíveis no histórico. Relatório permanente em `docs/relatorios/v1.21.0-exploracao-mudancas-2026-12-04.md`, com reprodução, critérios propostos, hash do CSV e limites. README, progresso, guia e índice alinhados; VERSION permanece 1.21.0.

## Documentação — atualização Docker/Windows da v1.21.0 (04/12/2026)

- Registrados o merge do PR #84, a Release v1.21.0 e a instalação local do commit `d3b8195b521d235c45753ededbcdf0d99472c2dd` no Windows/Docker Desktop, executada pelo operador e conferida pelo assistente nos arquivos locais e no portal.
- Backup da v1.20.0 criado e verificado antes da reconstrução, com cópia local e hashes conferidos. Mantidos `.env` e volumes configurados; 45 tabelas anteriores passam a 54 com os nove modelos de mudanças. Registros de 42 tabelas e 41 sequências anteriores permanecem idênticos; três tabelas de metadados Django recebem alterações esperadas. Um arquivo privado preservado.
- PostgreSQL: 745 testes em 205,74 s, zero falhas/erros/ignorados. Chromium: 39 cenários aprovados, recuperação isolada e seis bancos temporários removidos. Portal com HTTP 200 e versão 1.21.0; evidências resumidas em `docs/relatorios/v1.21.0-windows-2026-12-04.md`, com hashes de origem e resumo JSON sem dados privados.
- README, progresso, guia, planejamento e índices alinhados ao estado instalado. Revisão apenas documental, mantendo VERSION 1.21.0 e as notas/relatórios históricos da publicação.

## v1.21.0 — Gestão de Mudanças

- Planejamento gradual, impacto/risco, janela e planos de execução, validação e reversão; referências da equipe a PRBs/ativos.
- Revisão imutável por submissão, decisão independente e única, invalidação explícita, execução na janela e aceite por quem não executou. Passagem de executor preserva participantes; finais são somente consulta.
- Notas/eventos privados, filtros, contadores, CSV administrativo, sigilo após transferências e proteção de pendências em usuários/equipes. Registros de mudanças preservam atendimento, SLA, PRBs e inventário.
- Migração aditiva 0033, ensaio/recuperação dos nove modelos, disputas PostgreSQL e dez casos Chromium em processo próprio. O conjunto passa a exigir 39 cenários em três massas independentes.
- Guia, notas e registro de validação próprios. Integrada no PR #84 e publicada na Release v1.21.0; resultados da implementação e limites em `docs/relatorios/v1.21.0-2026-12-03.md`. Atualização local posterior registrada separadamente em `docs/relatorios/v1.21.0-windows-2026-12-04.md`.

## Planejamento — Gestão de Mudanças v1.21.0 e exploração dos PRBs (03/12/2026)

- Proposta do MVP de mudanças normais: planos, impacto/risco, janela, aprovação independente por revisão, execução, validação, reversão/falha, histórico e vínculos com PRBs/ativos. Matriz de acesso, invalidação de aprovações, pendências, concorrência, recuperação, 24 critérios de aceite e dez cenários de navegador propostos.
- Registrada exploração direta da interface local da v1.20.0: 14 pontos conferidos, dois ciclos de PRB encerrados, recusa de resolução incompleta, nota/vínculos/resultados preservados e chamado com situação/ciclo/prazo originais. Novo relatório `docs/relatorios/v1.20.0-exploracao-prbs-2026-12-03.md`, com origem e limites; backend e commit do processo local não identificados independentemente. Não houve repetição da suíte PostgreSQL nessa exploração.
- README, progresso, guia de PRBs e índices atualizados. Revisão apenas documental; código, VERSION 1.20.0, migrações, dependências, workflows, notas publicadas e imagens anteriores preservados. Implementação da v1.21.0 seguirá em entrega funcional própria após revisão do plano.

## Documentação — validação Windows da v1.20.0 (03/12/2026)

- Confirmados o merge do PR #81 e a publicação da Release v1.20.0. Registrada a saída Windows/Docker Desktop: 693 testes PostgreSQL em 151,939 s, zero ignorados; ensaio de 333 registros/quatro arquivos; backup de 45 tabelas/quatro arquivos; 29 cenários Chromium aprovados, código 0 e evidências copiadas para `artifacts/homologacao-postgresql/20261202-181516-758/`.
- README, progresso, guia, plano e índices atualizados. Novo registro permanente em `docs/relatorios/v1.20.0-windows-2026-12-02.md`, com origem, hash da transcrição e limites; hash do clone não inferido e arquivos locais não inspecionados separadamente. Próxima etapa: exploração manual dos PRBs antes de planejar mudanças. Sem alteração de código, versão, migração, notas publicadas ou imagens anteriores.

## v1.20.0 — Problemas / PRBs

- Cadastro e investigação interna por equipe, responsável técnico opcional, diagnóstico, contorno, causa raiz confirmada, solução definitiva e validação. Notas privadas, fila, filtros, contadores e CSV administrativo do ciclo atual.
- Transições de investigação/tratamento, resolução, aceite, cancelamento e reabertura justificada; resultados e referências preservados por ciclo. Novas investigações não herdam causa ou solução do ciclo anterior.
- Vínculos a vários chamados e ativos da mesma equipe, sem duplicatas. Remoção preserva histórico; transferências revogam o acesso e redigem referências a chamados sem permissão atual. Ativos conservam somente o rótulo histórico autorizado no contexto do PRB.
- Sessão, POST/CSRF, autorização revalidada, versão e transações em todas as mutações; pendências impedem retirar técnico ou equipe sem redistribuir. Admin somente para consulta administrativa. Não altera atendimento, SLA, conversa, notificações ou conquistas dos chamados relacionados.
- Migração aditiva 0032, fixtures de migração/recuperação com todos os novos modelos e testes de disputa PostgreSQL. Orquestrador preserva os 21 cenários anteriores e executa oito cenários PRB em processo/massa separados, com resumo conjunto e evidência de limpeza.
- Guia, README, arquitetura, progresso, notas de Release e índices atualizados. Documentação Windows da v1.19.1 do PR #79 incorporada à branch, preservando a evidência anterior. Implementação no PR #81; CI da revisão `ceaeb05` aprovada com 693 testes PostgreSQL sem ignorados, 29 cenários por backend, 45 verificações visuais e Excel sem erros Open XML. Capturas da fonte `d35d3bd` preservadas com manifesto; relatório identifica as revisões. Publicação após merge e checks.

## Planejamento — Problemas/PRBs (02/12/2026)

- Plano do MVP proposto para v1.20.0: cadastro, investigação, contorno, causa confirmada, solução/validação, estados, cancelamento e reabertura com resultados preservados por ciclo.
- Matriz de acesso por equipe, vínculos com múltiplos chamados/ativos, revogação após transferências, proteção de pendências e CSV administrativo. Resolver PRB não muda os chamados relacionados.
- Vinte critérios de aceite e oito cenários Chromium propostos, com massa isolada dos 21 cenários atuais, regressão SQLite/PostgreSQL, ensaio de migração e recuperação. README, índice e progresso apontam para o plano.
- Revisão documental: VERSION permanece 1.19.1; nova funcionalidade, schema e Release ainda não são implementados nesta etapa.

## v1.19.1 — Acesso e consulta do inventário

- Em 02/12/2026, confirmado o merge do PR #78 e a publicação da Release v1.19.1. O operador compartilhou 650 testes PostgreSQL em 126,278 s, zero ignorados, banco temporário removido e relatório copiado; o ensaio aprovou 271 registros/quatro arquivos e o backup, 39 tabelas/quatro arquivos. Chromium aprovou os 21 cenários, código 0 e cópia para `artifacts/homologacao-postgresql/20261202-135141-508/`. README, progresso e relatório permanente registram a saída local, sem atribuir hash ao clone ou alegar inspeção dos arquivos locais. Próxima etapa: explorar o inventário com dados fictícios e registrar observações antes do planejamento de PRBs.

- Painel Django oculta os campos internos do ativo ao solicitante com `is_staff` e permissão de consulta. A TI autorizada conserva a referência histórica; o FK para o cadastro atual fica restrito ao administrador, evitando revelar dados de outra equipe após movimentação.
- Teste adicional de autorização leva a suíte a 650 casos. A tabela do inventário mantém nomes legíveis com rolagem horizontal acessível no celular, conferida em IN-01; paginação deixa de acumular parâmetros `page`.
- Evidências da v1.19.0 e dos refinamentos registradas, com quatro capturas originais do Chromium/PostgreSQL e manifesto. README, progresso, guias e notas atualizados. Sem nova migração ou dependência; correção integrada e publicada após a v1.19.0.

## v1.19.0 — Inventário de ativos

- Cadastro administrativo de equipamentos, locais, responsáveis pelo uso e situações; busca, filtros e CSV administrativo.
- Histórico de movimentações com motivo, autor e valores anteriores/posteriores. Versões e transações protegem alterações simultâneas. Baixa e inativação preservam referências.
- TI consulta somente ativos das próprias equipes ativas; movimentação revoga acesso da equipe anterior. Responsabilidade de uso não concede acesso interno.
- Vínculo opcional ao chamado com histórico e snapshot por ciclo; troca e reabertura preservam resultados anteriores. Sem alteração do prazo ou da conversa.
- Migração 0031 preserva chamados/ciclos antigos sem inferir equipamentos. Modelos incluídos nos dados fictícios de migração/recuperação; 6 cenários de inventário ampliam o roteiro Chromium para 21 cenários. Guia, notas e índices integrados no PR #77; Release v1.19.0 publicada em 02/12/2026. CI: 649 testes PostgreSQL sem ignorados, 21 cenários Chromium por backend e Excel sem erros Open XML. O relatório e as capturas são acrescentados na revisão v1.19.1.

## v1.18.0 — Fechamento estruturado por ciclo

- Em 02/12/2026, confirmado o merge do PR #75 e a publicação da Release v1.18.0. O operador compartilhou a regressão PostgreSQL no Windows: 617 testes em 105,126 s, nenhum ignorado, banco temporário removido e relatório copiado. O roteiro Chromium também aprovou os 15 cenários, com código 0 e cópia das evidências para pasta nova. README, progresso e relatório permanente registram essas saídas; os JSONs/arquivos locais não foram anexados nem inspecionados separadamente. Próxima entrega funcional planejada: inventário.

- Campos obrigatórios de sintoma e categoria de fechamento; diagnóstico opcional, confirmação de causa e solução preservados no resultado do ciclo. Solução pública permanece na conversa; dados técnicos seguem o acesso interno atual.
- Catálogo administrativo com nomes normalizados, edição com versão e desativação. Nome histórico preservado; novas conclusões revalidam a disponibilidade da categoria sob lock.
- Indicadores, CSV e Excel acrescentam filtros/campos técnicos; resoluções mantêm critério por ciclo, e as demais bases continuam próprias. Catálogo e novos resultados entram nos ensaios de migração e recuperação.
- Migração 0030 mantém legados sem inferir dados de comentários; cinco categorias iniciais. Novos testes cobrem validação, acesso, reabertura, atomicidade, concorrência PostgreSQL, catálogo e exportações. Guias e notas atualizados; evidências em `docs/relatorios/v1.18.0-2026-12-02.md` e capturas reais em `docs/imagens/v1.18.0/`. CI da revisão `2dc4515` aprovada: 617 testes PostgreSQL sem ignorados, 15 cenários Chromium por backend, dois Excel de cada backend com zero erros Open XML e 45 verificações visuais. No celular, rolagem interna preserva os botões visíveis. Migração fictícia confere 235 registros/quatro arquivos; recuperação confere 35 tabelas/quatro arquivos na suíte e dois arquivos no roteiro de navegador.

## Planejamento — testes individuais locais (02/12/2026)

- Operador confirmou testes somente no próprio Windows por enquanto; entrada de outras pessoas será planejada posteriormente. Mantido o ambiente Docker/PostgreSQL existente, acesso loopback e dados fictícios.
- Base local já validada permite prosseguir para a próxima entrega funcional: fechamento estruturado por ciclo. Plano documenta sintoma, categoria, diagnóstico e solução, histórico, acesso, concorrência, indicadores e recuperação; implementação e versão v1.18.0 permanecem propostas.
- README, progresso e índice/guia atualizados. Preparação operacional e acesso de outros testadores permanecem como etapas futuras. Revisão somente documental, sem alterações de código, banco, rede ou versão funcional.

## Preparação PostgreSQL — Chromium aprovado no Windows (02/12/2026)

- Operador confirmou `-HomologarNavegador` no Docker Desktop: HF-01 a HF-15 aprovados, incluindo backup/restauração e navegação na aplicação recuperada; contêiner encerrado com código 0 e evidências copiadas para pasta local nova.
- Conferido o merge do PR #72 à `main`. README, progresso e guias registram a execução local; relatório permanente em `docs/relatorios/homologacao-postgresql-windows-2026-12-02.md`. JSON, capturas e downloads locais não foram anexados nem inspecionados separadamente; validação Open XML permanece evidência da CI.
- Documentadas as mensagens esperadas de 404/403/PermissionDenied e o encerramento Compose com código 0. Próxima etapa: instalação do piloto, configuração operacional e recuperação externa. Sem alteração de código, versão funcional ou migração.

## Preparação PostgreSQL — homologação no navegador

- O mesmo roteiro Chromium de 15 cenários passa a aceitar PostgreSQL, com bancos UUID exclusivos e navegação na cópia recuperada por `pg_dump`/`pg_restore`. Compara inventário, sequências e arquivos; aprovação exige limpeza dos bancos criados pela execução.
- Cinco testes protegem perfil, consultas, propriedade dos bancos e colisões na criação/recuperação. Validação local SQLite: 593 testes aprovados, 6 cenários específicos PostgreSQL ignorados; Chromium local indisponível por bloqueio HTTP 403 no download.
- Inicializador Windows oferece `-HomologarNavegador`, imagem Docker opcional e evidências em pasta nova por execução. A imagem padrão continua sem Playwright/Chromium. CI PostgreSQL acrescenta navegador, artefatos e validação dos dois Excel com Open XML SDK. CI aprovada na revisão `b277137`: 593 testes PostgreSQL sem ignorados, 15 cenários Chromium, dois bancos temporários criados/removidos e dois Excel com zero erros Open XML. CI principal aprovada, incluindo os 15 cenários SQLite; relatório permanente em `docs/relatorios/homologacao-postgresql-2026-12-01.md`. Entrega integrada no PR #72; execução Windows confirmada em 02/12/2026, conforme o registro acima.
- README, índices e guias documentam execução, isolamento e limites. Sem alteração de versão funcional ou migração de dados do operador.

## Preparação PostgreSQL — regressão Django completa

- Validada na CI na revisão `2c20017`: 588 testes aprovados, nenhum ignorado, em 123,707 s de suíte; migração com 223 registros/4 arquivos e recuperação com 34 tabelas/4 arquivos. CI principal aprovada; relatório permanente em `docs/relatorios/regressao-postgresql-2026-12-01.md`.
- Confirmada pelo operador no Windows/Docker Desktop: suíte inteira aprovada, 588 testes em 113,357 s, nenhum ignorado. A saída comprova remoção de `test_nexaltri_test` e cópia do relatório local; o JSON não foi anexado nem inspecionado separadamente. README, progresso e relatório permanente atualizados; próxima validação é o fluxo Chromium com PostgreSQL.
- Novo `-ValidarCompleto` executa checks/migrações de modelos e toda a suíte Django com PostgreSQL como banco padrão; copia resumo JSON com versão/revisão, testes, falhas, erros e ignorados. Não equivale à homologação Chromium ou operacional completa.
- Runner exige o perfil de testes e os nomes fixos de banco; recusa filtros, keepdb, paralelismo e execução vazia. Uma tentativa nova substitui relatório antigo e não publica tracebacks, credenciais ou fixtures no JSON.
- CI PostgreSQL amplia os gatilhos para código/modelos/testes e executa a suíte inteira uma vez, preservando os relatórios de migração/backup e acrescentando o resumo da regressão. Artefatos locais deixam de entrar no contexto do build.
- Ajustadas fixtures que fechavam a conexão do TestCase ao liberar downloads ou chamar o comando de alertas; novos cenários PostgreSQL verificam o comando real em autocommit e o heartbeat. O teste Excel mantém a verificação de XML inválido em texto persistível e cobre NUL diretamente no serializador. A imagem de testes inclui Git para os cenários reais de publicação.
- README, progresso e guia documentam o comando, o banco temporário compartilhado e os limites. Versão funcional continua 1.17.3.

## Organização da documentação — 01/12/2026

- README passa a apresentar produto, estado real dos ambientes, funcionalidades, imagens identificadas, início rápido, validação e próximos passos. Destaques anteriores e tabela das 21 versões são preservados em índices próprios, junto das notas e imagens existentes.
- Novo índice por finalidade e guias de arquitetura, configuração, desenvolvimento, atualização, acesso/auditoria e equipes. Guias operacionais deixam de misturar instruções atuais com etapas antigas de migração; distinguem SQLite local, PostgreSQL de testes e homologação HTTPS SQLite.
- Documentada a preservação do `.env` ao trocar ZIP por clone, o uso de `git pull --ff-only`, os processos de alertas por ambiente e os contratos efetivos de acesso/vinculação social. Acrescentados contribuição e modelo de PR; licença e canal privado de segurança permanecem como decisões do mantenedor.
- Revisão documental com conferência de links/âncoras locais, metadados, opções reais dos comandos e preservação do histórico. Relatório em `docs/relatorios/revisao-documentacao-2026-12-01.md`. Sem alteração do código da aplicação, dependências, migrações ou versão funcional 1.17.3.

## Preparação PostgreSQL — validação no Windows (01/12/2026)

- Após integrar os PRs #67 e #68 e atualizar o clone até `31a7318`, o operador confirmou PostgreSQL e aplicação Healthy no Docker Desktop.
- A execução local de `-ValidarBackup` aprovou 7 testes em 7,122 s, removeu `test_nexaltri_test` e copiou o relatório para `artifacts/backup-postgresql/relatorio.json`. Evidência: saída de terminal compartilhada pelo operador; o JSON local não foi anexado nem inspecionado separadamente.
- README, progresso e relatório de recuperação registram a validação local e a CI aprovada com origem CRLF. Próxima etapa: ampliar a homologação funcional PostgreSQL e conferir operação/recuperação da instalação escolhida. Versão funcional permanece 1.17.3.

## Preparação PostgreSQL — clone no Windows (01/12/2026)

- Corrige `start.sh: 2: set: Illegal option -` quando o clone Windows converte o script Linux para CRLF. O build normaliza o arquivo para LF antes de conferir a sintaxe; `.gitattributes` também define LF para scripts `.sh`.
- Inicializador PowerShell apresenta os logs da aplicação e do banco se o Compose não conseguir iniciar o ambiente.
- CI PostgreSQL passa a construir a imagem com o script deliberadamente em CRLF, conferir LF dentro do contêiner e executar as suítes existentes sobre esse build. README e guia registram diagnóstico e atualização; sem mudança de versão funcional, dados ou credenciais.

## Preparação PostgreSQL — backup e recuperação isolada

- Validada na revisão do PR #67 em 01/12/2026: 7 testes de backup/recuperação aprovados, 34 tabelas e 4 arquivos conferidos na cópia recuperada. O fluxo PostgreSQL também aprovou os 35 testes iniciais e os 4 do ensaio SQLite. Relatório permanente em `docs/relatorios/recuperacao-postgresql-2026-12-01.md`; a situação da integração pode ser consultada no PR.
- Novo procedimento de cópia lógica PostgreSQL em formato custom, arquivos privados e manifesto com backend, versão, hashes, inventário de tabelas e sequências. Exige escritores parados e recusa cópias incompletas, caminhos inválidos e sobrescrita.
- Recuperação cria banco e pasta novos; recusa destinos existentes, executa pg_restore transacional e compara conteúdo, sequências e arquivos. Falhas removem somente destinos criados pela própria tentativa.
- Perfil separado permite navegar na cópia recuperada. Testes cobrem acesso, anexos internos, ciclos, relatórios e novos IDs, além de corrupção e falha de restauração. CI publica somente o relatório do ensaio.
- Imagem de testes inclui o cliente PostgreSQL 18; inicializador oferece `-ValidarBackup`. Guia documenta pausa dos escritores, cópia externa, recuperação e conferência na porta 8002.
- Sem nova versão funcional ou alteração dos procedimentos SQLite. A configuração e homologação da instalação operacional permanecem pendentes.

## Preparação PostgreSQL — ambiente isolado de testes

- Integrado à main em **01/12/2026**, no PR #65, commit `4ab4374b6cc1593ed76c5daa606ae91f45ea0de4`. A versão funcional permanece 1.17.3.
- Ensaio SQLite → PostgreSQL cria origem fictícia e importa somente no banco temporário da suíte. Compara todos os modelos gerenciados, IDs, campos, relações/M2M, microssegundos e listas JSON; confere 223 registros e 4 arquivos.
- Verifica login, grupos/permissões, vínculos sociais fictícios, anexos públicos/internos, foto, ciclos, indicadores, CSV, integridade ZIP do Excel e sequências de IDs após a carga. A reconstrução de vínculos preserva a auditoria original.
- Inicializador oferece `-EnsaiarMigracao`; CI publica relatório sem senhas, tokens ou conteúdo de chamados. A origem SQLite é conferida como inalterada. O importador recusa o banco do portal antes de alterar tabelas.
- CI PostgreSQL aprovada: 35 testes de ambiente/reabertura e 4 do ensaio. Validação local SQLite: 575 testes, com 3 cenários PostgreSQL ignorados nesse backend. CI principal aprovada em Linux, Windows, dependências, homologação, visual e Excel. Execução do operador no Windows confirmou os 35 testes iniciais.
- README destaca a entrega; progresso e relatório permanente registrados em `docs/progresso.md` e `docs/relatorios/ensaio-postgresql-2026-12-01.md`. O backup e a recuperação posteriores possuem registro próprio em `docs/relatorios/recuperacao-postgresql-2026-12-01.md`.

- Perfil de testes PostgreSQL, Compose com banco e portal em volumes próprios e porta local 8001. Configurações SQLite e versão da aplicação preservadas.
- Inicializador PowerShell gera credenciais locais e permite iniciar, validar e parar sem remover os volumes. Guia Windows inclui criação de administrador e dados fictícios.
- Complemento de dependências fixado com hashes e CI própria para construir o Compose, aplicar migrações e conferir login, acesso, reabertura e concorrência real. A importação de dados existentes e a homologação operacional completa continuam como entregas próprias.

## v1.17.3 — Aviso do responsável pelo atendimento

- Corrige a mensagem “Acesso Bloqueado” exibida para quem podia acompanhar ou responder ao chamado. O banner identifica o responsável pelo nome completo, com fallback para o usuário, e usa ícone informativo.
- A orientação de resposta usa `pode_responder`, a mesma condição do formulário. Perfis somente de consulta não recebem convite para responder; chamados concluídos mantêm apenas a identificação do responsável.
- Teste de regressão verifica a mensagem e as ações de solicitante, administrador, técnico responsável e outro técnico; POSTs sem permissão continuam retornando 403.
- Roteiro Chromium confere a orientação do solicitante, a consulta administrativa e o chamado na cópia restaurada; inclui captura do perfil administrativo. Mantém os 15 cenários de atendimento e recuperação.
- Corrige o relógio de um teste de reabertura: a consulta de Hoje usa o horário da resolução simulada, evitando falha quando uma hora adiante cai no dia seguinte. Os cálculos da aplicação não mudam.
- README, histórico e notas da versão atualizados. Sem migração ou nova dependência; relatório e capturas da v1.17.2 preservados como evidência histórica.

## Homologação funcional da v1.17.2

- Execução aprovada em 24/11/2026: 15 cenários Chromium, 568 testes Linux/Windows, 45 verificações visuais e Excel antes/depois da restauração sem erros Open XML. Relatório, JSON e seis capturas originais versionados; observação não bloqueante sobre o banner do solicitante registrada.

- Novo `scripts/validar_fluxo_atendimento.py` executa 15 cenários pelo Chromium, com formulários reais, CSRF e sessões independentes. Usa banco, uploads e backup temporários próprios.
- Confere permissões de chamado/anexos, nota interna, espera e retomada, transferência com acesso revogado, SLA preservado, duas resoluções no mesmo chamado, notificações, indicadores, CSV e Excel.
- Compara todas as tabelas e arquivos privados após restaurar o backup e valida login, histórico, restrições de acesso e novo Excel na aplicação restaurada.
- CI publica capturas, JSON e downloads, e verifica os dois arquivos Excel do navegador pelo Open XML SDK. Guias e README atualizados. Sem alteração de versão da aplicação, migração ou dependência de execução.

## v1.17.2 — Backup e validação no Windows

- Fecha explicitamente o cursor de referências de anexos, inclusive quando a validação lança erro, para liberar o SQLite antes de remover uma cópia incompleta no Windows. Mantém a rejeição e a mensagem de anexo ausente ou referência inválida.
- Fixtures e leituras dos testes de backup agora fazem commit/rollback e fecham a conexão SQLite; não dependem da coleta de lixo para remover os diretórios temporários.
- Teste real de link simbólico pula somente o caso WinError 1314. Teste com atributo de link simulado mantém a cobertura de rejeição sem privilégio especial.
- Regressão mantém referência forte ao cursor para comprovar sua liberação após erro e a remoção da cópia parcial, com origem preservada.
- Job Windows executa a validação completa para v1.17.2 em diante, em caminho com espaços; revisões históricas mantêm a validação anterior. README, histórico e guias atualizados. Sem migração ou nova dependência.

## v1.17.1 — Compatibilidade do arquivo Excel

- Corrige `pageMargins` duplicado nas três abas do relatório. A exportação atualiza as margens existentes no modelo e reaproveita propriedades de impressão, mantendo um único elemento de cada tipo e a ordem do formato Open XML.
- Regressão reproduzida nas três abas antes da correção e coberta por teste de cardinalidade, ordem, orientação e tamanho do papel.
- Novo job `excel` valida o modelo e um relatório de demonstração com o Open XML SDK da Microsoft; controle negativo exige a detecção de margens duplicadas. .NET e SDK são usados somente na ferramenta de desenvolvimento/CI, sem mudança nas dependências Python de execução.
- README, histórico, guia do relatório e notas da versão atualizados. Para aplicar, atualizar, validar, reiniciar e exportar um novo arquivo. Sem migração; arquivos já baixados não são reescritos.

## v1.17.0 — Relatório Excel com identidade Nexaltri

- Exportação `.xlsx` em Administração → Indicadores, com marca, paleta Nexaltri, nove indicadores, dois gráficos nativos e três abas: Resumo, Desempenho e Resoluções.
- Cálculos compartilhados com o relatório da tela; preserva os filtros, as bases de criação/fechamento, os ciclos históricos, as equipes inativas e os dados de SLA ausentes. Inclui todos os resultados, independentemente da paginação.
- Tabelas com filtros, cabeçalhos fixados no detalhamento, números/datas nativos e formatação condicional de SLA. Gráficos têm fontes de dados e caches atualizados, com escala inteira a partir de zero.
- Rota exclusiva de administradores ativos, somente GET e sem cache. Textos são células literais; dados de conversa, solução e notas internas não são exportados.
- Modelo visual versionado, preenchido localmente pela aplicação. Sem nova migração ou dependência de execução; CSV existente preservado.
- README e histórico atualizados, com prévias de demonstração e documentação em `docs/relatorio-excel.md`.
- Validação local: 565 testes aprovados, incluindo 12 cenários do Excel; renderização das três abas e abertura no LibreOffice Calc com valores e datas nativas conferidos. CI visual ampliada para baixar e conferir Excel em desktop, tablet e celular.

## v1.16.0 — Exportação dos indicadores para CSV

- README destaca as novidades da entrega no início e reúne todas as versões de v1.1.0 a v1.16.0 em uma tabela com resumos e notas. O guia de versionamento inclui o padrão de documentação a manter em cada atualização.
- Administração → Indicadores oferece download das resoluções dos filtros aplicados, incluindo todas as páginas, com uma linha por ciclo concluído. Tela e arquivo compartilham o recorte de equipe e data de fechamento.
- CSV em UTF-8 com BOM, separador ponto e vírgula, campos entre aspas e datas ISO 8601 no fuso ativo. Preserva número, ciclo, título, equipe, autor, status do ciclo, início, prazo, fechamento e resultado de SLA; não inclui conversas, notas internas ou anexos.
- Rota exclusiva de administradores ativos, somente GET, com cache privado desabilitado. Filtros inválidos voltam ao formulário com HTTP 400; textos que poderiam virar fórmulas recebem proteção para leitura no Excel.
- Testes de exportação cobrem permissões, períodos, limites no fuso local, equipes inativas, paginação, reabertura, atribuição histórica, dados ausentes e caracteres especiais. A validação em Chromium também verifica o download por equipe nos três tamanhos de tela.
- Sem migração ou nova dependência de execução.

## v1.15.0 — Identidade Nexaltri

- Documentação visual organizada por versão, com capturas atuais, inventário histórico e recuperação de imagens substituídas. Publicador identifica Releases pendentes, valida os commits e preserva tags/publicações existentes.

- Marca Nexaltri aplicada a login, navegação, títulos, perfis, relatório e Django Admin. Nome/descritor novos; rotas e comandos de instalação preservados.
- Monograma N e wordmark em SVG com contornos, assinaturas clara/escura, favicon SVG/PNG e ícone de 180px. Arquivos independentes de fontes instaladas.
- Fontes Manrope/Inter locais com licenças OFL; navegação clara, turquesa/azul-marinho e azul complementar. Ações principais usam texto azul-marinho sobre turquesa para contraste; cores de status e SLA continuam semânticas.
- Login com nova composição responsiva, mantendo campos, CSRF, redirecionamento, Google condicional e controle de visibilidade da senha. Cache de CSS/ícones atualizado pela versão na URL.
- Novo check visual em Chromium com banco temporário e dados fictícios: login, menu, fontes, imagens, contraste e overflow em desktop/tablet/celular. Capturas ficam como artefato da CI.
- Homologação verifica novas marcas/fontes em HTTPS e mantém todos os cenários de atendimento, notas, ciclos e restauração. Publicador aceita notas Nexaltri e metadados históricos Portal de TI.
- Sem nova migração ou dependência de execução. Playwright é instalado apenas no job visual. Notas em `docs/releases/v1.15.0.md`; especificações em `docs/identidade-visual.md`.

## v1.14.0 — Notas internas da TI

- Notas internas com formulário próprio e anexos privados, disponíveis aos técnicos da equipe atual e administradores em chamados/equipes ativos.
- Visibilidade aplicada no servidor ao detalhe, download, Admin, notificações, sino e ações de leitura. Ser solicitante ou autor não concede acesso interno por si só. Mudanças de equipe/vínculo/papel revalidam o acesso.
- Histórico técnico distingue as notas; quem tem apenas acesso público não recebe texto, metadados, marcador ou link. A nova equipe de atendimento pode consultar o histórico interno; a equipe anterior perde a permissão que não tiver mais.
- Prazo, status/espera, ciclo e última interação pública preservados. Formulário protegido por POST/CSRF e versões de situação/atribuição; gravação, auditoria e avisos transacionais. Erros mantêm o rascunho de texto.
- Avisos internos únicos por nota/destinatário, sem envio ao solicitante ou resposta pública duplicada; fallback à coordenação/admin quando não há responsável elegível. Auditoria registra classificação sem conteúdo ou nome de arquivo.
- Detalhe e retornos de seus formulários usam no-store; anexos mantêm cabeçalhos privados. Comentários continuam sem edição/exclusão no Admin.
- Migração 0029 adiciona classificação interna e novo tipo de aviso, mantendo comentários anteriores públicos e leituras existentes. Homologação verifica notas/anexos/avisos e restrição de acesso após backup/restauração.
- Notas em `docs/releases/v1.14.0.md` e regras em `docs/notas-internas.md`. Sem dependência nova. Código anterior não deve ser usado contra um banco que já contenha notas internas.

## v1.13.0 — Reabertura e ciclos de atendimento

- Solicitante e técnico responsável ativo podem reabrir Resolvido/Fechado com motivo obrigatório, preservando número, conversa e soluções anteriores.
- Novo ciclo usa início na reabertura e prazo pela prioridade/calendário vigentes. Responsável elegível é mantido; sem responsável elegível volta à fila e equipe inativa usa a triagem ativa.
- Histórico com autor/data/motivo, auditoria sem cópia do motivo, versões de situação/atribuição e transação única para reabertura/avisos. Formulário de resolução também exige versões para impedir que uma tela de ciclo anterior encerre o novo atendimento.
- Resultados por ciclo preservam equipe, autor, início, prazo e fechamento. Detalhe oferece histórico paginado; indicadores e rankings contam ciclos concluídos, sem apagar a primeira resolução. Contagens de chamados por situação continuam atuais. Conquistas não duplicam por reabertura.
- Avisos de reabertura, resolução e SLA são deduplicados por ciclo; leituras antigas permanecem. Sem responsável/coordenador elegível, a reabertura avisa administradores ativos.
- Migração 0028 adiciona ciclos e preserva resultados de finalizados existentes, inclusive dados ausentes, sem reabrir, recalcular prazo ou gerar aviso/conquista retroativa.
- Homologação verifica duas reaberturas, resoluções, indicadores e backup/restauração dos ciclos. Sem nova dependência.
- Notas em `docs/releases/v1.13.0.md` e regras em `docs/reabertura-chamados.md`.

## v1.12.0 — Estados de espera do atendimento

- Situações Aguardando solicitante e Aguardando fornecedor, com motivo obrigatório, data de início e indicação da próxima ação.
- Alteração restrita ao técnico responsável ativo; formulário protegido por POST/CSRF e versões de situação/atribuição. Conflitos de tela antiga retornam 409 sem sobrescrever dados.
- Histórico paginado no chamado, visível conforme suas permissões, e consulta administrativa somente leitura; motivo não é copiado para a auditoria administrativa.
- Resposta válida do solicitante retoma Em Andamento quando aguardava o próprio solicitante, sem duplicar notificação. Respostas de técnico e espera por fornecedor não retomam automaticamente.
- Esperas continuam ativas em fila, alertas, resumo e indicadores. O SLA não pausa e o vencimento não muda ao aguardar ou retomar.
- Resolução limpa a espera e registra a transição na mesma transação da solução. Finalizados continuam protegidos contra alteração/reabertura nesta entrega.
- Migração 0027 amplia o campo de situação, adiciona metadados/histórico e o tipo de aviso; não cria histórico retroativo nem muda chamados ou avisos existentes.
- Homologação verifica backup/restauração do estado, motivo, histórico e notificação. Testes de migração passam a restaurar o schema atual sem fixar uma revisão antiga.
- Notas em `docs/releases/v1.12.0.md` e regras em `docs/estados-espera.md`.

## v1.11.0 — Calendário de SLA e cobertura da triagem

- Novos vencimentos calculados no fuso da instalação, independentemente do fuso da data recebida, com expediente, dias da semana e feriados configuráveis.
- Padrão de 24 horas de segunda a sexta em America/Sao_Paulo; prazos de 4/24/48/120 horas por prioridade mantidos. Fuso configurável por DJANGO_TIME_ZONE.
- Contagem preserva minutos/segundos, pula dias sem atendimento e usa instantes UTC para a duração. Funções antigas passam pelo mesmo cálculo.
- Vencimentos já gravados não são recalculados ao alterar calendário, prioridade ou outros dados. Sem migração ou nova dependência.
- Check Django recusa calendários inválidos antes da operação. Administração mostra o calendário vigente.
- Chamados sem responsável e sem coordenador elegível geram avisos aos administradores ativos, com a deduplicação existente. Sem destinatário elegível, o comando registra a quantidade nos resultados.
- Administração e lista de equipes sinalizam falta de coordenação/técnicos ativos sem gravar dados em consultas.
- Notas em `docs/releases/v1.11.0.md` e configuração em `docs/calendario-sla.md`.

## v1.10.1 — Correções da fila e validação das atualizações

- Busca por número com ou sem `#`, combinada com busca textual e os filtros existentes, preservando o escopo de acesso e tratando IDs fora do limite do banco.
- Seletor de categoria visível na fila, com identificação da seleção entre os filtros aplicados.
- Intervalos de datas compartilhados entre dashboard e indicadores; últimos 7 dias inclui hoje e os seis anteriores, com limites no fuso ativo do portal.
- Resolução inválida retorna ao detalhe com os campos e erros, preserva o texto e reabre o formulário; nenhuma solução, notificação ou conquista é gravada até o reenvio válido.
- Comando único de validação local/CI, resumo por etapa no GitHub Actions e manutenção da validação de releases históricas.
- Testes de regressão para busca autorizada, limites de datas, categoria e correção de resolução. Sem nova migração ou dependência.
- Notas em `docs/releases/v1.10.1.md`.

## v1.10.0 — Respostas prontas

- Catálogo em Administração para criar, editar e desativar modelos, com busca, filtro de disponibilidade e paginação.
- Seleção no formulário de resposta do técnico responsável por chamado ativo; texto acrescentado ao rascunho para revisão antes do envio.
- Consulta do texto revalida acesso, vínculo e disponibilidade; modelos desativados deixam de carregar em páginas já abertas.
- Rascunho e anexos preservados. A seleção não envia comentário, notificação ou mudança de status; o envio usa o fluxo existente.
- Edições administrativas protegidas por CSRF e versão, com auditoria sem cópia do texto do modelo.
- Migração 0026 adiciona três modelos iniciais sem gerar mensagens ou alterar o histórico. Backup/restauração inclui o catálogo.
- Notas em `docs/releases/v1.10.0.md`.

## v1.9.0 — Ordem pessoal das colunas

- Publicador permite registrar a v1.8.0 histórica antes da versão atual, com validação do próprio commit, sem mover tags ou atribuir Latest à versão intermediária.

- Arraste direto dos títulos da tabela, com indicador discreto ao passar o mouse e salvamento automático por conta.
- Cabeçalhos e células se movem juntos. Ordem preservada em filtros, paginação e novos acessos na mesma instalação.
- Toque prolongado no celular, teclado com Alt + setas, cancelamento por Esc e restauração do padrão.
- Falhas de gravação mostram opção de tentar novamente; requisições sequenciais preservam a última ordem escolhida.
- API pessoal protegida por login, POST e CSRF, com validação estrita das dez colunas; permissões dos chamados preservadas.
- Migração 0025 adiciona preferências sem alterar usuários ou histórico. Backup/restauração preserva a ordem salva.
- Notas em `docs/releases/v1.9.0.md`.

## v1.8.0 — Resumo operacional da fila

- Inicializador único no Windows com verificação de ambiente, trava contra duplicação e supervisão de portal/alertas. Ctrl+C ou falha de um serviço encerra os dois.
- Lockfile inclui `tzdata==2026.6` com hashes, corrigindo o erro de instalação no Windows. CI adiciona validação Windows do lockfile e do inicializador chamado de outra pasta.

- Indicadores clicáveis Minha fila, Sem responsável, Próximos do prazo (até 1 hora) e SLA vencido.
- Contagens de chamados ativos no mesmo escopo de acesso e equipe da listagem, em uma consulta agregada.
- Clique preserva a equipe e limpa busca, status, categoria, ordenação, paginação e filtros de fila/prazo anteriores para manter quantidade e resultado coerentes.
- Novo filtro Sem responsável (ativos), combinável com os filtros existentes; paginação preserva a seleção.
- Resumo exclusivo para técnicos e administradores; permissões e acesso aos próprios chamados preservados.
- Sem migração; nenhuma criação de chamados/alertas ao abrir a página. Notas em `docs/releases/v1.8.0.md`.

## v1.7.0 — Central de Administração

- Detalhes de auditoria com resumo alinhado e alterações em blocos: comparação Antes/Depois ou indicação única de campo alterado sem valores armazenados.

- Auditoria nativa do portal, com filtros por período/responsável/ID/tipo/ação/origem, paginação e detalhes protegidos. Sem edição ou exclusão, preservando o histórico existente.

- Retorno das telas de gestão unificado no caminho Administração; removidos links antigos duplicados de volta a equipes, conquistas, regras e gerenciamento de usuários.

- Acesso único Administração no cabeçalho substitui Gerenciar Usuários e Gerenciar Equipes.
- Central com Usuários, Equipes, Encaminhamento, Conquistas e Auditoria, reutilizando as telas existentes.
- Acesso exclusivo para administradores, verificado no servidor; permissões de técnicos e coordenadores preservadas.
- Navegação destaca Administração nas telas de gestão e mantém Conquistas para a coleção pessoal.
- Caminho de retorno à central nas telas administrativas. Auditoria continua somente consultável.
- Sem migração, nova dependência ou alteração de dados. Notas em `docs/releases/v1.7.0.md`.

## v1.6.0 — Alertas de SLA e filtros de prazo

- Publicação permite registrar a v1.5.0 histórica (notificações) antes da versão atual, sem mover tags existentes ou atribuir Latest à versão histórica.

- Avisos de prazo próximo (até 1 hora) e vencido ao responsável; sem responsável, os coordenadores recebem os avisos de prazo e de fila sem dono.
- Processamento periódico por comando Django, com serviço automático no Docker; não depende de abrir páginas.
- Deduplicação por prazo, situação e destinatário; leitura não reinicia avisos. Novo ciclo de atribuição permite novo aviso de chamado sem responsável.
- Filtros de prazo combinam com Minha fila, busca, equipes e paginação, respeitando permissões atuais e excluindo finalizados.
- Migração 0024 amplia os tipos de notificação e adiciona índice de status/prazo; preserva dados e não cria avisos durante a migração.
- Backup com aplicação e processo de alertas parados; validação de restauração inclui os novos tipos.
- Sem nova dependência. Operação e atualização em `docs/alertas-sla.md` e `docs/releases/v1.6.0.md`.

## v1.5.0 — Notificações no portal

- Sino com contador pessoal e central paginada, com filtro de não lidas.
- Avisos transacionais de atribuição, resposta, transferência de equipe e resolução; sem avisos sobre a própria ação ou duplicação por evento/destinatário.
- Abrir um aviso marca como lido e leva ao chamado; marcação individual ou em lote protegida por POST e CSRF.
- Acesso atual ao chamado é revalidado na listagem, no contador e na leitura. Avisos de chamados sem acesso deixam de aparecer.
- Migração 0023 adiciona a tabela sem alertas retroativos. Backup/restauração inclui avisos e estado de leitura.
- Sem nova dependência; notas em `docs/releases/v1.5.0.md`.

## v1.4.0 — Catálogo de conquistas e perfil completo

- Catálogo com 12 conquistas predefinidas, individuais e de equipe, com marcos de resoluções e atendimento dentro do SLA; criação manual desabilitada.
- Oito ilustrações SVG originais; coleção compacta com ícone e nome e painel de detalhes por mouse, foco ou toque, sem expandir os cards.
- Meu Perfil separado de Editar perfil, com dados profissionais, equipes e coleção completa de medalhas discretas na lateral.
- Aparência não concede medalhas; alterações de meta e retomadas usam prévia assinada e confirmação explícita. Configurações e medalhas existentes preservadas.
- Migrações 0021 e 0022 adicionam planos, níveis e oito novas conquistas. As novas contagens começam na atualização, sem premiação retroativa.
- Documentação e capturas atualizadas; publicação permite recuperar a v1.3.0 no commit histórico e publicar a versão atual após validar cada commit.
- Notas e atualização em `docs/releases/v1.4.0.md`. A tag só passa a existir após a execução bem-sucedida da ação de publicação.

## v1.3.0 — Conquistas

- Medalhas com fitas, cores e ícones individuais; coleção pessoal, mensagens de incentivo e seletor administrativo com oito símbolos. Migração 0020 preserva o histórico e aplica os ícones iniciais às medalhas existentes.

- Catálogo inicial de quatro conquistas individuais e por equipe, com progresso, vitrine no perfil e aviso no encerramento.
- Gestão de nomes, descrições, metas e concessões pelo administrador; reavaliação explícita ao salvar regras ativas.
- Resoluções elegíveis registradas uma única vez por chamado, sem contagem de histórico, transferências ou chamados próprios.
- Medalhas preservam critérios e nomes do momento da concessão. Auditoria, controle de versão e isolamento por equipe.
- Migração 0019 cria o catálogo e inicia a contagem sem alterar os chamados existentes. Notas em `docs/releases/v1.3.0.md`.

## v1.2.0 — Meu Perfil e enquadramento da foto

- Enquadramento da foto com prévia circular, arraste por mouse/toque, controles de posição e zoom (100–300%) e centralização. Fonte normalizada preservada para ajustes posteriores; migração 0018 mantém o enquadramento central dos perfis existentes.

- Foto, nome, sobrenome, cargo, departamento e ramal editáveis pelo próprio usuário; conta, permissões e equipes protegidas.
- Fotos normalizadas em PNG sem metadados, com limites de tamanho/dimensões e acesso autenticado; avatar no cabeçalho e nas mensagens, com iniciais como fallback.
- Alterações auditadas sem conteúdo pessoal, controle de versão e limpeza de arquivos após confirmação da gravação.
- Migração 0017 cria perfis; backups verificam as fotos sem perder compatibilidade com cópias antigas. Pillow adicionado ao lockfile com hashes.
- Versão do código atualizada para 1.2.0 no portal e no login. Notas em `docs/releases/v1.2.0.md`; publicação oficial pela ação **Publicar versão** após o merge na main.

## v1.1.0 — Equipes, encaminhamento e identidade visual

- Versão centralizada em `VERSION` e exibida no portal e no login.
- Marca refinada com chamado preenchido e headset separado; favicons em 16px e 32px para melhor leitura em abas.
- Identidade própria do Portal de TI: símbolo de chamado com headset, favicon e ícones consistentes, incluindo Gerenciar Equipes.
- Consolida atendimento por equipes, encaminhamento por categoria, última interação e refinamento visual descritos abaixo.
- Notas em `docs/releases/v1.1.0.md`; tag e Release são publicadas pela ação **Publicar versão**, na main, após a validação. O registro neste arquivo não significa que a tag já foi publicada.

## Preparação da v1.1.0 — Refinamento visual

- Navegação e estilos compartilhados entre atendimento e administração, com página ativa e menu móvel.
- Painel de filtros separado do título, tabelas com rolagem acessível e histórico adaptado a telas pequenas.
- Cores, espaçamentos, foco de teclado, rótulos e controles de senha refinados; textos ajustados para português brasileiro.
- Auditoria e capturas fictícias em `docs/auditoria-visual.md`. Sem migrações de banco de dados.

## Preparação da v1.1.0 — Encaminhamento automático por categoria

- Regras administráveis em Gerenciar Equipes, com destinos iniciais para Rede, Acessos, Hardware, Software e Outros.
- Novos chamados do portal e do Django Admin seguem a regra aplicável; destinos inativos ou sem técnico ativo e regras ausentes/desativadas usam a triagem. Não atribui técnico automaticamente.
- Configuração e decisões auditadas, com controle de versão das regras. Migração 0016 não reclassifica chamados nem recria equipes renomeadas.
- Chamados existentes e transferências manuais preservados; nenhuma tag de release publicada.

## Preparação da v1.1.0 — Atendimento por equipes

- Chamados vinculados a equipes; novos registros entram na triagem N1. Migração 0015 preserva o histórico e inclui técnicos ativos já responsáveis na equipe inicial.
- Filas, detalhes, comentários, anexos, indicadores e Django Admin respeitam o escopo de acesso por equipe, mantendo o acesso do solicitante aos próprios chamados.
- Coordenadores distribuem na origem e transferem para equipes ativas, com responsável opcional, motivo e auditoria; administradores têm visão geral.
- Versão de atribuição protege contra edição antiga. Remoção de responsáveis com pendências e desativação de equipes com chamados ativos são bloqueadas; triagem permanece ativa.
- Filtros por equipe e contagem de pendências na gestão; nenhuma tag de release publicada.

## 2026-11-03 — Idioma padrão em português do Brasil

- Definido pt-br como idioma padrão do Django, corrigindo a duração da última interação e demais mensagens traduzíveis do framework. O fuso horário permanece inalterado.
- Regressão valida a exibição de “1 dia, 23 horas atrás” na fila com o idioma padrão real da aplicação.

## 2026-11-03 — Última interação e fila por inatividade

- Comentários e soluções registram a última interação do chamado na mesma transação; salvamentos administrativos não sobrescrevem essa informação.
- Fila mostra data e tempo desde a última interação e permite ordenar por interações recentes ou por chamados ativos sem interação há mais tempo, preservando filtros e paginação.
- Migração 0012 preenche o histórico com datas já registradas de abertura, comentários e encerramento, sem criar auditoria retroativa.

## Preparação da v1.1.0 — Cadastro de equipes

- Área Gerenciar Equipes no menu administrativo, com pesquisa, paginação, cadastro, integrantes, coordenadores e ativação/desativação.
- Migração 0013 cria as seis equipes aprovadas, incluindo Suporte Especializado — N2, sem atribuir usuários ou chamados automaticamente.
- Coordenadores devem ser integrantes; seleção restrita a técnicos ativos, alterações auditadas e proteção contra sobrescrita de edição antiga.
- Django Admin disponível para consulta. Vínculo de chamados, filas e permissões por equipe ficam para a próxima etapa; nenhuma tag de release publicada.

## 2026-11-03 — Consultas do dashboard

- Indicadores e categorias agrupados em uma agregação; tempo médio de resolução calculado no banco, preservando o fallback para a última atualização.
- Ranking agrupado por técnico, incluindo integrantes sem resoluções, e solicitantes carregados junto dos cinco chamados recentes.
- Testes verificam filtros, permissões, resultados e cinco consultas por página mesmo após ampliar equipe e volume de chamados. Nenhuma mudança de interface ou migração.

## 2026-11-03 — Redistribuição administrativa de chamados

- Administradores podem transferir chamados ativos para técnicos ativos com motivo obrigatório, registrando responsáveis anterior/novo e ator na auditoria.
- Telas de transferência desatualizadas não sobrescrevem outra atribuição; falha no registro de auditoria reverte a transferência.
- Desativação e retirada do papel de técnico são bloqueadas com pendências; edição de colaboradores mostra links para redistribuição. Chamados concluídos preservam seus responsáveis.
- Campo técnico somente leitura no Django Admin; recuperação de chamados de técnicos inativos disponível no portal.

## 2026-11-03 — Limitação de tentativas no Django Admin

- Login administrativo agora compartilha com o portal o limite por conta/IP e por IP, sem renovar a cota ao alternar as rotas.
- Preservados CSRF, formulário e permissões padrão do Django Admin; respostas 429 incluem Retry-After e não são cacheadas.
- Testes cobrem expiração, contadores compartilhados, cabeçalhos de IP forjados, login válido e recusa de contas sem acesso.
- MFA permanece pendente; documentados os requisitos para proteger também sessões iniciadas no portal/Google e recuperação de acesso.

## 2026-11-02 — Completude dos anexos nos backups

- Criação, verificação e restauração agora cruzam referências de anexos de chamados e comentários com os arquivos copiados, além dos hashes e integridade SQLite.
- Backups incompletos são recusados; uma instalação sem anexos continua aceitando raiz de uploads inexistente. Cópias parciais de criação são removidas sem alterar a origem.
- Testes de regressão cobrem anexos ausentes, manifesto coerente mas incompleto, restauração e referências inválidas.

## 2026-11-01 — Preparação portátil de homologação

- Docker com Gunicorn sem privilégios e filesystem somente leitura; Caddy com HTTPS e volumes separados. Nenhum serviço externo contratado.
- IP real do cliente aceito somente de proxies explicitamente configurados.
- Variáveis SMTP e rejeição de configuração TLS/SSL conflitante.
- Backup/restauração de SQLite, uploads e auditoria para destino novo, com manifesto de hashes e validação de integridade. Exige escritores parados.
- Teste isolado Docker/HTTPS/restauração executado com sucesso e incorporado ao CI; documentação de domínio, OAuth, SMTP e cópias externas privadas.
- Dependências de execução incluem Gunicorn; lockfile e auditoria atualizados.
- 78 testes Django; OAuth/SMTP e HTTPS públicos aguardam infraestrutura e credenciais do operador.


## 2026-11-01 — Instalação reproduzível, CI e perfil de produção

- Python 3.12 registrado e dependências diretas/lockfile com hashes versionados.
- Django atualizado para 6.0.9 e sqlparse para 0.6.1; auditoria do lockfile final sem vulnerabilidades conhecidas reportadas. IDs anteriores documentados em docs/dependencias.md.
- Workflow GitHub Actions com testes, checks, migrações pendentes, produção, estáticos e auditoria de dependências semanal.
- Removida chave fixa do código atual; desenvolvimento usa chave local ignorada e produção exige configuração explícita, HTTPS e cookies seguros.
- Uploads e banco não podem ficar nos estáticos públicos pelo perfil de produção. HSTS em subdomínios/preload não é habilitado automaticamente.
- Configurações Allauth obsoletas substituídas.
- 67 testes aprovados; instalação validada em venv vazio com hashes. Sem implantação pública ou validação de infraestrutura/OAuth real.


## 2026-11-01 — Correção de autoria Git

- Configurada a identidade oficial sonmook (e-mail noreply do GitHub) para novos commits neste repositório.
- Corrigidos autor e committer dos quatro commits publicados nesta sessão, preservando suas árvores de arquivos e datas.
- Identificadores anteriores passam a corresponder a: 0afd790 → 39bd724; 3900bda → bbd7aae; f610cd2 → 2fa45df; 50a9c2c → cab0215.
- Referências aos identificadores anteriores nas entradas históricas foram mantidas como registro da publicação original.


## 2026-11-01 — Preservação de histórico e auditoria

- Exclusão de usuários com vínculos de atendimento/auditoria agora é protegida; desativação preserva os dados.
- Chamados e comentários não podem ser excluídos no Django Admin; chamados finalizados e comentários existentes não podem ser alterados por essa interface.
- Trilha de alterações com data, ator, origem, status, responsáveis e dados administrativos; conteúdo pessoal e senhas não são armazenados na trilha.
- Consulta da auditoria restrita a superusuários e somente leitura no admin.
- Registros de criação/edição/exclusão dos modelos acompanhados e de grupos/permissões de usuários; atualizações condicionais da atribuição têm registro explícito.
- Corrigida duplicação de registros de modelos no admin introduzida no commit anterior, que impedia a inicialização.
- Adicionadas 14 regressões de histórico/auditoria; suíte completa com 62 testes.
- Migração necessária: 0011_preservar_historico_auditoria. Sem reconstrução retroativa de eventos.


## 2026-11-01 — Autenticação, administração e SLA

- Cadastro administrativo aplica os validadores de senha com os dados do usuário.
- Proteção contra desativação/rebaixamento do último administrador ativo na aplicação e no Django Admin; exclusão de administradores ativos é bloqueada no admin.
- Login local limitado no banco: 10 POSTs por conta/IP e 50 por IP em janelas fixas de 15 minutos; resposta 429 com Retry-After.
- Login local renderiza mesmo sem configuração Google.
- SLA histórico compara encerramento ao prazo (igualdade conta dentro); Fechado é terminal nas métricas, ranking e interface.
- Registros sem datas são identificados sem classificação inventada; TMR legado usa data de atualização como fallback.
- 48 testes aprovados. Migração necessária: 0010_limitar_login.


## 2026-11-01 — Anexos privados e acesso restrito

- Downloads de anexos agora verificam o acesso ao chamado e são entregues como arquivos para baixar, sem cache compartilhado.
- Removida a exposição direta de uploads pela rota de mídia em desenvolvimento.
- Uploads de abertura, comentário e resolução limitados a PNG, JPEG e PDF de até 10 MB, com verificação básica de assinatura.
- Adicionado link privado para o anexo inicial do chamado e feedback de erros nos formulários de chamados.
- Fechado o cadastro público local e social; administradores continuam cadastrando usuários. Contas Google já vinculadas mantêm seu fluxo de login.
- Ativação e bloqueio de usuários passam a exigir POST e CSRF.
- Adicionadas 15 verificações de segurança, totalizando 33 testes aprovados.
- Migração necessária: `python manage.py migrate` (0009_validar_anexos).
- Implantação: manter MEDIA_ROOT privado, sem alias público no servidor ou bucket. A validação básica de assinatura não substitui antivírus. OAuth real e infraestrutura de produção não foram retestados.

## 2026-11-01 — Permissões e encerramento de chamados

- Restringido acesso dos clientes aos próprios chamados.
- Ações de atendimento protegidas por permissões no servidor.
- Encerramento exige técnico responsável e solução preenchida.
- Bloqueadas novas interações em chamados finalizados e encerramento por alteração direta de status.
- Ações de assumir e devolver usam POST com CSRF; atribuição usa atualização condicional.
- Adicionados 18 testes de regressão, todos aprovados.
- Integrado à main no commit `0afd790`.
