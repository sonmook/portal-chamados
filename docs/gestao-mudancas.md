# Gestão de Mudanças

[Documentação](README.md) · [Planejamento aprovado](planejamento-gestao-mudancas.md) · [Notas v1.21.0](releases/v1.21.0.md) · [Validação](relatorios/v1.21.0-2026-12-03.md)

O módulo registra intervenções normais planejadas por uma equipe. O portal conserva plano, autorização, fatos e aceite; a equipe realiza a intervenção nos equipamentos. Não há execução automática, agendamento de comandos, aprovação emergencial, anexos próprios ou aprovação por vários revisores neste MVP.

## Planejar e submeter

**Correção v1.21.1 em revisão no [PR #87](https://github.com/sonmook/portal-chamados/pull/87):** detalhe e fila verificam o executor ausente e apresentam “A definir”/“Sem executor”. O rascunho continua permitindo atribuição posterior; a submissão continua exigindo um executor elegível. [Testes e limites da revisão](relatorios/v1.21.1-2026-12-04.md). Publicação e atualização da instalação precisam de confirmação posterior.

Na navegação **Mudanças**, técnicos e administradores consultam a fila e criam um planejamento com título e equipe. O executor pode ser definido depois. Ao mudar a equipe no cadastro, carregue os executores antes de preencher o plano.

**Falha conhecida na v1.21.0, observada em 04/12/2026:** salvar sem executor pode impedir a apresentação do detalhe e da fila. Até a correção, atribuir um executor ao criar evita esse erro de apresentação. Para um rascunho já criado, a tela autenticada de responsabilidade em `/mudancas/<id>/distribuir/` permitiu atribuir um executor elegível e recuperar as telas. O responsável continua opcional na regra do rascunho; esse contorno não é a correção da falha. [Reprodução, contorno e melhorias propostas](relatorios/v1.21.0-exploracao-mudancas-2026-12-04.md).

Complete objetivo, escopo, impacto, risco e justificativa, início/fim planejados, planos de execução, validação e reversão. Os horários são apresentados no fuso de São Paulo. A submissão e a aprovação exigem início futuro. Se não houver reversão técnica, justifique a irreversibilidade e descreva a contingência no plano de reversão; o aprovador deverá confirmar ciência.

Relacione PRBs e ativos da mesma equipe durante o planejamento. Ativos baixados não podem ser acrescentados. Remover e reativar uma referência conserva seu histórico. Uma mudança não resolve PRBs, não altera chamados, SLA ou notificações e não movimenta o inventário.

## Aprovar uma revisão

Cada submissão congela uma revisão numerada do plano, equipe, executor e referências. A decisão pertence àquela revisão. Quem criou, executará ou participou da autoria do plano não pode aprová-lo, inclusive um administrador. É necessário outro coordenador atual da equipe ou administrador ativo. Sem uma conta independente elegível, a submissão é recusada.

A aprovação ou reprovação exige parecer. Notas internas não invalidam a autorização. Para mudar plano, equipe, executor, janela ou referências, retorne explicitamente ao planejamento; a autorização anterior fica invalidada e uma nova submissão será necessária. Revisões e decisões anteriores permanecem consultáveis.

## Executar e registrar o resultado

Somente o executor atribuído inicia, dentro de `início <= agora < fim`. O serviço confere novamente a decisão, a elegibilidade atual do aprovador/executor, a equipe e as referências. Uma aprovação expirada ou uma referência que mudou de equipe exige revisão do planejamento.

O executor registra o trabalho realizado e envia para validação. Um coordenador/administrador que não participou da execução registra a validação efetiva e confirma o resultado para concluir. O plano de validação, sozinho, não comprova sucesso.

Na reversão/contingência, registre motivo, procedimentos e resultado. **Revertida** exige restauração verificada e aceite independente. **Falhou** exige relato de execução, validação, impacto residual, encaminhamento e, quando aplicável, reversão tentada. Quem inicia reversão passa a integrar os participantes e não pode aceitar a própria restauração.

Durante a execução, a coordenação/administração pode passar o trabalho a outro executor elegível da mesma equipe, com motivo; o plano aprovado e todos os participantes são preservados. Não é possível mudar equipe ou escopo nessa fase. O vencimento da janela depois do início gera aviso, mas permite registrar fatos e finalizar. A passagem do tempo não altera registros por simples consulta.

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

A fila permite busca por número/título, situação, risco, equipe, executor e intervalo de início planejado. Contadores refletem mudanças, não revisões. O CSV administrativo exporta todo o recorte filtrado, inclusive fora da página atual, com BOM, separador `;` e neutralização de fórmulas. Planos, notas e textos de PRBs ficam fora da exportação inicial.

Uma tela antiga recebe conflito 409 e conserva o preenchimento para revisão. Reabra a mudança, confira o histórico e reaplique a intenção na versão atual. Não existe sobrescrita silenciosa nem duplicação de decisão/execução por reenvio.

## Atualizar e recuperar

**Instalação local confirmada em 04/12/2026:** v1.21.0 no Windows/Docker Desktop com PostgreSQL, configuração original reutilizada e dados/arquivo privado preservados após backup verificado. Foram aprovados 745 testes sem ignorados e os 39 cenários Chromium. O [registro da atualização](relatorios/v1.21.0-windows-2026-12-04.md) identifica o commit, os arquivos inspecionados e os limites desta validação.

A migração `0033_gestao_mudancas` é aditiva e não infere mudanças a partir de dados antigos. Faça backup de banco e arquivos compatíveis antes da atualização. Use o inicializador do seu perfil, confira as migrações e execute `-ValidarCompleto` e `-HomologarNavegador` no ambiente PostgreSQL de testes.

O orquestrador executa 21 casos de atendimento/inventário, oito de PRBs e dez de mudanças em três processos e massas independentes. Exige relatórios novos com a mesma versão/revisão/backend, recuperação verificada e limpeza das origens/cópias temporárias. Consulte os resultados reais no relatório da entrega; a existência do roteiro não comprova sua aprovação.

Reverter a migração apaga os novos registros de mudanças. Para recuperar uma instalação, use código, banco e arquivos compatíveis, em destino novo conforme os [procedimentos de backup](backup-postgresql.md). A restauração é validada sem alterar a origem.
