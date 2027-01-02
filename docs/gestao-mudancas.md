# Gestão de Mudanças

## Navegação e recuperação na v1.26.0

Ao transferir uma mudança para outra equipe, a confirmação aparece na fila quando sua conta deixa de ter acesso ao registro. Quem continua autorizado permanece no detalhe. A mensagem confirma a gravação sem revelar o conteúdo transferido.

Em **Reprovada**, confira o parecer da revisão atual no bloco **Retomar um plano reprovado**. Quem pode replanejar encontra o atalho para a ação. O atalho só navega: selecione **Retornar ao planejamento**, informe o motivo, prepare se necessário e confirme em **Registrar ação**. A seleção e o motivo já preenchidos são conservados. Sem essa permissão, o bloco orienta a consulta; dados históricos ausentes aparecem indisponíveis.

Na fila, **Condição da janela** oferece Todas as condições, Futura, Aberta, Encerrada e Informação indisponível. As quatro condições filtram somente mudanças **Aprovadas**; outros filtros continuam valendo. Uma combinação como Falhou + Aberta fica vazia. Início é inclusivo e fim exclusivo. O horário avaliado é o do servidor, em São Paulo. A exportação administrativa aplica o mesmo recorte completo, em seu próprio instante, mantendo o formato de dez colunas; atravessar a fronteira entre requisições pode mudar o resultado. Janela aberta não significa autorização ou prontidão completa.

No conflito de **Editar planejamento**, abra **Comparar rascunho e versão salva**. Os totais e os campos indicam Diferente, Igual ou Comparação indisponível. Os links levam aos campos do rascunho; valores inválidos continuam no formulário. Textos válidos são comparados com espaços e quebras recebidos, sem prever a normalização de um novo salvamento. Mesmo sem diferenças, a versão antiga continua recusada. Conserve os trechos úteis e reaplique manualmente em um formulário novo; consultar não salva nem renova a versão.

[Capturas reais](imagens/v1.26.0/README.md) · [Testes, critérios e limites](relatorios/v1.26.0-2026-12-26.md)

**Código publicado e instalado: v1.26.0**, conforme o plano do PR #101 e implementação no [PR #102](https://github.com/sonmook/portal-chamados/pull/102). A [atualização local de 02/01/2027](relatorios/v1.26.0-windows-2027-01-02.md) preservou os dados e registra a pendência do Pillow.

[Documentação](README.md) · [Plano v1.26.0](planejamento-gestao-mudancas-v1.26.0.md) · [Notas v1.26.0](releases/v1.26.0.md) · [Validações e limites](relatorios/v1.26.0-2026-12-26.md)

Este guia descreve a v1.26.0 publicada e instalada. [Implementação/CI](relatorios/v1.26.0-2026-12-26.md) e [atualização Docker/Windows](relatorios/v1.26.0-windows-2027-01-02.md) mantêm evidências próprias; os resultados funcionais não eliminam o bloqueio da auditoria do Pillow.

O módulo registra intervenções normais planejadas por uma equipe. O portal conserva plano, autorização, fatos e aceite; a equipe realiza a intervenção nos equipamentos. Não há execução automática, agendamento de comandos, aprovação emergencial, anexos próprios ou aprovação por vários revisores neste MVP.

## Planejar e submeter

