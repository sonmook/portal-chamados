# Planejamento da v1.22.0 — preparação e revisão de mudanças

**Data do plano original:** 06/12/2026. **Situação naquela data:** proposta para revisão, sem implementação; código, Release e instalação local na v1.21.1. A proposta original abaixo permanece histórica e não executa a atualização do Docker.

**Continuidade registrada em 10/12/2026:** planejamento integrado no [PR #89](https://github.com/sonmook/portal-chamados/pull/89), implementado no [PR #90](https://github.com/sonmook/portal-chamados/pull/90) e [publicado na v1.22.0](https://github.com/sonmook/portal-chamados/releases/tag/v1.22.0) em 07/12. A instalação Docker foi atualizada no mesmo dia, com `.env`/volumes reutilizados, backup e dados preservados, 774 testes PostgreSQL e 43 cenários aprovados. [Implementação e CI](relatorios/v1.22.0-2026-12-07.md) · [Atualização local e limites](relatorios/v1.22.0-windows-2026-12-07.md).

[Documentação](README.md) · [Progresso](progresso.md) · [Guia atual](gestao-mudancas.md) · [Exploração de origem](relatorios/v1.21.0-exploracao-mudancas-2026-12-04.md) · [Instalação v1.21.1](relatorios/v1.21.1-windows-2026-12-06.md)

## Objetivo e base confirmada

Facilitar a preparação de uma mudança, mostrar o que impede sua submissão e tornar o histórico do plano compreensível. A proposta reúne **MEL-M01–03 completas e MEL-M04 limitada aos nomes dos campos alterados**, preservando aprovação independente, autorização por revisão e os dados existentes.

Base documental: main [`0e03fb8e805115ffcf82fc0f59ee55a811344614`](https://github.com/sonmook/portal-chamados/commit/0e03fb8e805115ffcf82fc0f59ee55a811344614), após o merge do [PR #88](https://github.com/sonmook/portal-chamados/pull/88). Base funcional instalada: `9e8dd46f6daf5eebe79e151cd310ded479ba7fb3`, publicada na [v1.21.1](https://github.com/sonmook/portal-chamados/releases/tag/v1.21.1). A falha do rascunho sem executor foi corrigida no PR #87 e não integra o trabalho pendente desta proposta.

A atualização Windows já registrada preservou `.env`, volumes, 54 tabelas, 53 sequências e um arquivo privado; aprovou 749 testes PostgreSQL e 39 cenários Chromium. Esses números pertencem à v1.21.1 e **não são validações nem contagens finais da v1.22.0**. A exploração anterior usou uma conta administrativa, sem aprovador independente; os novos cenários devem usar contas fictícias separadas em ambientes temporários.

## Escopo e origem das melhorias

| ID | Origem | Entrega proposta |
| --- | --- | --- |
| MEL-M01 | EXP-M05: submissão incompleta informa somente o primeiro campo pendente | Checklist de todas as pendências do planejamento salvo, com orientação e links para corrigir |
| MEL-M02 | EXP-M13: carregar executores de outra equipe apaga textos não salvos | Atualização das opções de executor preservando o formulário, sem gravar até salvar explicitamente |
| MEL-M03 | EXP-M10: falta aprovador independente, mas a submissão continua disponível | Elegibilidade explicada junto à submissão; ação indisponível enquanto faltar prontidão, com revalidação no servidor |
| MEL-M04 | EXP-M11: “Plano atualizado” não identifica campos | Nomes legíveis dos campos efetivamente marcados no evento, com autor/data já existentes |

MEL-M01 e MEL-M03 compartilham a mesma avaliação para evitar mensagens divergentes. MEL-M02 trata cadastro e distribuição de responsabilidade, respeitando as diferenças entre os dois formulários. MEL-M04 não inclui comparação completa de valores antes/depois, comparação entre revisões ou novo armazenamento de versões do rascunho.

## Checklist e submissão — MEL-M01 e MEL-M03

No detalhe de uma mudança em **Planejamento**, apresentar “Prontidão para submeter”, indicando que a avaliação se refere ao **planejamento salvo**, à versão do registro e ao horário da consulta. Não sugerir que um formulário aberto e ainda não salvo já está pronto. Fora de Planejamento, conservar a orientação das ações próprias do estado, sem apresentar o plano como submetível.

A avaliação deve reunir, em ordem estável, os campos obrigatórios ainda vazios (objetivo, escopo, impacto, risco e sua justificativa, execução, validação e reversão), janela completa/futura com fim posterior ao início, equipe ativa, executor elegível, referências atuais válidas e existência de aprovador independente. A irreversibilidade continua opcional: quando declarada, não dispensa reversão/contingência, validação ou ciência do aprovador na decisão. Não criar exigências novas de negócio.

Cada pendência terá texto legível e destino útil: editar o plano/campo, abrir Responsabilidade ou revisar referências, somente quando o usuário tiver permissão. Falta de aprovador terá orientação textual; não encaminhar para alterações automáticas de contas ou permissões. Usuário com acesso de consulta pode ler a avaliação do plano visível, sem receber ações de edição/submissão que seu perfil não permite.

Enquanto houver pendências, a opção **Submeter à aprovação** fica indisponível, com explicação fora do seletor de ações. Salvar rascunho, cancelar, registrar nota e outras ações continuam seguindo suas permissões próprias. Quando o plano estiver pronto, a submissão exige a ação explícita e seu motivo; o checklist não cria revisão nem submete automaticamente.

A orientação sobre aprovador informa apenas se existe alguém elegível e as regras: coordenação atual da equipe ou administração ativa, excluindo criador, executor e autores do plano. Não listar contas, nomes ou quantidades de candidatos nem divulgar vínculos de outras equipes. Ter um candidato não garante sua disponibilidade real nem reserva sua aprovação.

O diagnóstico é derivado e pode ficar desatualizado. A submissão reavalia plano, acesso, estado, versão, janela, executor, aprovador e referências dentro da transação existente. POST direto ou página antiga não contorna a regra. Se algo mudou, recusar com explicação atualizada, sem criar revisão, decisão, evento, novo autor ou incremento de versão. Conflito de versão conserva HTTP 409 e não é convertido em simples pendência de campos.

## Troca de equipe sem perder preenchimento — MEL-M02

Substituir o carregamento por GET isolado por uma **intenção de carregar executores no próprio formulário POST**, protegida por sessão e CSRF. O servidor reapresenta o formulário preenchido com a equipe selecionada e as opções atuais; só a intenção explícita de salvar chama o serviço de gravação. O carregamento deve funcionar sem JavaScript e com campos incompletos, sem exigir validação dos outros campos no navegador ou no servidor apenas para atualizar as opções. Intenção inválida ou erro no carregamento não pode ser interpretado como salvar.

Preservar os valores digitados, inclusive textos longos, quebras de linha, datas ainda inválidas, risco, justificativas e, na distribuição, o motivo. Não normalizar, truncar ou apagar esses valores durante o carregamento. Ao salvar, continuam valendo os limites, normalização e validação oficiais. Valores devem ser reapresentados com escape HTML.

Manter o executor se ele continuar elegível na equipe selecionada. Caso contrário, limpar somente essa seleção e explicar por quê; não escolher o primeiro técnico automaticamente. O rascunho continua aceitando executor a definir. Durante execução, continuam obrigatórios executor elegível e a mesma equipe, conforme as regras atuais de passagem de responsabilidade.

Conservar a versão recebida do formulário: carregar opções não renova uma versão antiga para permitir sobrescrita. Revalidar acesso, estado e escolhas permitidas pelo formulário/serviço atual. Cadastro usa equipes acessíveis; distribuição respeita as regras atuais de destino e de fase, sem criar restrição ou permissão nova por conveniência da interface.

Não enviar textos do plano em URLs nem armazená-los em sessão, cache persistente ou armazenamento do navegador. Não implementar salvamento automático. A preservação cobre o carregamento de executores e o retorno de validação/conflito; não promete recuperar um formulário após fechar a aba ou abandonar a página. Falha de carregamento deve reapresentar os valores recebidos e permitir corrigir/tentar novamente, sem gravar a mudança.

## Histórico legível — MEL-M04

O serviço atual registra `EventoMudanca.alteracoes` com marcadores de campos, sem valores completos anteriores. Para eventos **Plano atualizado** (`planejamento`), apresentar “Campos alterados: …” usando uma lista permitida dos campos de `PLANO` e seus rótulos, em ordem estável. Exemplo: “Impacto previsto; Plano de validação”. Não exibir chaves internas, como `autores_plano`, nem inventar valores antigos.

Eventos antigos com marcadores reconhecidos devem ganhar a mesma apresentação, sem regravar JSON. Se faltarem marcadores úteis ou houver chaves desconhecidas, manter autor/data/ação e indicar que a lista de campos não está disponível. O evento de cadastro não deve ser reinterpretado como prova de alteração de todos os campos ou de seu preenchimento. Outros eventos conservam a apresentação atual de situação, motivo e referências autorizadas.

Salvar um plano idêntico continua sem criar versão/evento. A consulta do histórico não produz escrita nem amplia acesso a mudanças, PRBs, ativos ou revisões. Comparação integral de rascunhos e valores antes/depois exigirá proposta própria de dados e retenção.

## Desenho previsto e limites

| Parte | Diretriz para a implementação futura |
| --- | --- |
| Avaliação de prontidão | Serviço de leitura reutilizável, com identificador de regra/campo, situação e mensagem; avalia todos os itens sem escrita e aceita um instante único do servidor |
| Submissão | Reutilizar as regras da avaliação dentro de `transicionar_mudanca`, após bloqueios, autorização e conferência de versão; não confiar em valores de prontidão enviados pelo cliente |
| Formulários e ações | Separar carregar opções de salvar; preservar formulário vinculado e versão; orientação indisponível na interface não substitui a validação do serviço |
| Consulta e histórico | Contexto autorizado e rótulos permitidos, sem novas tabelas, reconstrução de eventos ou inclusão de textos do plano em CSV/auditoria |
| Acessibilidade | Checklist com título e estados em texto, sem depender só de cor; links válidos, foco previsível, mensagens associadas e operação por teclado em desktop/celular |
| Dados e implantação | Expectativa de nenhuma migração, dependência nova ou mudança em `.env`/Compose; confirmar na implementação com `makemigrations --check --dry-run`. Uma necessidade de schema exige rever este desenho |

Pontos de partida no código: [serviços e regras](../helpdesk/mudancas.py), [formulários](../helpdesk/forms_mudancas.py), [contexto e respostas](../helpdesk/views_mudancas.py), [formulário HTML](../helpdesk/templates/helpdesk/mudancas/formulario.html), [detalhe/histórico](../helpdesk/templates/helpdesk/mudancas/detalhe.html), [modelos existentes](../helpdesk/models_mudancas.py) e [roteiro Chromium](../scripts/validar_fluxo_mudancas.py).

Permanecem fora: aprovação múltipla/emergencial, exceção de autoaprovação, agenda/execução automática, notificações e integrações externas, comparação completa de revisões, anexos de mudanças, novos estados, alteração de SLA/PRBs/ativos e ampliação do acesso de testadores. A configuração de contas para testes será feita somente nas massas temporárias; este plano não altera a instalação do operador.

## Critérios de aceite propostos

| ID | Critério verificável |
| --- | --- |
| AC-01 | Rascunho mínimo continua abrindo detalhe/fila sem executor, sem impor preenchimento completo para salvar |
| AC-02 | Uma consulta lista simultaneamente todas as pendências do plano salvo, em ordem estável, incluindo campos, janela, executor, aprovador e referências inválidas |
| AC-03 | Checklist identifica versão/instante avaliados e fornece links somente para ações autorizadas; conteúdo ainda não salvo não é anunciado como pronto |
| AC-04 | Consultar checklist, elegibilidade e histórico não modifica linhas, autores, estado, versão, revisões, decisões ou eventos |
| AC-05 | Plano pronto habilita a submissão para editor autorizado; qualquer pendência a explica como indisponível sem bloquear outras ações permitidas |
| AC-06 | Motivo obrigatório, independência, contingência e ciência da irreversibilidade conservam as regras atuais, inclusive para administrador |
| AC-07 | Mudança de horário, candidato, executor, equipe ou referência entre GET e POST é revalidada; falha não gera efeitos parciais |
| AC-08 | POST direto não contorna pendências; conflito de versão mantém HTTP 409 e acesso indevido conserva a recusa vigente |
| AC-09 | Carregar executores no cadastro conserva todos os outros valores, inclusive texto longo/HTML escapado, risco e data inválida, sem JavaScript |
| AC-10 | Carregar executores na distribuição conserva motivo e versão; executor elegível permanece e executor inválido é o único campo limpo, com explicação |
| AC-11 | Carregar opções não salva, cria MUD, autor, vínculo ou evento, não exige plano completo e não renova silenciosamente a versão |
| AC-12 | Equipes inválidas/inativas, destino não permitido e executor forjado são recusados; durante execução não é possível trocar a equipe |
| AC-13 | Textos não aparecem em URL/armazenamento persistente; retorno de erro de carregamento preserva o preenchimento recebido |
| AC-14 | Elegibilidade exclui criador, executor e autores; não revela identidade/quantidade de candidatos nem altera contas/permissões |
| AC-15 | Evento de atualização identifica exatamente os campos reconhecidos marcados, com nomes legíveis, autor/data e sem chaves internas |
| AC-16 | Eventos antigos, vazios, desconhecidos e de cadastro continuam consultáveis sem regravação ou invenção de valores; paginação permanece funcional |
| AC-17 | Plano idêntico não gera evento/versão; transições, revisões congeladas, decisões e referências atuais conservam suas regras |
| AC-18 | Solicitante, conta inativa e outra equipe não recebem conteúdo por detalhe, carregamento, checklist ou histórico, inclusive após transferência |
| AC-19 | Checklist, mensagens, controle indisponível e carregamento funcionam por teclado e no celular; ausência de cor/JavaScript não impede compreender/corrigir |
| AC-20 | Regressão, concorrência PostgreSQL, recuperação e roteiros existentes passam; dados/arquivos anteriores permanecem íntegros em ensaio de atualização isolado |

## Validação prevista para a entrega funcional

Testes de domínio e HTTP devem cobrir a avaliação agregada, paridade com a submissão, instante único, estados, matriz de papéis, ausência de efeitos e transações recusadas. Testes de formulário devem distinguir carregar/salvar, enviar POST forjado, conservar valores inválidos/longos, versão antiga e motivo. Histórico deve cobrir marcadores reais/legados/desconhecidos e escape HTML. Disputas PostgreSQL devem incluir invalidação de elegibilidade/referências entre avaliação e submissão; conservar os bloqueios e testes atuais.

Ampliar o roteiro MUD com quatro casos, em SQLite e PostgreSQL:

| Caso proposto | Percurso e evidência |
| --- | --- |
| MUD-11 — prontidão | Rascunho com várias pendências; links/correções; consulta sem escrita; estado pronto após salvar, incluindo janela e referências |
| MUD-12 — preenchimento | Cadastro e distribuição: carregar equipe preserva valores, limpar somente executor incompatível, tentar destino inválido e repetir sem JavaScript; confirmar ausência de escrita |
| MUD-13 — independência | Ausência de candidato bloqueia a opção com explicação; massa com candidato independente permite submeter; alteração de elegibilidade após consulta e POST direto são recusados sem revisão/evento |
| MUD-14 — histórico | Alterar campos conhecidos, salvar sem mudanças, consultar eventos legados/desconhecidos e conferir rótulos/escape/paginação sem conteúdo indevido |

Proposta: **14 cenários MUD e 43 no conjunto** (21 atendimento/inventário + 8 PRBs + 14 MUD), conservando os dez MUD atuais, inclusive o rascunho sem executor e a recuperação. Atualizar os totais do orquestrador e dos verificadores somente na implementação. Cada execução deve registrar versão/commit/backend reais, resultados novos, recuperação isolada e limpeza dos seis bancos temporários PostgreSQL. Não fixar a futura suíte em 749 testes: acrescentar os necessários e registrar a contagem executada, sem ignorados no PostgreSQL.

Também conferir configuração, ausência de migração pendente, SQLite em Linux/Windows, visual/acessibilidade, CSV e Excel/Open XML pelos fluxos atuais. Capturas novas devem identificar sua própria revisão; não substituir imagens anteriores. Os testes futuros não devem executar sobre o banco/arquivos da instalação em uso.

## Sequência de entrega e preservação dos dados

1. Revisar este plano documental e integrar sua proposta antes do PR funcional. VERSION continua 1.21.1 nesta etapa.
2. Implementar avaliação compartilhada e submissão, com testes de regras, papéis, atomicidade e concorrência.
3. Implementar carregamento seguro do formulário e orientação acessível, com testes de preservação e autorização.
4. Apresentar os campos no histórico, com cobertura de legados e sem alteração de dados antigos.
5. Executar regressões, quatro cenários novos e recuperação em massas isoladas; registrar resultados, revisão, limites e capturas. Acrescentar VERSION 1.22.0, notas e índice somente na entrega funcional.
6. Após revisão/checks, merge e publicação pelo fluxo existente, preparar atualização local própria: reutilizar `.env` e volumes, backup verificado antes de reconstruir e comparação das tabelas/sequências/arquivos após atualização e testes. Sem migração esperada, exigir igualdade dos dados anteriores; confirmar totais reais, sem restaurar sobre a origem para testar.

Esta revisão faz somente planejamento e conferência documental de fontes, links, critérios e escopo. Não implementa as melhorias, não executa os cenários propostos e não reatribui à v1.22.0 as validações da v1.21.1. A próxima decisão é revisar o escopo acima; a implementação e a instalação terão PR/evidências próprios.
