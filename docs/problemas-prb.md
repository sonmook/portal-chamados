# Problemas / PRBs

[Documentação](README.md) · [Plano aprovado](planejamento-problemas-prb.md) · [Notas v1.20.0](releases/v1.20.0.md) · [Validação e limites](relatorios/v1.20.0-2026-12-02.md)

O módulo registra uma investigação interna da TI sobre falhas recorrentes ou uma causa comum a vários atendimentos. Cada PRB tem número próprio, equipe, responsável opcional, investigação, notas, vínculos e resultados preservados por ciclo.

**Disponibilização:** v1.20.0 integrada no [PR #81](https://github.com/sonmook/portal-chamados/pull/81) e [publicada em Releases](https://github.com/sonmook/portal-chamados/releases/tag/v1.20.0). O operador aprovou 693 testes PostgreSQL e 29 cenários Chromium no Windows. [Registro local e limites](relatorios/v1.20.0-windows-2026-12-02.md). Os registros anteriores de Windows continuam identificados por versão.

Em 03/12/2026, o assistente conferiu diretamente 14 pontos do fluxo pela interface administrativa local, incluindo dois ciclos, nota/vínculos preservados e chamado com prazo/situação originais. [Exploração e limites](relatorios/v1.20.0-exploracao-prbs-2026-12-03.md). A continuidade proposta é a [Gestão de Mudanças v1.21.0](planejamento-gestao-mudancas.md), ainda em planejamento; o vínculo futuro não resolverá PRBs nem chamados automaticamente.

## Usar o módulo

1. Abra **Problemas → Novo problema**. Escolha a equipe e use **Carregar técnicos** antes de preencher o cadastro. Informe título, descrição, sintoma, impacto opcional e prioridade. Deixe sem responsável para manter na fila, ou escolha um técnico ativo da equipe.
2. Um integrante pode **Assumir problema** quando está sem responsável. O administrador também pode conduzir a investigação diretamente, sem se cadastrar como técnico da equipe. A coordenação e o administrador usam **Responsabilidade** para atribuir, devolver à fila ou transferir, com motivo.
3. Em **Investigar**, registre diagnóstico, contorno, causa raiz, confirmação, solução definitiva e como a solução foi validada. Salvar esses campos preserva a situação; use **Alterar situação** para iniciar investigação, iniciar tratamento ou resolver.
4. Use **Notas de investigação** para contribuições internas. Membros atuais da equipe podem registrar notas até a resolução, inclusive enquanto o PRB aguarda aceite. As notas existentes não oferecem edição ou exclusão.
5. Relacione vários chamados e equipamentos pelos seletores do detalhe. Remoções exigem motivo e preservam o vínculo anterior no histórico; selecionar novamente a mesma referência a reativa, sem duplicar o par.
6. Depois da resolução, a coordenação ou o administrador registra o parecer e **Aceita e encerra**. Se a falha voltar, uma reabertura justificada inicia outro ciclo.

As informações são texto: marcação HTML é exibida literalmente. O módulo não envia notificações de chamado nem mensagens externas.

## Situações e resultados

| Origem | Ação / destino | Condição |
| --- | --- | --- |
| Aberto | Em investigação | Responsável elegível ou administrador; assumir a fila também inicia a investigação |
| Em investigação | Em tratamento | Diagnóstico preenchido e motivo |
| Em tratamento | Em investigação | Justificativa para retomar a análise |
| Em investigação / Em tratamento | Resolvido | Diagnóstico, causa raiz e confirmação, solução definitiva e validação preenchidos |
| Resolvido | Encerrado | Coordenação atual ou administrador registra o parecer de aceite |
| Aberto / Em investigação / Em tratamento | Cancelado | Responsável, coordenação ou administrador registra o motivo |
| Resolvido / Encerrado / Cancelado | Em investigação, novo ciclo | Reabertura justificada por responsável elegível, coordenação atual ou administrador |

Um contorno temporário não resolve o problema. **Erro conhecido** é uma informação derivada da causa confirmada e do contorno preenchido; não constitui outra situação. Confirmar a causa exige diagnóstico e causa raiz.

Cada resolução ou cancelamento cria um resultado próprio. Cancelamento não é resolução bem-sucedida e não exige inventar causa ou solução. O aceite de encerramento registra outro evento, sem reescrever o resultado da resolução.

Reabrir preserva os resultados, as notas e os vínculos existentes. O novo ciclo começa sem diagnóstico, contorno, causa, confirmação, solução ou validação; mantém título, descrição, sintoma, impacto e prioridade. Se o responsável perdeu elegibilidade, retorna à fila. Se a equipe histórica está inativa, somente o administrador reabre, direcionando à triagem ativa, sem responsável.

## Acesso

| Papel atual | Operações |
| --- | --- |
| Administrador ativo | Consulta e operação em todas as equipes; CSV e consulta no painel Django |
| Coordenador da equipe ativa | Consulta, cadastro, edição do cadastro, vínculos, notas, distribuição, transferência, cancelamento, reabertura e aceite de encerramento |
| Responsável técnico ativo integrante da equipe | Consulta, edição do cadastro, vínculos, notas, investigação, resolução, cancelamento e reabertura |
| Outro integrante ativo da TI | Consulta, cadastro, contribuição por notas e assumir um PRB da fila |
| Solicitante / responsável pelo uso de equipamento / outra equipe | Sem acesso ao PRB, mesmo que possa consultar um chamado ou utilize um equipamento relacionado |

Um coordenador só investiga ou resolve quando também é o responsável designado. Cadastro e investigação são editáveis nos estados de trabalho; a resolução congela seu resultado. Atribuição, transferência, vínculos e notas continuam disponíveis enquanto aguarda encerramento. Encerrados e cancelados exigem reabertura para novas alterações.

A equipe anterior perde o acesso após uma transferência. A equipe de destino passa a consultar o histórico interno, preservando a autoria e a equipe de cada conclusão. Remover o integrante ou inativar a equipe também revoga o acesso técnico. O Django Admin permite somente consulta dos novos registros por administrador; escrita e exclusão não são oferecidas.

## Chamados e equipamentos relacionados

Novas inclusões exigem a mesma equipe atual do PRB e acesso técnico ao alvo, inclusive para administradores. Equipamento baixado não aceita novo vínculo. A responsabilidade de uso do equipamento não concede acesso interno.

| Mudança posterior | Apresentação no PRB |
| --- | --- |
| Chamado muda para equipe sem acesso do leitor | Número, título e link são ocultados; aparece **Referência indisponível**, inclusive em eventos e ciclos anteriores |
| Equipamento muda de equipe ou nome | Patrimônio e nome do vínculo permanecem como referência histórica interna; o cadastro atual só recebe link se o leitor ainda tem acesso próprio |
| Vínculo é removido | O par e os eventos permanecem; os resultados de ciclos anteriores não são alterados |
| PRB muda de equipe | O histórico é preservado, mas referências continuam sujeitas à autorização atual de cada alvo |

O detalhe do chamado e do ativo mostra somente PRBs que o leitor pode consultar. Solicitantes não recebem título, número, contagem ou link de investigação. Títulos e textos dos chamados não são copiados automaticamente para os resultados ou o CSV de PRBs.

Resolver, cancelar, encerrar ou reabrir um PRB não muda situação, responsável, prazo, conversa, ciclos, notificações, conquistas ou indicadores de atendimento dos chamados relacionados. Transferir um chamado ou equipamento continua sendo uma operação explícita do módulo correspondente.

## Fila e exportação

A lista oferece busca por número/título e filtros de situação, prioridade, equipe, responsável e confirmação de causa. Os seletores respeitam o acesso. O resumo conta os problemas do recorte em trabalho, aguardando encerramento e terminais; não soma ciclos como se fossem novos problemas.

O CSV é administrativo, com todos os problemas filtrados, independentemente da página. Usa UTF-8/BOM, separador `;`, proteção de fórmulas, uma linha por PRB e datas locais com fuso. Exporta a investigação do ciclo atual; após reabertura os campos ficam vazios, sem recuperar silenciosamente dados do ciclo anterior. Os resultados antigos permanecem no detalhe.

## Consistência e pendências

Todas as mutações exigem sessão, POST/CSRF, autorização atual, versão de edição e transação. Uma página desatualizada recebe conflito 409 e preserva o preenchimento para revisão. Operação sem mudança não cria novo evento; falha na auditoria desfaz a alteração inteira.

O bloqueio transacional segue equipes por PK, PRB, chamados e ativos envolvidos, e usuários. Para compatibilidade com a edição de contas existente, os administradores ativos são bloqueados primeiro entre os usuários, seguidos dos usuários envolvidos por PK. Mudanças de equipe dos alvos são revalidadas antes de aceitar o vínculo. Nenhuma nova equipe é bloqueada depois de adquirir usuários.

Desativação/rebaixamento de técnico, remoção da equipe e inativação de equipe com PRBs pendentes exigem redistribuição. **Resolvido**, aguardando aceite, ainda é pendente. Encerrados e cancelados preservam as referências históricas.

## Atualização e recuperação

A migração **0032_problemas_prb** acrescenta seis modelos e constraints; não converte textos antigos em problemas nem reescreve chamados, ativos ou ciclos existentes. O inicializador normal aplica a migração na atualização.

Faça backup compatível antes de atualizar. Recuperação exige a mesma revisão de código, banco e arquivos privados. Reverter a migração apaga registros de PRBs; não é um procedimento de recuperação. O perfil operacional continua SQLite; PostgreSQL permanece o ambiente isolado de testes.

No clone Windows, execute um comando por vez para atualizar:

```powershell
git pull --ff-only
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar-postgres-teste.ps1
```

Os comandos do operador permanecem `-ValidarCompleto` e `-HomologarNavegador`. A homologação executa processos independentes: os **21 cenários de atendimento/inventário** e **oito cenários de PRBs**, com massas e cópias recuperadas próprias. O resumo só aprova se os dois roteiros e suas limpezas terminarem corretamente.

| Evidência | Local na pasta copiada pelo inicializador |
| --- | --- |
| Atendimento / inventário | `resultados.json`, capturas e exportações na raiz |
| Problemas / PRBs | `prbs/resultados.json`, capturas e `prbs/problemas.csv` |
| Resumo dos 29 cenários | `resumo.json` |

Os JSONs identificam versão, revisão quando disponível, backend, cenários e recuperação. No PostgreSQL, cada roteiro cria e remove origem/cópia: quatro bancos temporários ao todo. A origem fictícia do ensaio SQLite → PostgreSQL também inclui PRBs, notas, vínculos e dois resultados distintos, com conferência de dados e sequências após importar/restaurar.

## Limites desta entrega

Sem anexos ou notificações próprios de PRB, SLA de problema, automação de descoberta de equipamentos, CMDB, colaboração entre várias equipes, aprovação de mudanças ou relatório Excel de PRBs. Evidências adicionais podem permanecer nos chamados, com os downloads privados e permissões existentes. Testes automatizados não equivalem a teste de carga nem a homologação de uma instalação pública.
