# Planejamento de Problemas — PRBs

**Atualizado em:** 03/12/2026. **Situação:** plano aprovado no PR #80; v1.20.0 integrada no [PR #81](https://github.com/sonmook/portal-chamados/pull/81), publicada e com [validação Windows registrada](relatorios/v1.20.0-windows-2026-12-02.md). Consulte o [guia implementado](problemas-prb.md) e as evidências da entrega para o estado atual.

[Documentação](README.md) · [Progresso](progresso.md) · [Inventário](inventario-ativos.md) · [Fechamento estruturado](fechamento-estruturado.md)

## Objetivo e ambiente

Registrar uma investigação técnica que reúna vários chamados e equipamentos afetados por uma falha recorrente. O chamado continua representando o atendimento individual; o PRB registra a investigação, o contorno, a causa e a validação da solução comum.

Exemplo fictício: três chamados sobre quedas de Wi-Fi e dois equipamentos ficam relacionados ao PRB “Instabilidade da rede do escritório”. A TI registra o contorno, identifica a causa, aplica uma correção e registra como a validou. Cada chamado mantém sua conversa, responsável, situação e prazo, mesmo após resolver o PRB.

O uso atual permanece individual, no Windows/Docker Desktop com PostgreSQL em `http://127.0.0.1:8001/`, dados fictícios e uma empresa por instalação. O operador aprovou 650 testes PostgreSQL sem ignorados e 21 cenários Chromium; o registro documental dessa execução está no [PR #79](https://github.com/sonmook/portal-chamados/pull/79). Isso permite evoluir a base existente sem exigir hospedagem ou entrada de outros testadores nesta etapa.

## Escopo da primeira entrega

- Cadastro, fila e detalhe de PRBs, com equipe proprietária, prioridade e responsável técnico opcional.
- Investigação e notas internas, contorno, causa raiz, confirmação de causa, solução e evidência textual de validação.
- Vários chamados e ativos por PRB, com inclusão/remoção justificadas e histórico. Um mesmo chamado ou ativo pode participar de PRBs diferentes.
- Atribuição, transferência, estados, cancelamento e reabertura; resultados anteriores preservados por ciclo.
- Consulta, busca e filtros por estado, equipe, responsável, prioridade e causa confirmada. CSV administrativo com o mesmo recorte e todos os registros filtrados.
- Permissões no portal, URLs, seletores, CSV e painel Django; auditoria e proteção contra alterações concorrentes.
- Migração aditiva, regressão SQLite/PostgreSQL, roteiro Chromium, ensaio de migração e recuperação com os novos dados.

O MVP terá uma equipe proprietária por PRB. Novos vínculos exigirão a mesma equipe atual do PRB, inclusive para administradores; colaboração de várias equipes no mesmo PRB será uma evolução própria. Um PRB pode ser criado sem chamados, para permitir investigação proativa.

Anexos próprios de PRB, notificações próprias, aprovação de mudanças, descoberta de equipamentos, dependências de CMDB, importação em massa, SLA de PRB e relatórios Excel próprios ficam fora desta entrega. Evidências serão texto e referências aos chamados; seus anexos continuam usando os downloads privados existentes, com autorização independente. Não será reutilizada a tabela de notificações de chamados como se um PRB fosse um chamado.

## Cadastro e dados de investigação

Os limites abaixo são a referência de implementação e deverão ser refletidos nos formulários e testes. Texto obrigatório contendo somente espaços será recusado, sem truncamento silencioso.

| Informação | Regra proposta |
| --- | --- |
| Identificação | Número gerado pelo banco, apresentado como `PRB #123`; sem numeração manual ou inferência a partir de chamados |
| Título | Obrigatório, até 200 caracteres |
| Descrição | Obrigatória, até 10.000 caracteres; contexto e comportamento relatado |
| Sintoma | Obrigatório, até 1.000 caracteres; comportamento observado |
| Impacto | Opcional, até 2.000 caracteres; pessoas/processos afetados |
| Prioridade | Baixa, Normal, Alta ou Crítica; não altera a prioridade dos chamados |
| Equipe | Obrigatória e ativa para novas atribuições; usar o catálogo atual |
| Responsável | Opcional na abertura; quando preenchido, técnico ativo integrante da equipe ativa |
| Diagnóstico | Até 4.000 caracteres; pode evoluir durante a investigação |
| Contorno | Até 4.000 caracteres; procedimento temporário, independente da solução definitiva |
| Causa raiz | Até 4.000 caracteres; confirmação exige causa e diagnóstico preenchidos |
| Causa confirmada | Falso por padrão; a interface distingue hipótese de causa confirmada |
| Erro conhecido | Informação derivada: causa confirmada e contorno preenchido; não é um estado nem encerra o problema |
| Solução definitiva | Até 10.000 caracteres; obrigatória para resolver |
| Validação da solução | Até 4.000 caracteres; obrigatória para resolver, descrevendo verificação e resultado |
| Notas de investigação | Texto interno até 10.000 caracteres por nota; autor/data, inclusão sem edição ou exclusão pelo portal |
| Motivos | Até 500 caracteres para atribuição, transferência, vínculo, cancelamento e reabertura |
| Parecer de encerramento | Obrigatório, até 2.000 caracteres; confirmação final registrada no histórico |

“Causa confirmada” não será deduzida do texto ou de um chamado resolvido. Um contorno sozinho mantém o problema em investigação/tratamento; não substitui solução definitiva e validação. Novos registros começam em **Aberto**, ciclo 1, com versão de edição inicial e datas próprias.

## Estados e transições

| Origem | Destino | Quem pode executar e condição |
| --- | --- | --- |
| Aberto | Em investigação | Responsável elegível ou administrador; assumir um PRB sem responsável também pode iniciar a investigação |
| Em investigação | Em tratamento | Responsável ou administrador; diagnóstico preenchido e motivo registrado |
| Em tratamento | Em investigação | Responsável ou administrador; justificativa para retomar a investigação |
| Em investigação ou Em tratamento | Resolvido | Responsável ou administrador; diagnóstico, causa confirmada, causa raiz, solução e validação preenchidos; grava o resultado imutável do ciclo |
| Resolvido | Encerrado | Coordenador da equipe atual ou administrador; parecer obrigatório; registra evento de encerramento, sem reescrever o resultado da resolução |
| Aberto, Em investigação ou Em tratamento | Cancelado | Responsável, coordenador da equipe atual ou administrador; motivo obrigatório; grava resultado de cancelamento separado de resolução |
| Resolvido, Encerrado ou Cancelado | Em investigação | Responsável ainda elegível, coordenador atual ou administrador; motivo obrigatório e novo ciclo, com resultado anterior preservado |

Não haverá resolução direta de um PRB ainda Aberto. Um Resolvido não será cancelado no mesmo ciclo: para revisar o resultado, será preciso reabrir com justificativa. Encerrados e Cancelados ficam em consulta, com a ação explícita de reabertura para quem tem permissão.

Na reabertura, os vínculos existentes permanecem e o ciclo aumenta. Os campos técnicos de diagnóstico, contorno, causa, solução e validação do novo ciclo começam vazios, com causa não confirmada; os dados anteriores continuam no resultado histórico. Título, descrição, sintoma, impacto, equipe e prioridade permanecem disponíveis. O responsável é revalidado; se perdeu elegibilidade, o PRB volta sem responsável. Se a equipe estiver inativa, somente o administrador poderá reabrir, direcionando à triagem ativa e sem responsável.

## Permissões

“Membro da TI” significa conta ativa com `is_staff`, integrante da equipe ativa proprietária do PRB. Ser solicitante de um chamado vinculado, responsável pelo uso de um ativo, autor antigo de uma nota ou ex-integrante não concede acesso ao PRB.

| Operação | Administrador ativo | Coordenador atual | Responsável técnico atual | Outro membro atual da TI | Solicitante / usuário externo à equipe |
| --- | --- | --- | --- | --- | --- |
| Consultar PRB, notas e resultados | Todos | Da equipe | Da equipe | Da equipe | Sem acesso |
| Criar PRB | Em equipe ativa | Na própria equipe | Na própria equipe | Na própria equipe | Não |
| Assumir PRB sem responsável | Se integrante elegível, ou atribuir por administração | A si, se elegível | A si, se elegível | A si, se elegível | Não |
| Editar cadastro e gerenciar vínculos | Sim | Sim, na equipe | Sim | Não | Não |
| Registrar nota interna | Sim | Sim | Sim | Sim | Não |
| Editar investigação, causa e resolver | Sim | Somente se responsável | Sim | Não | Não |
| Atribuir a outro técnico / devolver à fila | Sim | Sim | Não | Não | Não |
| Transferir de equipe | Sim | Somente a partir da equipe coordenada | Não | Não | Não |
| Encerrar | Sim | Sim | Somente se coordenador | Não | Não |
| Cancelar / reabrir | Sim | Sim | Sim | Não | Não |
| Exportar CSV | Sim | Não | Não | Não | Não |

Atribuição, transferência e devolução aplicam-se a PRBs pendentes, incluindo Resolvidos aguardando encerramento, sempre com motivo. Uma transferência exige equipe de destino ativa e responsável elegível no destino ou fila sem responsável; não equivale a adicionar colaboradores de outra equipe. A equipe anterior perde o acesso e a equipe de destino recebe o histórico interno do PRB. Resultados de ciclos preservam a equipe/autoria da conclusão original.

Administradores podem conduzir a investigação sem atribuir a si um papel técnico fictício; suas ações ficam identificadas na auditoria. Um responsável designado continua sujeito à regra de integrante elegível. Notas são permitidas nos estados não terminais, incluindo Resolvido, sem alterar o resultado já congelado; Encerrado/Cancelado exigem reabertura antes de novas notas.

A proteção de usuários/equipes deverá incluir PRBs pendentes: redistribuir responsabilidades antes de desativar/rebaixar um técnico, removê-lo da equipe ou inativar a equipe proprietária. Registros encerrados/cancelados conservam referências históricas. Estados alterados fora do fluxo normal não podem tornar o serviço permissivo: revalidar ator, equipe e responsável sob transação.

## Vínculos e perda de acesso

| Situação | Comportamento exigido |
| --- | --- |
| Novo vínculo de chamado | Exigir acesso técnico interno ao chamado e mesma equipe atual do PRB; ser apenas solicitante não basta. Ativos e finalizados podem ser relacionados |
| Novo vínculo de ativo | Mesma equipe atual, consulta permitida e situação diferente de Baixado |
| Vínculo repetido | Uma relação por par PRB/chamado ou PRB/ativo; novo envio válido sem mudança não cria outro evento |
| Remoção | Desativar a relação, registrar ator/motivo; preservar eventos e referências dos ciclos concluídos |
| Relacionar novamente | Reativar o mesmo par com novo evento; não apagar sua passagem anterior |
| Chamado transferido | Reavaliar a autorização em toda consulta: título, número, URL e download ficam ocultos quando o usuário perdeu acesso técnico; mostrar apenas referência indisponível no contexto do PRB |
| Ativo transferido / renomeado / baixado | Preservar patrimônio/nome do momento do vínculo como referência histórica interna, alinhado ao inventário atual. Mostrar link/dados atuais somente com acesso independente ao cadastro |
| PRB transferido | Vínculos permanecem históricos; novas inclusões obedecem à equipe de destino. Listas, seletores, eventos e resultados aplicam as mesmas regras de visibilidade |
| PRBs no chamado ou ativo | Exibir somente PRBs que o usuário pode consultar; solicitantes não recebem título, número, contagem, texto ou URL de investigação interna |

O histórico estruturado de vínculos não copiará título, descrição, diagnóstico ou anexos dos chamados. Referências a chamados nos eventos e nos resultados serão renderizadas com autorização atual, inclusive depois de remoção do vínculo. O resultado de um ciclo manterá as referências que existiam na conclusão; seu conteúdo histórico não será sobrescrito, e sua apresentação continuará respeitando o acesso atual.

Não haverá fechamento, reabertura, transferência, comentário público ou mudança de SLA automática em chamados por resolver, transferir ou cancelar um PRB. Baixar um ativo também não encerra sua investigação. O contador e a situação do PRB não entram nos indicadores de atendimento como se fossem novos chamados ou ciclos de chamado.

## Dados, histórico e integridade

Estrutura proposta, com nomes sujeitos ao encaixe da implementação:

| Registro | Responsabilidade |
| --- | --- |
| `Problema` | Cadastro, equipe/responsável, estado, ciclo atual, versão e campos de trabalho |
| `NotaProblema` | Contribuição interna com autor e data; sem edição/exclusão pelas interfaces |
| `VinculoProblemaChamado` e `VinculoProblemaAtivo` | Par único, estado ativo/inativo e referências protegidas; patrimônio/nome históricos do ativo |
| `EventoProblema` | Eventos de cadastro, edição, nota, atribuição, transição e vínculos; motivo e ator |
| `CicloProblema` | Um resultado por PRB/número: resolução ou cancelamento, dados técnicos, referências, autor, equipe e datas da conclusão |

A resolução grava o resultado do ciclo uma única vez. Encerrar registra um evento de aceitação e suas datas, sem atualizar o resultado congelado. Cancelamento não será contado como resolução bem-sucedida nem exigirá uma causa inventada. Reabertura inicia outro ciclo e preserva resultados, notas e eventos anteriores.

Utilizar constraints para pares únicos, resultado único por ciclo, ciclo positivo, estados válidos e confirmação de causa com os dados exigidos. Relações históricas usam proteção contra exclusão; o portal e o Django Admin não oferecem exclusão de PRBs, resultados, notas ou eventos. O Admin permite consulta dos novos registros somente ao administrador; o fluxo de escrita fica no portal.

Cada mutação exige autenticação, autorização atual, POST/CSRF, versão do PRB e transação. A versão é conferida antes de aceitar mudanças; tela antiga recebe conflito 409 e conserva o preenchimento para revisão, sem gravação parcial. Versões também protegem notas e vínculos contra envio após transferência/encerramento. Com versão atual, operação sem mudança não cria outro histórico.

A implementação definirá ordem única de locks compatível com os serviços existentes: equipes envolvidas ordenadas, PRB, chamados referenciados ordenados, ativos ordenados e usuários ordenados. Identidade de equipe/estado dos alvos deve ser revalidada após o lock; mudança concorrente deve gerar conflito ou validação, sem buscar novos locks fora da ordem. Os testes PostgreSQL deverão disputar edição, conclusão, vínculo e transferência entre conexões.

A auditoria administrativa registra objeto, ação, ator e marcadores de campos alterados. Os textos técnicos ficam no histórico privado do PRB, sem cópia para notificações de chamados ou logs públicos. Novos códigos de ação devem respeitar os limites do modelo atual de auditoria.

## Telas, busca e CSV

A navegação “Problemas” aparece somente para TI e administradores. Lista paginada com busca por número/título e filtros de estado, prioridade, equipe, responsável e causa confirmada; opções dos seletores também respeitam o escopo. O detalhe reúne cadastro, investigação, notas, vínculos e ciclos, com ações compatíveis com papel/estado.

Contadores da fila tratam PRBs pendentes, resolvidos aguardando encerramento e terminais em grupos explícitos; não misturam número de problemas e número de resoluções. Filtros inválidos serão recusados, e a paginação preservará o recorte sem acumular parâmetros.

CSV será administrativo, com UTF-8/BOM, separador `;`, proteção de fórmulas e todos os PRBs filtrados, independente da página. Uma linha por PRB, com estado/equipe/responsável, ciclo atual, dados de investigação atuais e datas; ciclos anteriores permanecem no detalhe e não viram linhas duplicadas deste CSV. Não exportar automaticamente conteúdo dos chamados vinculados. Campos do ciclo atual devem indicar ausência após reabertura, sem substituir pelos do ciclo anterior.

## Encaixe no código existente

| Base conferida | Como será usada |
| --- | --- |
| [Modelos e constraints](../helpdesk/models.py) | Equipes, usuários, chamados, ativos, auditoria e convenção de ciclos; PRB será entidade própria |
| [Escopo de acesso](../helpdesk/acesso.py) | `equipes_acessiveis`, `integrante_ativo` e `chamados_com_acesso_interno`; não usar acesso de solicitante como autorização técnica |
| [Inventário](../helpdesk/ativos.py) | Consulta de ativos, snapshots e validação transacional de vínculos |
| [Atendimento](../helpdesk/atendimento.py) | Referência para transições, conflitos e reabertura; as ações de PRB não chamam transições de chamado |
| [Usuários](../helpdesk/user_security.py) e [equipes](../helpdesk/forms_equipes.py) | Ampliar proteção de pendências para as responsabilidades de PRB |
| [Admin](../helpdesk/admin.py) e [auditoria](../helpdesk/audit.py) | Consulta restrita e eventos sem replicar conteúdo técnico |
| [Origem fictícia](../scripts/dados_ensaio_migracao.py) | Incluir PRBs, notas, vínculos e resultados diferentes em dois ciclos, mantendo os dados anteriores |
| [Roteiro atual](../scripts/validar_fluxo_atendimento.py) e [bancos temporários](../scripts/banco_homologacao.py) | Preservar 21 cenários de atendimento/inventário e usar outra massa temporária para PRBs |

Notificações atuais possuem FK obrigatório para `Chamado`; não acomodam PRBs por simples troca de rótulo. A criação de registros de PRB não deve conceder conquistas de resolução de chamado nem alterar os relatórios CSV/Excel já existentes.

## Critérios de aceite

| Código | Resultado observável obrigatório |
| --- | --- |
| AC-01 | Cadastro válido gera PRB próprio, ciclo 1 e autoria; campos vazios/longos/forjados não geram gravação parcial |
| AC-02 | Solicitante, responsável pelo uso de ativo, ex-integrante e TI de outra equipe não recebem conteúdo, opções ou exportação de PRB |
| AC-03 | Técnico consulta/cria somente nas equipes ativas; responsável designado é revalidado; administrador consegue operar no uso individual |
| AC-04 | Assumir/atribuir/devolver/transferir registram motivo e autor, recusam versão antiga e não deixam técnico inelegível responsável |
| AC-05 | Todas as transições permitidas e proibidas são verificadas no servidor; resolver exige confirmação de causa, solução e validação |
| AC-06 | Contorno não encerra o problema; “erro conhecido” é derivado e deixa de ser exibido quando seus critérios não estão presentes |
| AC-07 | Cancelamento exige motivo e não conta como resolução; encerramento exige coordenador/administrador e parecer |
| AC-08 | Notas são privadas e imutáveis nas interfaces; terminal exige reabertura; falha de auditoria desfaz a mutação |
| AC-09 | Dois chamados e dois ativos podem ser relacionados sem duplicatas; inclusões de outra equipe ou de ativo baixado são recusadas |
| AC-10 | Remover/reativar vínculo preserva eventos; transferência de alvo ou PRB revoga acesso e redige referências em todas as telas/CSV/Admin |
| AC-11 | Primeiro resultado permanece igual após renomeação/movimentação, troca de vínculos e reabertura; segundo ciclo pode ter causa/solução diferentes |
| AC-12 | Resolver/encerrar/reabrir/cancelar PRB preserva exatamente situação, responsável, prazo, ciclos, interações e notificações dos chamados relacionados |
| AC-13 | Desativação/rebaixamento/remoção de integrante ou inativação da equipe com PRB pendente exige redistribuição; terminal histórico é preservado |
| AC-14 | Envios concorrentes no PostgreSQL geram uma alteração aceita por versão, sem resultado ou vínculo duplicado, perda de dados ou deadlock |
| AC-15 | Lista, filtros, contadores e CSV conciliam PRBs; CSV inclui todos os filtrados, protege fórmulas e não divulga textos de chamados |
| AC-16 | Migração aditiva preserva todos os chamados/ativos/ciclos existentes; nenhum PRB é inferido de textos antigos |
| AC-17 | Ensaio SQLite → PostgreSQL e recuperação incluem todos os novos modelos, relações, sequências, JSONs e arquivos existentes; origem preservada |
| AC-18 | Chromium verifica desktop/celular, papéis separados e operação real sobre a cópia recuperada; limpeza temporária é condição de aprovação |
| AC-19 | Regressões atuais de atendimento, inventário, usuários, notificações, indicadores, Excel e backup continuam aprovadas em seus backends |
| AC-20 | Guias, notas, README, progresso e capturas reais registram a revisão e os limites; Release é publicada após integração e checks aprovados |

## Validação no navegador

Roteiro proposto de oito cenários próprios, com dados e bancos separados dos 21 cenários atuais. Isso evita alterar as contagens fixas usadas para conciliar chamados e indicadores em HF-11.

| Código | Cenário proposto |
| --- | --- |
| PRB-01 | Criar PRB com dados fictícios e conferir consulta/recusa por papéis distintos |
| PRB-02 | Assumir e relacionar dois chamados/dois ativos, recusando alvo alheio e duplicata |
| PRB-03 | Registrar investigação, nota e contorno; conferir hipótese, confirmação e erro conhecido |
| PRB-04 | Resolver e encerrar com validação; cancelar outro PRB com motivo; chamados mantêm seus dados originais |
| PRB-05 | Reabrir e concluir segundo ciclo com resultado diferente, preservando o primeiro e os vínculos históricos |
| PRB-06 | Transferir PRB e alvos entre equipes; conferir revogação no detalhe, seletores, histórico e Admin |
| PRB-07 | Filtrar e baixar CSV administrativo real; conferir recorte, total e restrição de acesso |
| PRB-08 | Recuperar backup, navegar/editar na cópia e comprovar preservação da origem e limpeza dos bancos temporários |

Manter `-ValidarCompleto` e `-HomologarNavegador` como comandos do operador. O segundo deverá executar os dois roteiros sequencialmente e publicar um resumo com resultados identificados; não poderá aprovar se um deles falhar. Preservar o relatório atual de 21 cenários e colocar os relatórios de PRBs em subpasta própria, com captura recursiva de JSON/PNG/CSV nos artefatos da CI e na cópia Windows. Cada roteiro PostgreSQL cria/limpa sua própria origem e cópia recuperada; o resumo distingue as duas execuções.

A contagem final de testes/cenários será registrada da execução real, sem declarar aprovação antecipada. Não será necessário instalar novas ferramentas manualmente no Windows para executar o fluxo em Docker.

## Ordem de implementação e publicação

| Etapa | Entrega verificável |
| --- | --- |
| 1. Domínio e dados | Migração seguinte à 0031, serviços, acesso, constraints, estados, resultados e proteção de pendências |
| 2. Interface e vínculos | Lista/detalhe/formulários, notas, atribuição/transferência, vínculos e resultados históricos; Admin restrito |
| 3. Consulta e recuperação | Busca, filtros, contadores, CSV, origem fictícia de migração e backup/restauração |
| 4. Validação integrada | Regressão nos dois backends, concorrência PostgreSQL, oito cenários propostos, capturas e preservação dos 21 atuais |
| 5. Disponibilização | Guias/notas/metadados da v1.20.0, PR funcional com evidências, merge pelo operador e publicação em Releases |

Na entrega funcional, o inicializador normal deverá aplicar a nova migração aditiva. Fazer backup compatível antes de atualizar e validar a revisão integrada. Reverter a migração removerá os registros de PRB; recuperação exige código, banco e arquivos compatíveis. O perfil operacional existente continua SQLite até uma evolução própria; o alvo atual de teste é PostgreSQL e a compatibilidade SQLite será preservada.

Este documento preserva o plano e os critérios aprovados. A implementação acrescenta telas, migração 0032 e metadados da v1.20.0 no PR #81; a integração e a publicação foram confirmadas em 02/12/2026. O [guia de PRBs](problemas-prb.md) descreve a operação.

Os checks obrigatórios `tests` e `dependencies` devem estar aprovados na revisão atual do PR por um evento elegível, como `pull_request` ou `push`. Uma execução manual com `workflow_dispatch` serve como evidência adicional, mas não substitui esses checks para liberar o merge, conforme a [orientação do GitHub](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks#checks-from-some-workflow-jobs-are-not-evaluated).
