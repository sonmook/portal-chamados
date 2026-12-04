# Planejamento da Gestão de Mudanças — v1.21.0

**Data do plano:** 03/12/2026. **Situação atualizada em 04/12/2026:** planejamento aprovado no [PR #83](https://github.com/sonmook/portal-chamados/pull/83), implementação integrada no [PR #84](https://github.com/sonmook/portal-chamados/pull/84) e [publicada na v1.21.0](https://github.com/sonmook/portal-chamados/releases/tag/v1.21.0). A instalação Docker/Windows foi atualizada com dados preservados, 745 testes e 39 cenários aprovados; [registro local e limites](relatorios/v1.21.0-windows-2026-12-04.md). O comportamento implementado está no [guia](gestao-mudancas.md) e as evidências da implementação, no [relatório de 03/12](relatorios/v1.21.0-2026-12-03.md). A proposta original abaixo é preservada como referência histórica.

[Documentação](README.md) · [Progresso](progresso.md) · [Problemas/PRBs](problemas-prb.md) · [Inventário](inventario-ativos.md) · [Exploração local dos PRBs](relatorios/v1.20.0-exploracao-prbs-2026-12-03.md)

## Objetivo e ponto de partida

Registrar uma intervenção planejada, a autorização para executá-la, o que foi feito e o resultado da validação ou da reversão. A mudança terá identidade própria e poderá relacionar vários PRBs e ativos. Um PRB investiga uma causa; uma mudança controla uma intervenção; um chamado conserva seu atendimento individual.

Exemplo fictício: o PRB de instabilidade de Wi-Fi identifica uma configuração inadequada. Uma mudança propõe ajustar o ponto de acesso em uma janela definida, descreve riscos, verificações e reversão, recebe aprovação de outra conta elegível e registra o resultado. Concluir essa mudança não resolve automaticamente o PRB nem os chamados.

A base deste plano é a `main` em `d1a331be8e101fc372a73fa72e2ad28cf7923252`, após a integração do [PR #82](https://github.com/sonmook/portal-chamados/pull/82). A v1.20.0 foi integrada no [PR #81](https://github.com/sonmook/portal-chamados/pull/81). As [saídas Windows de 02/12](relatorios/v1.20.0-windows-2026-12-02.md) e a [exploração direta de 03/12](relatorios/v1.20.0-exploracao-prbs-2026-12-03.md) são evidências distintas; a segunda conferiu dois ciclos pela interface e não repetiu a regressão PostgreSQL.

O ambiente de desenvolvimento da próxima entrega continuará individual/local, com dados fictícios, uma empresa por instalação e compatibilidade SQLite/PostgreSQL. Hospedagem, acesso de outras pessoas e adoção operacional permanecem etapas futuras.

## Escopo da primeira entrega

- Mudanças normais, com uma equipe proprietária, responsável executor, impacto, risco justificado, janela e planos de execução, validação e reversão.
- Aprovação manual de uma revisão congelada do plano; uma decisão independente por submissão, com parecer e autoria.
- Execução registrada, validação, conclusão, reversão, falha e cancelamento com regras explícitas.
- Vínculos com vários PRBs e ativos, notas privadas, atribuição, transferência antes da execução e histórico das revisões/resultados.
- Fila, busca, filtros, contadores, CSV administrativo e consulta no Django Admin sem escrita.
- Autorização atual, controle de versão, auditoria, migração aditiva, recuperação e testes de concorrência e navegador.

Não serão incluídos mudanças emergenciais ou pré-aprovadas, CAB com votação/quórum, aprovações externas, calendário compartilhado com bloqueio de sobreposição, tarefas distribuídas entre equipes, execução remota de comandos, automações de infraestrutura, notificações/anexos próprios, SLA, CMDB ou Excel específico. Uma janela informa quando uma mudança pode começar; o sistema não agenda nem executa intervenções por conta própria. Evidências do MVP serão textuais e referências internas.

## Cadastro e planos

Os nomes de modelos abaixo são propostas de implementação. Os limites e condições devem aparecer tanto nos formulários quanto nos serviços; espaços em branco não satisfazem campos obrigatórios e nenhum texto será truncado silenciosamente.

| Informação | Regra proposta |
| --- | --- |
| Identificação | Número gerado pelo banco, apresentado como `MUD #123`; sem aproveitar números/ciclos de chamados ou PRBs |
| Título | Obrigatório, até 200 caracteres |
| Justificativa e objetivo | Até 10.000 caracteres; obrigatórios para submeter à aprovação |
| Escopo / serviço afetado | Até 4.000 caracteres; obrigatório para submeter, mesmo sem ativo ou PRB vinculado |
| Impacto previsto | Até 2.000 caracteres; incluir eventual indisponibilidade e pessoas/processos afetados |
| Risco | Baixo, Médio, Alto ou Crítico, com justificativa de até 2.000 caracteres; seleção explícita antes de submeter, sem cálculo ou certificação automática |
| Equipe | Ativa e obrigatória no cadastro; uma equipe proprietária por mudança |
| Responsável executor | Opcional no rascunho; obrigatório para submeter/iniciar. Técnico ativo integrante da equipe ativa ou administrador ativo identificado como executor |
| Janela planejada | Início e fim com fuso; início menor que fim. Datas locais apresentadas em `America/Sao_Paulo`, armazenadas como instantes com fuso |
| Plano de execução | Até 10.000 caracteres; etapas, pré-requisitos e verificação de backup quando aplicável |
| Plano de validação | Até 4.000 caracteres; resultado esperado e critérios objetivos de sucesso |
| Plano de reversão | Até 10.000 caracteres; gatilho para reverter, procedimento e como verificar a restauração |
| Justificativa de irreversibilidade | Excepcional, até 4.000 caracteres, com contingência e impacto residual; exigida quando não houver reversão técnica possível e visível ao aprovador |
| Notas internas | Até 10.000 caracteres por nota; autor/data, sem edição ou exclusão |
| Motivos / pareceres | Até 2.000 caracteres; obrigatórios em submissão, decisão, retirada, distribuição, transferência e transições |
| Execução e validação realizadas | Até 10.000 caracteres cada; fatos observados, responsáveis e datas reais; não copiar automaticamente os planos |
| Reversão realizada / impacto residual | Até 10.000 / 4.000 caracteres; conforme o desfecho, sem declarar restauração ou sucesso sem evidência |

O rascunho exige título e equipe; os demais campos podem ser preparados gradualmente. Submeter exige todos os planos, impacto, risco e justificativa, executor elegível e janela futura completa. A alternativa de irreversibilidade exige contingência preenchida e ciência explícita do aprovador naquela revisão; não dispensa o plano de validação nem cria execução emergencial.

O plano deve conter o critério para interromper a execução. Backup e reversão são procedimentos documentados: o MVP não cria nem testa automaticamente um backup de sistemas externos.

## Revisões e aprovação

Cada submissão cria uma revisão numerada com conteúdo imutável: cadastro material, equipe/executor, risco, janela, planos, referências e autores que editaram aquele plano. A versão de edição do registro é independente do número da revisão submetida. Voltar ao planejamento permite editar a cópia de trabalho; uma nova submissão cria outra revisão, mesmo quando reapresenta o mesmo texto.

Uma aprovação ou reprovação pertence a uma revisão específica e registra decisão, parecer, ator e data. Não é um campo booleano que possa ser reutilizado em planos posteriores. Retirada e invalidação são eventos próprios; preservam o conteúdo submetido e a decisão anterior. Deve existir no máximo uma decisão final por revisão, inclusive com envios concorrentes.

O aprovador será coordenador atual da equipe ou administrador ativo. Ele não poderá ser o criador, o executor previsto nem um autor de alteração do plano daquela revisão. A verificação vale também para administradores e acessos diretos às URLs. A submissão deve informar quando não existe nenhum aprovador independente elegível e permanecer no planejamento.

O uso individual local pode simular os papéis com contas fictícias distintas. Isso não comprova separação entre pessoas reais. Com uma única conta elegível, a mudança poderá ser preparada, mas não aprovada por ela própria; não haverá exceção silenciosa de autoaprovação.

Alterar título, objetivo, escopo, impacto, risco, justificativas, janela, planos, executor, equipe ou conjunto de vínculos exige retorno explícito ao planejamento antes de editar. Uma revisão pendente é retirada; uma aprovação vigente é invalidada. Notas e registros de execução não reescrevem o plano aprovado. Uma renovação de aprovação, troca de janela ou correção material sempre exige nova submissão.

## Situações e transições

| Origem | Destino | Condição e ator |
| --- | --- | --- |
| Em planejamento | Em aprovação | Criador ainda integrante, executor, coordenação ou administrador com permissão de editar; plano completo, vínculos válidos, janela futura e aprovador independente disponível |
| Em aprovação | Aprovada / Reprovada | Coordenador ou administrador independente, após revalidar papel, plano e janela; parecer obrigatório e decisão imutável |
| Em aprovação | Em planejamento | Autor/editor autorizado, coordenação ou administrador retira a submissão com motivo; revisão retirada permanece consultável |
| Reprovada | Em planejamento | Editor autorizado retoma o trabalho com motivo; decisão reprovada permanece consultável |
| Aprovada | Em planejamento | Editor autorizado solicita replanejamento com motivo; invalida a aprovação antes de qualquer alteração material |
| Aprovada | Em execução | Executor designado; aprovação vigente, identidades/equipe/referências elegíveis e instante atual dentro da janela aprovada |
| Em execução | Em validação | Executor atual registra o que foi feito, resultado da execução e fim real dessa etapa; plano aprovado permanece intacto |
| Em validação | Concluída | Coordenador ou administrador que não tenha atuado como executor registra a validação efetiva e o aceite; critérios do plano atendidos |
| Em execução / Em validação | Em reversão | Executor atual, coordenação ou administrador registra motivo e início real da recuperação; reversão prevista ou contingência documentada |
| Em reversão | Revertida | Coordenador ou administrador que não tenha atuado como executor confere o relato da reversão e a evidência de restauração |
| Em execução / Em validação / Em reversão | Falhou | Coordenação ou administrador independente da execução registra falha, impacto residual e encaminhamento; obrigatório quando não foi possível concluir ou comprovar restauração |
| Em planejamento / Em aprovação / Reprovada / Aprovada | Cancelada | Editor autorizado, coordenação ou administrador registra motivo; qualquer submissão/aprovação vigente é encerrada sem autorização de execução |

Em planejamento, Em aprovação, Reprovada, Aprovada, Em execução, Em validação e Em reversão são pendências. Concluída, Revertida, Falhou e Cancelada são situações finais, em consulta. Após iniciar a execução, não é permitido cancelar para omitir o resultado. Uma mudança final não reabre no MVP: outra intervenção usa novo cadastro e pode citar o número anterior na justificativa.

O executor registra os fatos e a proposta de resultado; quem aceita o encerramento não pode ser nenhum dos executores que participaram. O aprovador pode validar o encerramento se mantiver acesso atual e não tiver executado. Ausência de pessoa elegível bloqueia aceite, sem converter a mudança em sucesso. Coordenação/administração pode assumir registros de contingência, mas essa atuação passa a compor a lista de executores e impede o próprio aceite final.

Para iniciar, usar `início <= agora < fim` da janela. Aprovar exige janela ainda futura; se seu início passou, é necessário replanejar. Janela expirada bloqueia início e aparece como aviso derivado; consultar uma página não muda registros. Após o início real, ultrapassar o fim planejado deve ser sinalizado e não impede registrar fatos, validar, reverter ou reconhecer uma falha. Horários reais são obtidos no servidor nas transições e não substituem a janela originalmente aprovada.

Não se edita o escopo nem se transfere a equipe durante execução, validação ou reversão. Uma alteração de escopo requer registrar o desfecho atual e planejar outra intervenção. A troca de executor nesses estados é uma passagem de responsabilidade justificada pela coordenação/administração, dentro da mesma equipe ou para administrador elegível; preserva todos os executores anteriores e não altera o plano autorizado. Antes da execução, trocar executor ou equipe exige replanejamento e nova aprovação.

A elegibilidade do aprovador e dos participantes é revalidada ao iniciar. Se o aprovador perdeu acesso/papel, a aprovação histórica é preservada, mas não autoriza novo início. Se isso acontecer após a execução ter começado, a situação não é retroativamente apagada: registrar fatos e contingência permanece possível com os papéis atuais; o encerramento requer um validador independente atualmente elegível.

## Permissões e pendências

Administrador ativo significa conta ativa com `is_staff` e `is_superuser`. Técnico elegível é conta ativa com `is_staff` e vínculo na equipe ativa. Coordenador é esse integrante com a marca de coordenação atual. Uma autoria antiga, responsabilidade pelo uso de ativo ou solicitação de um chamado não concede acesso interno.

| Operação | Administrador ativo | Coordenador atual | Criador atual da equipe / executor | Outro integrante da TI | Solicitante / outra equipe |
| --- | --- | --- | --- | --- | --- |
| Consultar mudança, revisões e notas | Todas | Da equipe | Da equipe | Da equipe | Sem acesso |
| Cadastrar | Em equipe ativa | Na própria equipe | Na própria equipe | Na própria equipe | Não |
| Preparar plano e vínculos no planejamento | Sim | Sim | Sim | Não | Não |
| Distribuir / transferir antes da execução | Sim | Da equipe de origem | Não | Não | Não |
| Submeter / retirar / replanejar | Sim | Sim | Sim, com acesso atual | Não | Não |
| Aprovar / reprovar | Somente se independente | Somente se independente | Não por esses papéis | Não | Não |
| Iniciar / registrar execução | Somente quando executor designado, ou ao assumir passagem justificada | Somente quando executor | Somente executor designado | Não | Não |
| Registrar nota privada em estado não final | Sim | Sim | Sim | Sim | Não |
| Aceitar conclusão / reversão / falha | Somente se não executor | Somente se não executor | Não por esses papéis | Não | Não |
| Exportar CSV / consultar modelos no Admin | Sim | Não | Não | Não | Não |

Criação por um integrante não o torna automaticamente executor. Assumir uma mudança sem responsável será ação explícita de técnico elegível no planejamento; deve ter o mesmo controle de versão e evento da atribuição. Administradores podem ser executores sem se cadastrar como membros fictícios da equipe, permanecendo sujeitos às regras de independência.

Desativar/rebaixar um executor ou removê-lo da equipe exige resolver a pendência por cancelamento/redistribuição antes da execução ou por passagem de responsabilidade durante ela. Inativar equipe com mudanças pendentes é bloqueado; transferir antes da execução exige equipe ativa de destino e invalida a autorização anterior. Desativar um aprovador não apaga sua decisão nem precisa reatribuir aprovações concluídas; uma tentativa futura de iniciar revalida sua elegibilidade. Registros finais preservam autoria histórica.

Aplicar a matriz no servidor, nas URLs, seletores, busca, paginação, CSV, referências reversas e Django Admin. Admin será apenas consulta, sem adicionar, editar, excluir ou acionar transições por fora do serviço.

## PRBs, ativos e referências históricas

Uma mudança poderá existir sem PRB/ativo vinculado, desde que identifique seu serviço/escopo. Cada par mudança/PRB ou mudança/ativo será único. Inclusão, remoção e reativação no planejamento exigem motivo, não duplicam pares e preservam eventos anteriores. Revisões submetidas conservam as referências existentes naquele momento.

Novos vínculos exigem consulta interna ao alvo e mesma equipe atual, inclusive para administradores. PRBs em qualquer situação podem ser relacionados; ativos baixados não aceitam nova inclusão. Não serão criados vínculos diretos a chamados nesta entrega; chamados continuam acessíveis pelo PRB mediante autorização própria.

| Alteração posterior | Comportamento exigido |
| --- | --- |
| PRB transferido ou perda de acesso ao PRB | Ocultar número, título e URL da referência, inclusive em revisões/eventos; exibir referência indisponível |
| Ativo movido, renomeado ou baixado | Conservar patrimônio/nome históricos internos do vínculo; dados/link atuais dependem de consulta própria ao ativo |
| Mudança transferida antes da execução | Equipe anterior perde acesso; destino recebe o histórico, respeitando a visibilidade atual de cada alvo; nova aprovação necessária |
| Alvo deixa de atender equipe/situação antes do início | Bloquear o início e exigir replanejamento com revisão dos vínculos; não remover nem atualizar o plano aprovado automaticamente |
| Alvo muda depois do início | Sinalizar divergência e proteger referências; permitir registrar fatos/desfecho da mudança com acesso atual à própria mudança, sem abrir dados do alvo ou reescrever o plano |
| Mudanças no detalhe do PRB/ativo | Mostrar somente as que o leitor pode consultar; sem contagens, títulos ou URLs internas para solicitantes |

O título e a investigação de um PRB não serão copiados automaticamente para as revisões ou para o CSV da mudança. Concluir, reverter, reprovar ou cancelar uma mudança não altera situação, investigação, resultados ou vínculos do PRB; tampouco altera situação, equipe, SLA, conversa, notificações ou conquistas dos chamados. O cadastro do ativo não muda pelo registro de uma execução: movimentação do inventário continua explícita no módulo próprio.

## Dados, auditoria e concorrência

| Registro proposto | Responsabilidade |
| --- | --- |
| `Mudanca` | Cadastro/planos de trabalho, equipe/executor, situação, versão e referência à revisão atual |
| `RevisaoMudanca` | Número único por mudança, cópia imutável do plano submetido, autores e referências; situação da submissão registrada sem editar seu conteúdo |
| `DecisaoMudanca` | Uma decisão por revisão, parecer, autoria/data e ciência de irreversibilidade quando aplicável; invalidações preservadas em eventos |
| `ExecucaoMudanca` | Uma execução por mudança, revisão autorizada, participantes, horários reais, relatos e resultado final congelado |
| `NotaMudanca` / `EventoMudanca` | Notas privadas imutáveis e eventos ordenados por versão, com ator, motivo e marcadores de alteração |
| `VinculoMudancaProblema` / `VinculoMudancaAtivo` | Pares únicos, vigência e referência histórica mínima; nenhuma cópia integral do conteúdo do PRB |

Usar referências protegidas para impedir remoção de histórico. A futura migração, seguinte à `0032_problemas_prb`, será aditiva: não cria mudanças a partir de PRBs/chamados legados e não reescreve ciclos ou notas existentes. Constraints devem proteger enumerações, versão/revisão positivas, pares únicos, revisão única e decisão/execução únicas; relações e condições que cruzam tabelas também são revalidadas no serviço transacional.

Toda mutação exige sessão, POST/CSRF, papel atual, versão enviada e transação. Página antiga recebe conflito 409 com preenchimento preservado para revisão, sem alteração parcial. Reenvio com versão antiga não aprova ou executa novamente; pedido válido sem mudança não duplica evento. Qualquer falha ao gravar decisão, resultado ou auditoria reverte toda a operação.

Integrar com [acesso](../helpdesk/acesso.py), [proteção de usuários](../helpdesk/user_security.py), [equipes](../helpdesk/equipes.py), [serviços de PRBs](../helpdesk/problemas.py), [inventário](../helpdesk/ativos.py) e [auditoria](../helpdesk/audit.py). Os textos ficam no histórico privado do módulo; a auditoria geral recebe objeto, ação e marcadores, sem duplicar planos/notas em logs ou notificações.

Ordem proposta dos novos locks: equipes envolvidas por PK, mudança, revisão/registros próprios, PRBs por PK, ativos por PK, administradores ativos e demais usuários por PK. Conferir equipe/estado dos alvos após os locks. Não adquirir outra equipe depois dos usuários nem acrescentar locks em ordem inversa nos serviços existentes. As validações de pendência e concorrência devem usar os locks comuns de equipe/usuário sem criar um caminho de PRB/ativo para mudança que inverta essa ordem. A implementação precisa demonstrar essa compatibilidade em testes PostgreSQL entre conexões antes de aceitar a ordem como validada.

## Telas, fila e exportação

Navegação **Mudanças** somente para TI/administradores; lista paginada, cadastro, planejamento, detalhe, revisão para decisão, execução/validação/reversão e histórico. A interface deve mostrar claramente qual revisão foi aprovada, a janela e por que uma ação está bloqueada, inclusive ausência de aprovador independente. Não mostrar botões que prometam execução automática de infraestrutura.

Busca por número/título e filtros por situação, equipe, executor, risco e intervalo de início planejado. Datas do filtro têm formato e limites validados; seletores respeitam o acesso. A paginação conserva o recorte sem acumular parâmetros. Contadores usam mudanças, não o número de revisões: em planejamento/revisão, aprovadas aguardando início, em execução/validação/reversão e finais. Avisos de janela expirada e execução fora do prazo são derivados, sem escrita em GET e sem tratar uma sobreposição como reserva de agenda.

CSV somente administrativo, UTF-8/BOM, separador `;`, proteção de fórmulas e todas as mudanças filtradas, independentemente da página. Uma linha por mudança, com situação, risco, equipe/executor, janela, revisão atual e referência à aprovação válida; planos/notas e textos dos PRBs ficam fora do CSV inicial. Revisão replanejada não deve aparentar continuar aprovada. Não somar mudanças aos indicadores de atendimento, Excel, ciclos ou conquistas de chamados.

## Critérios de aceite propostos

| Código | Evidência exigida na implementação |
| --- | --- |
| AC-M01 | Matriz aplicada ao portal, URLs, seletores, referências reversas, CSV e Admin; conta inativa, solicitante e outra equipe não recebem dados internos |
| AC-M02 | Rascunho permite preparação gradual, exige título/equipe, valida limites/textos e registra autoria sem criar intervenção real |
| AC-M03 | Submissão recusa plano incompleto, executor inelegível, risco sem justificativa, contingência incompleta e ausência de aprovador independente |
| AC-M04 | Datas com fuso, ordem da janela, início futuro para aprovação e limite `início <= agora < fim` são conferidos inclusive nas fronteiras |
| AC-M05 | Cada submissão congela uma revisão numerada; retirada, reprovação e nova submissão preservam todas as versões/decisões anteriores |
| AC-M06 | Criador, executor e autores da revisão não aprovam o próprio plano, inclusive administrador e acesso direto por POST |
| AC-M07 | Uma decisão por revisão, parecer obrigatório; disputa de aprovação/reprovação não gera duas decisões nem autorização contraditória |
| AC-M08 | Alteração material, equipe, executor, janela ou vínculos exige replanejamento e invalida autorização anterior antes da gravação |
| AC-M09 | Início revalida aprovação, aprovador, executor, equipe e referências; aprovação expirada/sem elegibilidade não autoriza início |
| AC-M10 | Somente o executor inicia; horários reais e relatos são registrados e a passagem do fim planejado não impede registrar fatos/desfecho |
| AC-M11 | Escopo/equipe ficam congelados durante execução; passagem justificada de executor preserva todos os participantes e não reescreve aprovação |
| AC-M12 | Conclusão exige validação efetiva e aceite de coordenador/admin que não executou; plano de validação sozinho não comprova sucesso |
| AC-M13 | Reversão exige motivo e relato; Revertida exige restauração verificada; Falhou exige impacto residual e encaminhamento, sem falso sucesso |
| AC-M14 | Cancelamento somente antes da execução; finais são somente consulta, sem reabertura, exclusão ou edição de resultado pelo portal/Admin |
| AC-M15 | Pares únicos, remoção/reativação e referências por revisão preservados; transferências e perda de acesso redigem PRBs/dados atuais de ativos |
| AC-M16 | Operações de mudança preservam integralmente PRBs, chamados, SLA, ciclos, notificações, indicadores e cadastro do inventário |
| AC-M17 | Notas privadas imutáveis e textos tratados literalmente; eventos/auditoria identificam ator, ação, motivo e versão sem divulgação externa |
| AC-M18 | Pendências bloqueiam desativação/rebaixamento/remoção indevida de executor e inativação de equipe; redistribuição preserva história |
| AC-M19 | Sessão, POST/CSRF, autorização e versão exigidos; conflito conserva preenchimento; falha de auditoria reverte a operação completa |
| AC-M20 | Disputas PostgreSQL de edição, decisão, início, vínculo, transferência e desativação não perdem dados nem produzem duplicação ou deadlock |
| AC-M21 | Filtros, paginação, contadores e CSV conciliam mudanças; recorte inválido não exporta e CSV não revela planos/notas/PRBs sem acesso |
| AC-M22 | Migração aditiva preserva legados sem criar mudanças inferidas e metadados da versão só mudam na entrega funcional |
| AC-M23 | Ensaio e backup/restauração comparam todos os modelos novos, revisões, decisões, participantes, sequências, referências e arquivos; cópia funciona sem alterar origem |
| AC-M24 | Regressões existentes, novo roteiro, desktop/celular e downloads passam no backend declarado; documentação/capturas identificam revisão e limites antes da Release |

## Estratégia de testes e recuperação

Os 14 pontos da [exploração de PRBs de 03/12](relatorios/v1.20.0-exploracao-prbs-2026-12-03.md) registram o comportamento atual. Não são testes do módulo de mudanças. Os **693 testes PostgreSQL e 29 cenários Chromium** do registro de 02/12 também permanecem associados à v1.20.0.

O novo roteiro deverá usar processo, contas fictícias, massa e origem/cópia temporárias próprios, preservando HF-01–15, IN-01–06 e PRB-01–08 e suas conciliações. Proposta de dez cenários adicionais:

| Código | Cenário de navegador proposto |
| --- | --- |
| MUD-01 | Cadastro gradual, acesso por papéis/equipes e recusa por solicitante/conta inativa; layout em desktop/celular |
| MUD-02 | Completar planos, risco e janela; recusar campos incompletos, referências alheias/baixadas e duplicatas |
| MUD-03 | Submeter, recusar autoaprovação por técnico/admin, aprovar com conta independente e conferir revisão congelada |
| MUD-04 | Reprovar, retirar e replanejar; mudar janela/vínculos/executor e comprovar invalidação com histórico intacto |
| MUD-05 | Início dentro da janela e recusa antes/depois; revogação de aprovador/executor e conflito de tela antiga |
| MUD-06 | Registrar execução/validação, impedir aceite pelo executor e concluir com outro papel, preservando PRBs/chamados/ativos |
| MUD-07 | Reverter outra mudança, conferir restauração; registrar separadamente falha de reversão com impacto residual; recusar cancelamento após início |
| MUD-08 | Transferência antes do início, perda de acesso, pendências e passagem de executor durante execução, com referências protegidas |
| MUD-09 | Filtros, contadores e download CSV real com recorte correto, proteção de fórmulas e sigilo; Admin somente consulta |
| MUD-10 | Backup/restauração de revisões/decisões/resultados, navegação e edição isolada na cópia, hashes e limpeza obrigatória dos bancos temporários |

Adicionar cobertura Django dos 24 critérios, fronteiras temporais com relógio controlado e disputas reais entre conexões PostgreSQL. SQLite continua regressão de compatibilidade; casos exclusivos do PostgreSQL precisam executar naquele backend e não podem ser contados como aprovados quando ignorados.

Planejar um roteiro `validar_fluxo_mudancas.py` e subpasta `mudancas/` de evidências. O [orquestrador atual](../scripts/homologar_navegador.py) deverá passar de dois para três roteiros independentes, exigindo relatório novo, versão/commit/backend coerentes, todos os códigos e limpeza comprovada. São dez cenários propostos além dos 29 atuais, não uma execução de 39 cenários já aprovada. Manter `-ValidarCompleto` e `-HomologarNavegador` e a cópia recursiva de artefatos no Windows.

Ampliar fixtures do ensaio SQLite → PostgreSQL e da recuperação para incluir todos os registros e estados relevantes, inclusive decisão invalidada, duas revisões, troca de executor e falha/reversão. Conferir campos, relações, JSONs, horários, sequências e navegação autorizada na cópia. Os anexos privados existentes continuam na comparação, mesmo sem anexo próprio de mudança. Não substituir a contagem histórica de tabelas/registros por uma estimativa; registrar os totais da execução futura.

## Ordem de implementação e publicação

| Etapa | Entrega verificável |
| --- | --- |
| 1. Domínio | Estados/transições, modelos e migração aditiva após 0032, permissões, revisão/decisão, versão e pendências |
| 2. Planejamento e aprovação | Formulários, vínculos, submissão, independência, invalidação, auditoria e concorrência |
| 3. Execução e consulta | Janela, relatos, validação/reversão/falha, lista, contadores, CSV e Admin somente consulta |
| 4. Validação integrada | Regressão SQLite/PostgreSQL, dez cenários propostos, recuperação e preservação dos 29 existentes; capturas reais identificadas |
| 5. Entrega funcional | Guias, VERSION 1.21.0, notas/índice, PR funcional, revisão/checks, integração e publicação pelo fluxo de Releases existente |

Este PR de planejamento não altera `VERSION`, notas publicadas, modelos, migrações, workflows, dependências ou a instalação. Após a revisão do plano, a implementação seguirá em branch própria. Na entrega funcional, fazer backup compatível, aplicar a migração aditiva pelo inicializador e registrar a validação real. Reverter a migração removerá os novos dados de mudanças; recuperação exige revisão de código, banco e arquivos compatíveis.

## Revisão antes de implementar

Os pontos centrais para o mantenedor revisar são: uma aprovação independente por revisão; ausência de autoaprovação e de fluxo emergencial; aceite por quem não executou; uma equipe por mudança; estados finais sem reabertura; e limite textual das evidências do MVP. Eles constituem a proposta deste planejamento, não políticas operacionais já implantadas nem uma declaração de conformidade com padrão externo.
