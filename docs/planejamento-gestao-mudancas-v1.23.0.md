# Planejamento da v1.23.0 — execução, encerramento e comparação de mudanças

**Data:** 11/12/2026. **Situação:** proposta para revisão, sem implementação. Código, Release e instalação local permanecem na **v1.22.0**. Este PR registra a exploração que fundamenta o plano e propõe as quatro melhorias MEL-M05–08; não atualiza o Docker nem publica uma versão.

[Documentação](README.md) · [Progresso](progresso.md) · [Guia atual](gestao-mudancas.md) · [Exploração de origem](relatorios/v1.22.0-exploracao-mudancas-2026-12-10.md) · [Evidências](relatorios/evidencias/v1.22.0-exploracao-mudancas-2026-12-10.json)

## Objetivo, base e limites

Orientar o início da intervenção, os fatos exigidos por cada ação e o encerramento, além de permitir comparar duas revisões do plano sem perder autorização, independência ou histórico. As **quatro melhorias** compõem a entrega funcional proposta, incluindo a comparação que tinha prioridade sugerida P3 na exploração.

Base funcional: [v1.22.0](https://github.com/sonmook/portal-chamados/releases/tag/v1.22.0), commit [`6100a2f378b0b2fbf9acc232d2529b9d312d3945`](https://github.com/sonmook/portal-chamados/commit/6100a2f378b0b2fbf9acc232d2529b9d312d3945). A exploração de 10/12 utilizou sete contas fictícias e outro projeto Docker/PostgreSQL: 18 pontos, cinco mudanças finais, seis revisões/decisões e 38 eventos conferidos. Os dados relacionados e a instalação original ficaram preservados.

Base documental: `d1687c66c819b0370c40c2eff1414cddfdec947e`, do [PR #91](https://github.com/sonmook/portal-chamados/pull/91), que a API ainda apresentava aberto na preparação deste plano, com sete checks aprovados. O PR de planejamento parte da branch documental para manter os diffs separados; antes de integrar na main, confirmar o merge do #91, ajustar a base do novo PR e resolver conflitos se houver. Este registro não declara um merge ainda não confirmado.

Os **774 testes PostgreSQL e 43 cenários Chromium** pertencem à atualização de 07/12, registrada no [relatório Windows](relatorios/v1.22.0-windows-2026-12-07.md). Os 18 pontos pertencem à exploração de 10/12. Nenhuma dessas contagens representa validação executada da v1.23.0.

| Melhoria | Origem observada | Resultado proposto |
| --- | --- | --- |
| MEL-M05 — prontidão para iniciar | EXP23-05: a opção de início aparece antes da janela; o envio é recusado | Condições e janela explicadas antes de enviar, com revalidação transacional |
| MEL-M06 — ação orientada | EXP23-10/12/13/14: cinco relatos/checkbox genéricos e pendências em envios sucessivos | Requisitos por ação, preparação sem gravação e pendências agregadas sobre os valores efetivos |
| MEL-M07 — encerramento claro | EXP23-13/14: finais Revertida/Falhou mostram fim da execução “Ainda não registrado” | Resumo de resultado e marcos com significado correto, sem alterar datas armazenadas |
| MEL-M08 — comparação de revisões | EXP23-06: comparar as revisões 1 e 2 exige abrir dois blocos e conferir manualmente | Consulta de duas revisões congeladas, com diferenças e autorização atual |

## MEL-M05 — condições para iniciar

No detalhe de uma mudança Aprovada, apresentar as condições atuais de início com **versão, instante de avaliação do servidor e fuso de São Paulo**. Distinguir janela ainda não aberta, aberta e encerrada, usando `início <= agora < fim`. Mostrar também pendências de autorização vigente, equipe, executor e referências. Uma aprovação histórica, sozinha, não torna o início possível.

Separar **condições da mudança** da **permissão de quem consulta**: o plano pode estar apto, mas somente o executor atual autorizado recebe a ação de iniciar. Não revelar candidatos, dados de outras equipes ou links de correção sem permissão. A opção de início fica indisponível e explicada quando houver impedimento; as demais ações preservam suas regras.

A consulta e a atualização da avaliação são somente leitura. Ao abrir ou reabrir a página, recalcular no servidor; sem JavaScript, recarregar a avaliação deve permitir perceber a abertura da janela. Não depender de contagem regressiva nem de relógio do navegador, não iniciar automaticamente e não transformar a consulta em reserva de autorização.

Reunir o diagnóstico e as regras de início em avaliação compartilhada com a transição. O POST revalida acesso, executor, aprovação, referências e horário **depois dos bloqueios necessários**, com um instante único para a decisão. Expiração ou perda de elegibilidade após a consulta deve impedir o início sem criar execução, participante, evento ou incremento parcial. Preservar a ordem de bloqueios existente e a recusa por versão antiga.

## MEL-M06 — requisitos conforme a ação

Explicar os requisitos da ação escolhida antes de registrá-la. Manter a opção inicial vazia e distinguir duas intenções no formulário: **preparar a ação**, sem gravação, e **registrar a ação**, com validação e transição. A preparação por POST com CSRF permite operar sem JavaScript e preserva ação, motivo, relatos, confirmações e versão recebidos, inclusive textos ainda inválidos. Não exigir todos os relatos ou o motivo completo apenas para apresentar a orientação.

A intenção de preparar não pode chamar o serviço de transição, salvar relatos, criar eventos ou renovar a versão. Registrar exige intenção explícita; uma intenção ausente/desconhecida é recusada sem gravar. Formulários antigos ainda abertos devem pedir revisão/reenvio, sem presumir uma ação. Atualizar os POSTs dos testes e roteiros para o contrato explícito na entrega funcional. Acesso e escolha de ação são revalidados tanto na preparação quanto no registro; versão divergente conserva HTTP 409 e o preenchimento recebido.

A orientação e a validação do registro usam uma definição compartilhada dos requisitos. A avaliação considera **valores efetivos**: relatos salvos mais os valores recebidos, conforme a semântica atual. Campo ausente ou vazio não apaga relato salvo; texto só com espaços continua inválido quando enviado como relato, e os limites atuais permanecem. Trocar a ação não limpa campos, confirmações ou motivo; uma ação só grava quando o usuário registra explicitamente.

| Ação | Requisitos que já existem e devem ser explicados/preservados |
| --- | --- |
| Todas | Acesso e ação permitidos, versão atual e motivo/parecer válido |
| Aprovar revisão | Parecer, independência, janela de aprovação e executor/referências elegíveis; ciência se houver irreversibilidade. Reprovar não passa a exigir essa ciência |
| Submeter / iniciar | Avaliações de prontidão próprias, autorização e revalidação das regras atuais |
| Salvar relato | Relatos opcionais válidos; sem mudança efetiva, preservar o comportamento sem novo evento/versão |
| Enviar para validação | Relato efetivo do que foi executado; não exigir confirmação de sucesso |
| Aceitar e concluir | Execução e validação efetivamente registradas, confirmação explícita e aceite independente |
| Iniciar reversão / contingência | Permissões e motivo atuais; não tornar relato de execução uma nova obrigatoriedade para esta ação; registrar a participação conforme a regra existente |
| Aceitar restauração e encerrar | Validação, relato da restauração, confirmação explícita e aceite independente; não criar exigência nova de relato de execução |
| Encerrar como falha | Execução, validação, impacto residual e encaminhamento; relato de reversão quando a situação for Em reversão. Não exigir confirmação de sucesso/restauração |

Os demais relatos que hoje podem ser registrados continuam opcionais e acessíveis em área complementar. Orientar os campos relevantes sem excluir silenciosamente valores aceitos pelo fluxo atual. Confirmação de resultado e ciência só são anunciadas como exigidas nas ações correspondentes. Eventual melhoria com JavaScript é complementar; orientação, erros, foco e envio por teclado devem funcionar também sem ele.

Na gravação, reunir as pendências verificáveis dos campos efetivos antes de salvar a execução. Usar o mesmo avaliador no serviço de domínio para que POST direto não contorne o formulário. Recusas de permissão/versão não podem divulgar diagnósticos privados. Preservar transações e a regra de que participante da execução não aceita seu próprio resultado; não mudar as regras para reduzir o formulário.

## MEL-M07 — resultado e marcos temporais

Apresentar resumo com situação, revisão autorizada, início, participantes, resultado, data de encerramento e responsável pelo aceite, quando esses dados existirem. Cancelada sem execução deve ser apresentada como tal; não criar execução apenas para completar o resumo.

O campo atual `fim_execucao` é preenchido ao **enviar para validação**, não em todo caminho final. A proposta é esclarecer sua apresentação como marco de envio para validação, preservando o valor armazenado e o comportamento da transição. Início da reversão e encerramento permanecem marcos distintos, vindos de `reversao_iniciada_em` e `concluido_em`. Uma mudança Revertida/Falhou com data de encerramento não deve parecer em andamento por não ter marco de envio à validação.

Para um marco ausente, usar indicação contextual de **não registrado**, sem afirmar que um fato ocorreu ou não ocorreu. Nos finais, não apresentar ausência como pendência de execução. Dados legados sem data/autor devem continuar consultáveis com sua limitação explícita. Não derivar datas de `atualizado_em`, não usar a data do evento como substituto silencioso e não preencher os nulos antigos. Preservar instantes/microssegundos no banco e exibir datas/fuso coerentes na interface.

## MEL-M08 — comparar duas revisões congeladas

Adicionar consulta de comparação no contexto de uma mudança acessível. Selecionar duas revisões **da mesma mudança**, pelos números, inclusive revisões fora da página atual do histórico. Sem seleção, sugerir as duas mais recentes quando existirem; com zero ou uma revisão, explicar por que ainda não há par, sem criar snapshots.

Comparar campos do plano em lista permitida, com rótulos legíveis e textos escapados. Usar somente os valores de `RevisaoMudanca.plano` e metadados já capturados; não consultar o plano atual como se fosse um valor antigo. Identificar claramente cada coluna pela revisão selecionada; inverter a seleção inverte as colunas, e selecionar a mesma revisão informa ausência de diferenças.

Preservar textos e quebras de linha. Normalizar apenas representações conhecidas, como datas válidas que indicam o mesmo instante, exibidas no fuso de São Paulo. Diferenciar campo existente vazio de chave ausente: na ausência ou no formato legado inválido, indicar comparação indisponível para aquele campo, sem inventar valor nem classificar a falta como alteração comprovada. Ignorar chaves desconhecidas, sem despejar JSON ou chaves internas.

Equipe/executor históricos usam nomes registrados no snapshot, sem reconstruir o passado a partir do cadastro atual. Referências respeitam a mesma política do detalhe: PRB sem acesso atual fica indisponível, sem expor ID/título/link ou diferença de conteúdo oculto. Ativos conservam os rótulos históricos já permitidos, com detalhes/link condicionados ao acesso atual. Não gerar indicadores de adição/remoção de referências privadas comparando identificadores ocultos.

A consulta é GET, privada e sem cache compartilhado. Validar primeiro o acesso atual à mudança, depois o par; parâmetros inválidos devem ser tratados sem 500, e revisão alheia não pode ser usada para consultar outra mudança. Nenhuma seleção ou comparação altera revisões, decisões, notas, autores, planos, eventos ou versões. Não criar exportação de plano, armazenamento de rascunhos ou comparação integral de versões do rascunho.

## Preservação e fronteiras da entrega

Expectativa de implementação **sem migração, dependência nova, alteração de Compose ou de `.env`**. As quatro melhorias usam dados e serviços existentes, com consultas novas e validação/apresentação compartilhadas. Necessidade de mudança estrutural exige rever o desenho antes de incluí-la; não introduzir backfill ou regravação do histórico como ajuste de apresentação.

Continuam fora: execução automática, novos estados, reabertura/exclusão de finais, aprovação múltipla/emergencial, autoaprovação, anexos de mudanças, notificações/integrações externas, alteração de SLA/PRBs/ativos, acesso de outros testadores e preparação operacional. Este plano não muda contas ou permissões da instalação.

Pontos de partida: [serviços e bloqueios](../helpdesk/mudancas.py), [formulários](../helpdesk/forms_mudancas.py), [consultas e autorização](../helpdesk/views_mudancas.py), [modelos](../helpdesk/models_mudancas.py), [detalhe](../helpdesk/templates/helpdesk/mudancas/detalhe.html), [rotas](../helpdesk/urls.py) e [roteiro Chromium](../scripts/validar_fluxo_mudancas.py). Modelos e migrações são referências para compatibilidade, sem mudança prevista.

## Critérios de aceite propostos

| ID | Melhoria | Critério verificável |
| --- | --- | --- |
| AC23-01 | M05 | Detalhe Aprovada mostra condições de início, versão, instante do servidor e fuso, separando janela futura, aberta e encerrada |
| AC23-02 | M05 | Fronteiras respeitam `início <= agora < fim`; consulta e passagem do tempo não iniciam, reservam ou gravam nada |
| AC23-03 | M05 | Somente executor atual autorizado pode iniciar; impedimentos são explicados sem links/conteúdo indevidos, mantendo outras ações permitidas |
| AC23-04 | M05 | Diagnóstico e POST compartilham regras; perda de aprovação/elegibilidade/equipe/referência após GET é revalidada sob bloqueios |
| AC23-05 | M05 | Expiração durante espera de bloqueio é recusada pelo instante da decisão; não cria execução, participante, evento ou versão parcial |
| AC23-06 | M05 | Recarregar a avaliação sem JavaScript permite reconhecer abertura/expiração; ação indisponível e orientação funcionam por teclado |
| AC23-07 | M06 | Preparar e registrar têm intenções distintas; preparar não exige textos completos e nunca chama gravação/transição |
| AC23-08 | M06 | Preparação e troca de ação preservam motivo, cinco relatos, confirmações, valores inválidos e versão, sem persistir textos em URL ou armazenamento do navegador |
| AC23-09 | M06 | Cada ação explica os requisitos da matriz atual; não exige confirmação de sucesso para validar/falhar nem ciência para reprovar |
| AC23-10 | M06 | Pendências dos valores efetivos são reunidas antes de salvar; vazio não apaga relato salvo, espaços inválidos/limites continuam tratados e salvar sem mudanças não cria evento |
| AC23-11 | M06 | Ausência/forja de intenção, ação não autorizada e POST direto não gravam; versão antiga conserva HTTP 409 e o preenchimento, sem renovação silenciosa |
| AC23-12 | M06 | Aceite continua independente de todos os participantes, inclusive após passagem/reversão; recusas deixam estado, relatos, participantes, versões e eventos idênticos |
| AC23-13 | M06 | Orientação e envio funcionam sem JavaScript, por teclado e no celular; campos complementares permanecem acessíveis e textos são escapados |
| AC23-14 | M07 | Concluída, Revertida e Falhou mostram resultado, aceite e data de encerramento disponíveis; Cancelada sem execução não ganha execução fictícia |
| AC23-15 | M07 | `fim_execucao` é apresentado como envio para validação; começo da reversão e encerramento são marcos distintos, sem alterar sua gravação |
| AC23-16 | M07 | Finais que foram diretamente para reversão/falha não parecem pendentes por data de envio à validação ausente |
| AC23-17 | M07 | Legados com datas/autores nulos continuam consultáveis, sem inferência/backfill; instantes/microssegundos armazenados permanecem idênticos |
| AC23-18 | M07 | Resumo é somente leitura e preserva acesso, relatos, participantes e restrição dos finais |
| AC23-19 | M08 | Comparação seleciona duas revisões da mesma mudança, inclusive além da página atual; zero/uma revisão recebem orientação sem escrita |
| AC23-20 | M08 | Campos conhecidos mostram rótulos e diferenças entre snapshots; mesma revisão não difere e ordem inversa identifica corretamente as colunas |
| AC23-21 | M08 | Datas equivalentes representam igualdade; textos/quebras de linha são preservados; chave ausente e legado inválido não viram valor antigo inventado nem diferença comprovada |
| AC23-22 | M08 | Equipe/executor usam metadados históricos existentes; chaves internas/desconhecidas e HTML não são expostos ou executados |
| AC23-23 | M08 | PRBs sem acesso são redigidos sem diferenças de IDs ocultos; ativos mantêm apenas a política histórica vigente e links atuais autorizados |
| AC23-24 | M08 | Perda de acesso, outra equipe, solicitante, conta inativa e revisão alheia não recebem conteúdo; entrada inválida não causa 500 nem amplia consultas |
| AC23-25 | M08 | GET de comparação, seleção e paginação não alteram qualquer registro/versão/evento; consultas carregam somente os planos selecionados, sem N+1 por linha de campo |
| AC23-26 | Geral | Código/modelos não apresentam migração pendente e não exigem nova configuração/dependência; VERSION/Release só mudam na entrega funcional |
| AC23-27 | Geral | Ensaio isolado de atualização compara todas as tabelas, metadados, sequências e arquivos anteriores; leitura/diagnósticos não geram efeitos e backup/recuperação não alteram a origem |
| AC23-28 | Geral | Regressões SQLite/PostgreSQL, concorrência, roteiros anteriores e novos, recuperação, interface e exportações passam com revisão/backend/contagens reais e limpeza confirmados |

## Testes previstos para a implementação

### Domínio, HTTP e formulários

- M05: antes/no início/antes do fim/no fim/depois da janela, instante único, aprovação histórica inválida, aprovador revogado, executor/equipe/referência alterados, estados/papéis e POST direto. Conferir igualdade de estado, execução, participantes e eventos nas recusas.
- M06: preparar/registrar/intenção ausente ou forjada, todas as ações da matriz e combinações de pendências, valores efetivos salvos versus vazios/espaços, textos longos/HTML/quebras de linha, confirmações específicas, nenhum evento em preparação/no-op, perda de autorização e versão antiga. A agregação não pode modificar permissões nem esconder erros de limite/normalização.
- M07: finais de sucesso, reversão, falha direta e falha após reversão, caminhos com/sem envio para validação, cancelamento sem execução e dados legados nulos. Conferir rótulos, horários e ausência de alterações no banco.
- M08: duas revisões com campos iguais/diferentes, mesma revisão, ordem inversa, datas equivalentes, chave vazia/ausente/inválida/desconhecida, HTML e textos longos; zero/uma/mais de vinte revisões; par de outra mudança, parâmetros inválidos, transferência/revogação de acesso e referências redigidas. Não reconstruir nomes antigos a partir de usuários/equipes atuais.

### Disputas PostgreSQL

Usar conexões distintas e sincronização determinística. Manter os testes existentes e acrescentar disputas entre avaliação/início e revogação de aprovador/executor ou transferência de referência; janela que expira enquanto a transação aguarda bloqueio; preparação/registro versus passagem de executor e outra atualização. Verificar resultados válidos de cada ordem, sem evento/execução duplicados, escrita parcial, renovação silenciosa de versão ou mudança na ordem de bloqueios. Teste ignorado em SQLite não comprova execução PostgreSQL.

### Navegador e recuperação

Acrescentar quatro cenários MUD, em SQLite e PostgreSQL, preservando MUD-01–14 e os outros módulos:

| Caso proposto | Percurso e evidência esperados |
| --- | --- |
| MUD-15 — prontidão de início | Janela futura/aberta/encerrada, orientação e opção indisponível; atualização sem JavaScript; POST após revogação/expiração recusado sem efeitos |
| MUD-16 — ação orientada | Preparação sem gravação, troca de ação sem perder valores, pendências agregadas, salvar relato/validar/concluir/restaurar/falhar, conflitos e independência após passagem |
| MUD-17 — encerramento | Sucesso, reversão, falha e cancelamento com marcos corretos, nulos legados e finais sem ações; comparação de inventário antes/depois das consultas |
| MUD-18 — revisões | Escolher par além da página atual, visualizar diferenças reais, mesma revisão/inversão, escape e legados; revogação/transferência redige referências e impede acesso alheio |

Previsão de **18 cenários MUD e 47 no conjunto**: 21 de atendimento/inventário, oito de PRBs e 18 de mudanças. Atualizar orquestrador e verificadores somente na implementação; manter as três massas independentes, recuperação em cópia e evidência dos seis bancos temporários PostgreSQL criados/removidos. As contagens finais devem vir da execução, não de uma aprovação antecipada do plano.

Executar regressão completa PostgreSQL sem ignorados e SQLite em Linux/Windows, registrando separadamente os exclusivos de PostgreSQL. Conferir migrações, proteção de CSV, Excel/Open XML e regressão visual/acessibilidade dos novos controles em desktop/celular, teclado e sem JavaScript. Capturas novas devem ter revisão e origem próprias. A contagem de testes Django será a efetivamente executada; não fixá-la em 774.

## Sequência de entrega e preservação dos dados

1. Integrar a documentação anterior e revisar este planejamento. VERSION continua 1.22.0 neste PR; a implementação seguirá em branch/PR funcional próprios.
2. Implementar avaliação de início e requisitos de ação compartilhados, com testes de autorização, versão, atomicidade e bloqueios; depois aplicar a orientação progressiva no formulário.
3. Esclarecer resumo/marcos por leitura e implementar comparação autorizada dos dois snapshots, com cobertura de legados e sigilo.
4. Conferir ausência de migração/dependência/configuração nova e executar os testes previstos, novos casos e recuperação em massas temporárias. Ensaiar atualização sobre cópia fictícia da v1.22.0 com revisões, decisões, passagens, finais e arquivos anteriores; comparar tabelas/linhas/hashes, metadados Django, sequências e mídias.
5. Registrar resultados reais, revisões, backend, limites e capturas no PR funcional. Somente nessa entrega alterar VERSION, notas e índice para 1.23.0; acompanhar os checks e o fluxo existente de publicação após merge.
6. Após integração/publicação, preparar atualização local própria: confirmar tag/commit, projeto e montagens; manter o `.env` e os volumes existentes; pausar escritores e criar/verificar o backup com a imagem anterior **antes de trocar código/reconstruir**. Copiar o backup e conferir manifesto, lista exata e hashes, preservando a imagem anterior.
7. Reconstruir pelo inicializador oficial, conferir saúde/migrações/versão e executar `-ValidarCompleto` e `-HomologarNavegador` no ambiente previsto. Comparar novamente todas as tabelas/sequências/arquivos do inventário anterior após atualização e após validações. Sem migração esperada, exigir igualdade integral, incluindo metadados; registrar os totais reais, sem fixar a instalação nos 54/53/1 anteriores.
8. Não remover volumes, resetar banco ou restaurar sobre a origem para testar. Qualquer ensaio de recuperação usa destino novo e compatibilidade de código/banco/arquivos; conferir a cópia recuperada mantendo a origem intacta. Não publicar `.env`, seus hashes, dumps, nomes privados ou inventários completos do operador.

## Validação desta revisão documental

Esta revisão confere fontes, escopo das quatro melhorias, matriz de requisitos atual, critérios, testes propostos, links, tabelas, JSON sanitizado e hashes da exploração. Os relatórios/evidências históricos são incorporados sem reatribuição ou regravação. Código, modelos, migrações, dependências, workflows, VERSION, notas publicadas, Docker, `.env` e volumes da instalação não são alterados.

Os testes funcionais previstos acima não foram executados por este planejamento. O PR documenta uma proposta revisável e as evidências anteriores; não declara a v1.23.0 implementada, validada ou instalada.