**Correção v1.21.1 integrada no [PR #87](https://github.com/sonmook/portal-chamados/pull/87), publicada e instalada localmente em 06/12/2026:** detalhe e fila verificam o executor ausente e apresentam “A definir”/“Sem executor”. O rascunho continua permitindo atribuição posterior; a submissão continua exigindo um executor elegível. [Testes da correção](relatorios/v1.21.1-2026-12-04.md) · [Atualização Docker/Windows e limites](relatorios/v1.21.1-windows-2026-12-06.md).

Na navegação **Mudanças**, técnicos e administradores consultam a fila e criam um planejamento com título e equipe. O executor pode ser definido depois. Ao mudar a equipe, use **Carregar executores**: os demais campos permanecem preenchidos, sem gravação. Um executor elegível continua selecionado; se não for elegível, somente essa seleção é limpa com explicação. A ação funciona sem JavaScript; **Salvar planejamento/Salvar responsabilidade** é que grava e valida os dados. Isso também preserva o motivo e a versão na distribuição. O formulário não é recuperado automaticamente se você fechar ou abandonar a página.

**Histórico da falha na v1.21.0, observada em 04/12/2026 e corrigida na v1.21.1:** salvar sem executor impedia a apresentação do detalhe e da fila. Naquela versão, atribuir um executor ao criar evitava o erro; para um rascunho já criado, a tela autenticada `/mudancas/<id>/distribuir/` permitiu atribuir um executor elegível e recuperar as telas. Esse contorno não é necessário na v1.21.1; o responsável continua opcional no rascunho. [Reprodução e propostas de evolução](relatorios/v1.21.0-exploracao-mudancas-2026-12-04.md).

Complete objetivo, escopo, impacto, risco e justificativa, início/fim planejados, planos de execução, validação e reversão. Os horários são apresentados no fuso de São Paulo. A submissão e a aprovação exigem início futuro. Se não houver reversão técnica, justifique a irreversibilidade e descreva a contingência no plano de reversão; o aprovador deverá confirmar ciência.

Relacione PRBs e ativos da mesma equipe durante o planejamento. Ativos baixados não podem ser acrescentados. Remover e reativar uma referência conserva seu histórico. Uma mudança não resolve PRBs, não altera chamados, SLA ou notificações e não movimenta o inventário.

No detalhe em Planejamento, **Prontidão para submeter** reúne todas as pendências do plano salvo, com versão e horário da consulta. Campos, janela, equipe, executor, referências e aprovador independente são avaliados. Os links de correção aparecem somente para ações autorizadas. Salve alterações ainda abertas no formulário antes de conferir o checklist.

Enquanto houver pendências, a opção de submissão fica indisponível com explicação; outras ações conservam suas permissões. Quando estiver pronto, selecione a submissão e informe o motivo. A existência de aprovador elegível é informada sem listar contas ou reservar a decisão. O servidor revalida as regras e a versão ao receber o envio, inclusive se a janela ou o acesso mudaram após a consulta. A recusa não cria revisão/evento parcial.

## Recuperar um conflito no planejamento

Se outra edição ocorrer antes de salvar, o portal recusa a gravação e conserva o texto e a versão enviados. O resumo de erros permite voltar aos campos; recebe foco com JavaScript e usa âncora/links sem JavaScript. **Versão atual salva** mostra os valores persistidos, o registro, a situação e o instante da consulta, separadamente do rascunho.

Copie os trechos úteis antes de sair da página. Consulte a mudança atual em outra aba e, quando a situação e sua permissão permitirem, abra um formulário novo para reaplicar manualmente apenas o que fizer sentido. O GET novo recebe a versão atual; uma nova disputa continua sendo recusada. Consultar não salva, não reserva a versão e não renova o rascunho. Se a situação deixou de permitir edição, a página conserva o rascunho e oferece consulta sem Salvar. A perda de acesso é respeitada.

## Entender o impedimento de início

**Condições para iniciar** distingue problemas da revisão/decisão/plano, informações indisponíveis, elegibilidade atual do aprovador, equipe inativa e fim da janela. Quando a única causa é o tempo, a orientação é replanejar a janela; não corrigir a conta do aprovador. Mais de uma causa pode aparecer.

Uma janela futura pode manter a autorização, mas ainda impede iniciar. A avaliação usa um instante do servidor, mostra São Paulo e não reserva a execução. Atualizar é somente leitura; registrar o início confere novamente versão, autorização, janela e referências.

## Aprovar uma revisão

Cada submissão congela uma revisão numerada do plano, equipe, executor e referências. A decisão pertence àquela revisão. Quem criou, executará ou participou da autoria do plano não pode aprová-lo, inclusive um administrador. É necessário outro coordenador atual da equipe ou administrador ativo. Sem uma conta independente elegível, a submissão é recusada.

A aprovação ou reprovação exige parecer. Notas internas não invalidam a autorização. Para mudar plano, equipe, executor, janela ou referências, retorne explicitamente ao planejamento; a autorização anterior fica invalidada e uma nova submissão será necessária. Revisões e decisões anteriores permanecem consultáveis.

## Executar e registrar o resultado

Somente o executor atribuído inicia, dentro de `início <= agora < fim`. O serviço confere novamente a decisão, a elegibilidade atual do aprovador/executor, a equipe e as referências. Uma aprovação expirada ou uma referência que mudou de equipe exige revisão do planejamento.

**Condições para iniciar** mostra a versão, o horário São Paulo e todas as pendências atuais. **Atualizar avaliação de início** refaz a consulta, inclusive sem JavaScript. A consulta não reserva execução; uma janela que termina ou uma permissão que muda depois da consulta é conferida novamente ao registrar.

Escolha uma ação e use **Preparar ação**. Os requisitos obrigatórios são separados dos campos úteis. Em **Salvar relato sem alterar situação**, os cinco relatos ficam visíveis e opcionais; nas outras ações, os campos exigidos aparecem primeiro e os complementares continuam acessíveis. Preparar não grava e mantém os valores e a versão, sem exigir preenchimento completo.

**Registrar ação** agrega as pendências e efetiva a ação permitida. Após preparar ou receber erros, a âncora retoma a orientação/resumo, com links aos campos; com JavaScript, o foco também é ajustado. O conflito 409 conserva o preenchimento. Após gravar, a confirmação fica visível no conteúdo principal. Se os relatos não mudaram, a mensagem informa que nenhuma alteração foi necessária, sem criar evento ou versão.

Relato vazio conserva o salvo; texto com apenas espaços continua inválido quando enviado como relato. As confirmações seguem a ação: concluir/aceitar restauração exige confirmação explícita; falha não exige confirmar sucesso. A navegação por âncora e o fluxo de preparação/registro funcionam sem JavaScript.

O executor registra o trabalho realizado e envia para validação. Um coordenador/administrador que não participou da execução registra a validação efetiva e confirma o resultado para concluir. O plano de validação, sozinho, não comprova sucesso.

Na reversão/contingência, registre motivo, procedimentos e resultado. **Revertida** exige restauração verificada e aceite independente. **Falhou** exige relato de execução, validação, impacto residual, encaminhamento e, quando aplicável, reversão tentada. Quem inicia reversão passa a integrar os participantes e não pode aceitar a própria restauração.

Durante a execução, a coordenação/administração pode passar o trabalho a outro executor elegível da mesma equipe, com motivo; o plano aprovado e todos os participantes são preservados. Não é possível mudar equipe ou escopo nessa fase. O vencimento da janela depois do início gera aviso, mas permite registrar fatos e finalizar. A passagem do tempo não altera registros por simples consulta.

O resumo separa início real, **Envio para validação**, início de reversão e encerramento, com resultado e finalizador. Datas não registradas permanecem ausentes. Uma mudança revertida ou falha pode terminar sem envio para validação; isso não indica execução pendente. Cancelamento anterior à execução informa que não há execução a encerrar.

## Entender o aceite independente

A orientação aparece mesmo quando não existe formulário de ação. Executor anterior, sucessor e quem iniciou reversão continuam participantes e não podem dar aceite, inclusive quando são coordenadores ou administradores. Uma conta sem participação também precisa ter papel autorizado de coordenação da equipe ou administração; não basta escolher qualquer outra pessoa.

**Aceitar e concluir** exige Em validação; **Aceitar restauração e encerrar**, Em reversão; **Encerrar como falha** segue disponível nas situações já admitidas de execução, validação e reversão. Relatos e confirmação de resultado continuam obrigatórios. Outras ações legítimas permanecem disponíveis. Registros finais aparecem encerrados; dados ausentes de um legado são apresentados como indisponíveis, sem fabricar participantes ou aceite.

## Comparar revisões congeladas

No detalhe, **Comparar revisões** permite escolher duas revisões da mesma mudança, inclusive anteriores à página atual. As duas últimas são selecionadas inicialmente; mesma revisão e ordem inversa também são válidas. O quadro mostra valores e situação por campo: igual, alterado ou comparação indisponível. Use a rolagem horizontal da tabela no celular. **Todos os campos** é o padrão. **Diferenças e campos indisponíveis** mostra somente linhas alteradas ou sem dados comparáveis, mantendo esses rótulos distintos. Os totais globais não mudam e a quantidade mostrada é explícita. Um recorte vazio informa isso e permite voltar ao completo; seleção A/B, contexto e referências permanecem disponíveis nos dois modos, inclusive sem JavaScript.

Os valores do plano e os nomes de equipe/executor vêm do snapshot, sem reconstrução pelo cadastro atual. Cada coluna também apresenta submissão, situação da revisão e decisão preservada, com parecer e ciência disponíveis. Nomes de submetente/decisor são do cadastro atual e isso é explicitado; uma decisão Aprovada em revisão Invalidada não equivale à autorização vigente. Ausências de metadados são explicadas sem preenchimento artificial.

Datas equivalentes representam o mesmo instante. Campo ausente/inválido não é uma diferença comprovada; chaves desconhecidas não aparecem. PRBs respeitam acesso atual; ativos conservam rótulo histórico e link autorizado. Nenhuma consulta grava plano, evento, decisão ou versão. Com menos de duas revisões, a tela explica que ainda não há par disponível.

## Situações e acesso

| Situação | Próximos passos |
| --- | --- |
| Planejamento | Completar, distribuir, relacionar, submeter ou cancelar |
| Em aprovação | Aprovar/reprovar por conta independente, retirar ou cancelar |
| Aprovada | Iniciar na janela, replanejar ou cancelar antes de iniciar |
| Reprovada | Replanejar ou cancelar |
| Em execução | Relatar, enviar para validação, iniciar reversão ou encerrar como falha |
| Em validação | Aceite independente, reversão ou falha |
| Em reversão | Registrar tentativa e aceitar restauração ou falha |
| Concluída / Revertida / Falhou / Cancelada | Somente consulta; sem reabertura ou exclusão |

Solicitantes e contas inativas não recebem o módulo. Técnicos acessam suas equipes ativas; administradores consultam todas. Transferências retiram o acesso anterior. Referências a PRBs são redigidas em links atuais, revisões e eventos quando o leitor perde acesso. Ativos mantêm o rótulo histórico; detalhes e link atuais dependem de permissão.

Executores com mudanças pendentes não podem ser desativados, rebaixados ou removidos indevidamente da equipe. Equipes com pendências não podem ser inativadas. Redistribua primeiro pelo fluxo permitido. Os nove modelos são somente consulta administrativa no painel Django.

## Fila, CSV e conflitos

A fila permite busca por número/título, situação, risco, equipe, executor e intervalo de início planejado. Nas linhas Aprovadas, informa janela futura/aberta/encerrada/indisponível, horário São Paulo da avaliação e link às condições do detalhe. Janela aberta não garante autorização ou prontidão completa. Recarregar atualiza a condição sem iniciar nada. Contadores, ordenação e paginação preservam o recorte. O CSV administrativo conserva dez colunas, BOM, `;`, proteção de fórmulas e todo o filtro, inclusive fora da página; autorização vigente mantém seu sentido, sem filtro temporal novo.

Uma tela antiga recebe conflito 409 e conserva o preenchimento para revisão. Reabra a mudança, confira o histórico e reaplique a intenção na versão atual. Não existe sobrescrita silenciosa nem duplicação de decisão/execução por reenvio.

## Atualizar e recuperar

**Instalação local confirmada em 11/12/2026:** v1.24.0 no Docker/Windows com PostgreSQL, `.env` e volumes existentes reutilizados. Backup verificado com a imagem v1.23.0 antes da troca do código; mesmas 54 tabelas, 53 sequências e um arquivo privado após atualização e testes. Aprovados 826 testes sem ignorados e 51 cenários Chromium, incluindo MUD-19–22. [Registro, hashes e limites](relatorios/v1.24.0-windows-2026-12-11.md). A [atualização anterior da v1.23.0](relatorios/v1.23.0-windows-2026-12-11.md) permanece histórica.

A migração `0033_gestao_mudancas` é aditiva e não infere mudanças a partir de dados antigos. Faça backup de banco e arquivos compatíveis antes da atualização. Use o inicializador do seu perfil, confira as migrações e execute `-ValidarCompleto` e `-HomologarNavegador` no ambiente PostgreSQL de testes.

O orquestrador executa 21 casos de atendimento/inventário, oito de PRBs e 22 de mudanças, em três processos/massas independentes: 51 cenários. Exige relatórios novos com a mesma revisão/versão/backend, indicadores anteriores e os quatro de relatos/consulta, recuperação e limpeza das seis origens/cópias temporárias PostgreSQL. A existência do roteiro não comprova execução; consulte os resultados identificados no relatório da entrega.

Reverter a migração apaga os novos registros de mudanças. Para recuperar uma instalação, use código, banco e arquivos compatíveis, em destino novo conforme os [procedimentos de backup](backup-postgresql.md). A restauração é validada sem alterar a origem.

## Histórico e entrega v1.22.0

Eventos **Plano atualizado** apresentam os nomes dos campos efetivamente marcados, com autor/data. Chaves internas e valores antigos não são expostos; quando os marcadores não permitem identificar os campos, o histórico explica a limitação. Eventos legados são consultados sem regravação; salvar um plano idêntico continua sem criar evento/versão. Acesso, referências e paginação conservam suas regras.

O [plano aprovado no PR #89](planejamento-gestao-mudancas-v1.22.0.md) foi implementado no [PR #90](https://github.com/sonmook/portal-chamados/pull/90), publicado na [Release v1.22.0](https://github.com/sonmook/portal-chamados/releases/tag/v1.22.0) e [instalado no Docker local em 07/12/2026](relatorios/v1.22.0-windows-2026-12-07.md). Na v1.22.0, a comparação integral de valores/revisões permanecia fora do escopo. Implementação/CI e atualização local mantêm relatórios próprios.
## Exploração do ciclo e propostas posteriores

Em 26/12/2026, a v1.25.0 foi explorada com sete contas fictícias em ambiente separado. Seis mudanças finais, sete revisões, seis decisões e 48 eventos; recuperação de conflito, diagnóstico temporal, recorte de diferenças e orientação de aceite observados. A transferência feita pela origem foi gravada e retirou seu acesso, mas redirecionou para detalhe restrito com 404. Dados existentes e relacionados preservados. MEL-M17–20 fundamentam a proposta do [planejamento da v1.26.0](planejamento-gestao-mudancas-v1.26.0.md). [Percursos, propostas, evidências e limites](relatorios/v1.25.0-exploracao-mudancas-2026-12-26.md).

Em 11/12/2026, a v1.23.0 foi explorada com sete contas fictícias em ambiente separado: seis mudanças finais, sete revisões, seis decisões e 47 eventos conferidos. A instalação original e os relacionados permaneceram preservados. O registro originou MEL-M09–12: confirmação fiel ao salvar relato, posição/foco do formulário, contexto das revisões e condição da janela na fila. Ao salvar relato inalterado, foi reproduzida mensagem de inclusão no histórico sem evento novo. [Relatório, capturas e limites](relatorios/v1.23.0-exploracao-mudancas-2026-12-11.md). O registro conserva os achados anteriores à implementação descrita a seguir.

O [planejamento da v1.24.0](planejamento-gestao-mudancas-v1.24.0.md), integrado no PR #95, foi implementado no PR #96 com 32 critérios, MUD-19–22 e [validações próprias](relatorios/v1.24.0-2026-12-11.md). A versão foi publicada e [instalada localmente com preservação dos dados](relatorios/v1.24.0-windows-2026-12-11.md).

Em 10/12/2026, o assistente percorreu o ciclo completo com sete contas fictícias independentes, em banco e arquivos próprios. Cinco mudanças terminaram Concluída, Revertida, Falhou e duas Canceladas; seis revisões e 38 eventos foram conferidos. A passagem preservou participantes e relato; quem iniciou a reversão ficou impedido de aceitá-la. Instalação original e dados relacionados preservados. [Relatório e limites](relatorios/v1.22.0-exploracao-mudancas-2026-12-10.md).

O [planejamento da v1.23.0](planejamento-gestao-mudancas-v1.23.0.md), integrado no PR #92 à branch documental, foi implementado no PR #93 e levado à main pelo PR #91. A versão foi [publicada](https://github.com/sonmook/portal-chamados/releases/tag/v1.23.0) e [instalada no Docker local em 11/12/2026](relatorios/v1.23.0-windows-2026-12-11.md). Implementação/CI, ensaio fictício e atualização da instalação têm registros próprios; sem migração, dependência, nova configuração ou backfill.
