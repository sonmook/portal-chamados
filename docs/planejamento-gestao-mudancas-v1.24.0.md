# Planejamento da v1.24.0 — relatos, navegação, revisões e janela de mudanças

**Evolução:** planejamento integrado no PR #95, implementado no PR #96 com [validações próprias](relatorios/v1.24.0-2026-12-11.md), publicado e [instalado no Docker/Windows](relatorios/v1.24.0-windows-2026-12-11.md), com backup anterior e dados preservados. O texto abaixo preserva a proposta e a conferência documental de origem.

**Data da proposta:** 11/12/2026. **Situação na origem:** proposta para revisão, sem implementação. Código, Release e instalação continuavam na **v1.23.0**. Este PR incorpora a exploração já concluída e planeja MEL-M09–12; não atualiza o Docker nem publica uma versão funcional.

[Documentação](README.md) · [Progresso](progresso.md) · [Guia atual](gestao-mudancas.md) · [Exploração de origem](relatorios/v1.23.0-exploracao-mudancas-2026-12-11.md) · [Evidências](relatorios/evidencias/v1.23.0-exploracao-mudancas-2026-12-11.json) · [Capturas reais](imagens/v1.23.0-exploracao-2026-12-11/README.md)

## Objetivo e base

Dar retorno fiel sobre a gravação de relatos, facilitar a retomada do formulário, contextualizar as revisões comparadas e apresentar a condição temporal da janela na fila. As quatro melhorias compõem a entrega proposta, mantendo as regras de autorização, independência, versão e histórico existentes.

A main consultada está em `dcc4431babc831c81ebcc70ae71644cb57e775b7`, com o [PR #94](https://github.com/sonmook/portal-chamados/pull/94) integrado. A base funcional é a [v1.23.0 publicada](https://github.com/sonmook/portal-chamados/releases/tag/v1.23.0), commit instalado `8c25e1f5ebdc29f056e1b822dd3d528478d1cf9e`. A exploração foi registrada localmente no commit `5337e52` e é incluída neste PR, junto de seu JSON sanitizado e seis capturas, para que o planejamento seja revisável na main.

Na exploração de 11/12, sete contas independentes percorreram seis mudanças fictícias em banco/arquivos novos: sete revisões, seis decisões, três execuções e 47 eventos conferidos por leitura. Todas terminaram Concluída, Revertida, Falhou ou Cancelada. A instalação original manteve as mesmas 54 tabelas, 53 sequências, arquivo privado e `.env`. Esses resultados pertencem à exploração da v1.23.0; os **805 testes e 47 cenários** pertencem à atualização anterior. Nenhum desses números comprova implementação ou aprovação da v1.24.0.

| Melhoria / prioridade | Evidência de origem | Entrega proposta |
| --- | --- | --- |
| **MEL-M09 · P2 — relatos e feedback** | EXP24-15/16: relatos recolhidos; envio sem alteração anuncia histórico, mas registro 13 permanece 13 | Campos de relato visíveis na ação correspondente e mensagem baseada no resultado efetivamente confirmado pelo domínio |
| **MEL-M10 · P2 — posição e foco** | EXP24-05/20: preparação e erros agregados devolvem ao topo, com foco no BODY | Retomada do bloco de ação, resumo acessível e navegação aos campos, preservando o preenchimento |
| **MEL-M11 · P3 — contexto das revisões** | EXP24-11: comparação correta dos valores, sem contexto de submissão/decisão; “1 campos alterados” | Metadados das duas revisões e decisões existentes, com situações distintas e plural correto |
| **MEL-M12 · P3 — janela na fila** | EXP24-12/14: linha Aprovada mostra datas; é preciso abrir o detalhe para saber se a janela abriu | Condição temporal nas linhas Aprovadas, horário do servidor e acesso ao diagnóstico completo |

## MEL-M09 — salvar relatos e informar o resultado real

Ao preparar **Salvar relato sem alterar situação**, apresentar os cinco campos de relato disponíveis na execução fora da área recolhida, identificados como **opcionais**. Separar visualmente campos úteis de requisitos obrigatórios: a ação continua exigindo motivo válido e pode ser enviada sem alteração de relato, com retorno fiel dessa ausência de alteração. A matriz de requisitos não deve passar a exigir cinco relatos apenas porque eles estão visíveis. Os demais formulários mantêm sua orientação por ação e os campos complementares acessíveis.

Preservar os valores efetivos atuais: campo ausente ou vazio não apaga relato salvo; espaços enviados como texto continuam sujeitos à validação, assim como limites e normalização existentes. Preparar, trocar de ação e receber erros conservam todos os valores brutos, confirmações e versão, sem gravar. Falha não passa a exigir confirmação de sucesso, e restauração não passa a exigir um relato de execução inexistente nesse caminho.

O serviço deve comunicar explicitamente se houve gravação efetiva **após autorização, controle de versão, validação e bloqueios**, com contrato claro para seus chamadores. A view diferencia relato registrado de **nenhuma alteração necessária**, sem concluir isso apenas pela comparação de campos do POST com uma leitura anterior à transação. Não criar evento artificial, alterar data, incrementar versão ou preencher motivo no histórico para justificar uma mensagem de sucesso.

Um relato alterado conserva a situação e gera somente o evento/incremento correspondente. Relato idêntico ou ausente conserva todos os dados de negócio, inclusive data de atualização e sequências. Nenhum desses caminhos dispensa as regras de acesso, motivo, CSRF, intenção explícita e versão. A correção da mensagem não amplia quem pode registrar relatos nem contorna a independência do aceite.

## MEL-M10 — retomar a ação e os erros

No **formulário principal de ação do detalhe**, a resposta de preparação deve retomar a orientação da ação escolhida; uma recusa deve apontar o resumo dos erros e os campos correspondentes. O resumo precisa incluir erros gerais, de campo e de versão, com destinos válidos, texto explicativo e identificação acessível. Se houver erro dentro de campos complementares, abrir essa área para que o destino não fique oculto.

Prever âncora renderizada pelo servidor para reposicionar o bloco e navegação por teclado. Com JavaScript disponível, mover o foco de forma controlada ao resumo ou à orientação após a resposta pertinente, com indicação visual e sem disputar o foco do usuário. **Sem JavaScript**, o bloco deve continuar alcançável pela âncora, com ordem de leitura, links de erros e controles operáveis; não depender de script para preservar valores, orientar ou registrar. Não prometer foco programático em navegadores sem esse recurso.

Aplicar a retomada somente às respostas de preparação/recusa da ação enviada. Um GET normal do detalhe não deve saltar ou capturar foco indevidamente. Não estender automaticamente a mudança a cadastro, distribuição, notas e outros módulos. Manter os códigos de resposta existentes: preparação válida 200, formulário inválido 400 e conflito 409. Não usar redirecionamento que descarte o corpo inválido ou renove silenciosamente a versão. Textos, motivo, relatos e confirmações não podem ser transportados em query string, fragmento ou armazenamento do navegador; apenas identificadores fixos de navegação podem constar na âncora.

## MEL-M11 — contextualizar as revisões selecionadas

Para cada coluna A/B, apresentar **número da revisão, submissão (data/fuso e responsável), situação atual registrada da revisão** e, se existir, **decisão registrada (resultado, autor, data/fuso, parecer e ciência de irreversibilidade)**. Distinguir explicitamente situação da revisão de decisão histórica: uma revisão Invalidada pode conservar uma decisão Aprovada; isso não constitui autorização vigente para iniciar. Não inferir situação da revisão na data da submissão a partir do valor atual.

Usar somente registros já existentes. As identidades de submetente e decisor vêm dos vínculos armazenados; seus nomes exibidos pertencem ao cadastro atual, pois não há snapshot desses nomes. Não apresentar o nome atual como nome congelado nem usar cadastro atual para reconstruir equipe/executor históricos dos planos. Não acrescentar e-mail, nova navegação para perfis restritos ou informações de outra equipe.

Sem decisão, indicar sua ausência, mesmo que a revisão tenha sido retirada. Metadados legados indisponíveis devem receber indicação clara, sem fabricar autor, data, parecer ou ciência e sem regravar o banco. Preservar decisões de contas hoje inativas como fatos históricos, quando consultadas por usuário autorizado; isso não permite acesso a um visitante inativo.

A comparação dos valores permanece separada desse contexto: mesma revisão e ordem inversa funcionam como hoje; as contagens de campos iguais/alterados/indisponíveis continuam considerando os snapshots de plano, sem transformar decisões em diferenças de plano. Corrigir singular/plural para zero, um e vários campos.

Continuam válidas a autorização atual da mudança, a seleção de revisões dessa mesma mudança e a política de redação de referências. Os novos blocos não devem carregar conteúdo de PRB/ativo sem acesso. Parecer e identidades da própria mudança seguem as regras atuais de consulta e escape de texto; não se pressupõe redação automática de referências digitadas livremente no parecer. Carregar apenas os dois snapshots selecionados, com relações necessárias em lote e sem consultas por campo/linha.

## MEL-M12 — condição temporal na fila

Nas linhas **Aprovadas**, exibir um rótulo textual junto da janela: **Janela futura, Janela aberta, Janela encerrada** ou **Janela indisponível** quando os dados forem insuficientes/inválidos. Conservar as datas já exibidas. Outras situações não ganham um diagnóstico de prontidão que não se aplique ao seu fluxo.

Usar um instante do servidor por resposta/página, com indicação de avaliação e fuso **America/Sao_Paulo**, e a mesma classificação temporal do detalhe: `início <= agora < fim`. Antes do início é futura; exatamente no início é aberta; exatamente no fim é encerrada. Compartilhar a classificação de janela sem chamar toda a avaliação de autorização e referências individualmente para cada linha da fila. Manter o número de consultas limitado pela página, sem N+1 adicional por mudança.

O rótulo informa **somente a janela**. Uma janela aberta pode coexistir com autorização perdida ou referência inválida; não usar “Pronta para executar”. Disponibilizar acesso autorizado à seção de condições do detalhe, onde os demais impedimentos são reavaliados. Não acrescentar botão de início na fila, contagem regressiva obrigatória, atualização automática ou reserva de autorização. Recarregar a página sem JavaScript permite reconhecer a mudança temporal; o POST de início continua revalidando as regras sob transação.

**Decisão de escopo:** nesta entrega não serão acrescentados filtro de condição temporal nem coluna nova no CSV. Preservar os filtros atuais, os contadores, a paginação de 20, a ordenação e o contrato de exportação administrativa: BOM/UTF-8, `;`, dez colunas, recorte completo e neutralização de fórmulas. “Autorização vigente” permanece com seu significado atual, sem ser substituída pela condição da janela.

## Compatibilidade e escopo excluído

Expectativa de implementação **sem migração, novo modelo, dependência, configuração, mudança de Compose ou `.env`**. Não há backfill nem regravação de relatos, revisões, decisões, datas, participantes ou eventos. Se o desenho exigir alteração estrutural, revisar o plano antes de incluí-la na entrega funcional.

Continuam fora: novos estados, reabertura/exclusão de finais, aprovação múltipla ou emergencial, autoaprovação, remoção de independência, anexos/notificações/integrações de mudanças, SLA, alteração dos objetos relacionados, acesso de outros testadores e preparação operacional. Este PR é documental e não cria contas, modifica permissões ou usa a instalação para ensaios.

Pontos de partida: [serviços e transações](../helpdesk/mudancas.py), [formulários](../helpdesk/forms_mudancas.py), [views e consultas](../helpdesk/views_mudancas.py), [comparação de snapshots](../helpdesk/revisao_mudancas.py), [modelos atuais](../helpdesk/models_mudancas.py), [formulário de ação](../helpdesk/templates/helpdesk/mudancas/acao.html), [campos](../helpdesk/templates/helpdesk/mudancas/campo.html), [comparação](../helpdesk/templates/helpdesk/mudancas/comparacao.html), [fila](../helpdesk/templates/helpdesk/mudancas/lista.html) e [estilos](../helpdesk/static/helpdesk/css/portal.css). Modelos são referência de compatibilidade, sem mudança prevista.

## Critérios de aceite propostos

| ID | Melhoria | Critério verificável |
| --- | --- | --- |
| AC24-01 | M09 | Salvar relato apresenta os cinco relatos disponíveis sem recolhê-los, com indicação opcional separada dos requisitos obrigatórios |
| AC24-02 | M09 | Ausente/vazio não apaga valor salvo; texto inválido, espaços, limites e normalização seguem as regras atuais; preparar conserva os valores brutos |
| AC24-03 | M09 | Relato sem alteração recebe mensagem fiel de nenhuma alteração, sem evento, incremento de versão, mudança de datas ou avanço de sequência |
| AC24-04 | M09 | Relato alterado grava valores e um único evento/incremento, conservando situação; reenvio antigo não duplica a gravação |
| AC24-05 | M09 | O resultado de gravação vem do domínio depois das verificações e bloqueios; chamadores e retornos têm testes de contrato, sem inferência insegura na view |
| AC24-06 | M09 | Mesmo no caminho sem alteração, intenção, CSRF, motivo, autorização e versão são exigidos; conflito conserva 409 e não grava |
| AC24-07 | M09 | Outras ações conservam requisitos e independência, inclusive restauração sem novo relato de execução e falha sem confirmação de sucesso |
| AC24-08 | M10 | Preparação válida retoma a orientação da ação; com JavaScript o foco vai ao destino acessível sem gravar nem perder campos/versão |
| AC24-09 | M10 | Recusas 400/409 mostram resumo navegável, incluindo erros gerais/versão; campos complementares com erro ficam abertos e destinos existentes |
| AC24-10 | M10 | Sem JavaScript, âncora, ordem de leitura, links e teclado permitem retomar/preencher a ação; Preparar continua sem exigir formulário completo |
| AC24-11 | M10 | GET comum não captura foco/posição; a retomada se aplica somente à preparação/recusa do formulário principal enviado |
| AC24-12 | M10 | Intenções e códigos HTTP são preservados; textos e confirmações não vão para URL/armazenamento local e não se renovam versões silenciosamente |
| AC24-13 | M10 | Desktop e celular apresentam foco visível, resumo/campos identificados e navegação sem depender de cor, mouse ou JavaScript para concluir o fluxo |
| AC24-14 | M11 | As colunas identificam número, submissão e autor, usando datas originais e identidades vinculadas com nomes atuais explicitamente não congelados |
| AC24-15 | M11 | Situação da revisão e decisão registrada são distintas; aprovação preservada em revisão Invalidada não parece autorização vigente; ciência é exibida conforme registro |
| AC24-16 | M11 | Revisão sem decisão e metadados indisponíveis têm orientação; não há inferência/backfill ou erro 500 para o legado tratado |
| AC24-17 | M11 | Autorização atual, revisão da mesma mudança e referências redigidas permanecem; outra equipe, solicitante e visitante inativo não recebem conteúdo |
| AC24-18 | M11 | Mesma revisão e inversão mantêm contexto correto; metadados não alteram contagem de diferenças de plano; singular/plural funciona para zero/um/vários |
| AC24-19 | M11 | Consulta não grava e carrega somente os snapshots escolhidos, inclusive revisões antigas além da página atual, sem N+1 por campo |
| AC24-20 | M11 | Autor/parecer/textos são escapados, legíveis em celular/teclado; não surgem e-mails, perfis restritos ou nomes históricos inventados |
| AC24-21 | M12 | Linhas Aprovadas mostram janela futura/aberta/encerrada/indisponível e datas; outros estados não recebem prontidão indevida |
| AC24-22 | M12 | Uma avaliação por resposta usa relógio do servidor, fuso explícito e fronteiras `início <= agora < fim`, sem relógio do navegador |
| AC24-23 | M12 | Detalhe e fila compartilham classificação temporal; fila não executa o diagnóstico completo por linha nem acrescenta N+1 |
| AC24-24 | M12 | Janela aberta não é rotulada como autorização/prontidão; link respeita acesso ao diagnóstico; não existe início automático ou ação de execução na fila |
| AC24-25 | M12 | Recarregar, filtrar e paginar são somente leitura; ordenação, contadores e escopo de acesso permanecem, inclusive com mais de 20 registros |
| AC24-26 | M12 | CSV mantém dez colunas, recorte, BOM/UTF-8, `;`, proteção de fórmulas e sentido de autorização vigente; nenhum filtro temporal novo é introduzido |
| AC24-27 | Geral | Consultas, preparações, recusas e ausência de alteração preservam dados de negócio, relacionados e arquivos; gravações legítimas mantêm seus efeitos previstos |
| AC24-28 | Geral | Aprovação e aceites continuam independentes de autores/participantes, inclusive após passagem, reversão e perda de elegibilidade; POST direto não contorna regras |
| AC24-29 | Geral | Não há migração pendente, nova dependência ou configuração necessária; registros antigos, nulos e snapshots permanecem intactos |
| AC24-30 | Geral | Ensaio em cópia fictícia v1.23.0 compara integralmente tabelas, metadados, sequências e arquivos, antes/depois da atualização e validações; recuperação usa destino novo |
| AC24-31 | Geral | Suítes anteriores e MUD-19–22 passam com revisão/backend reais, novos indicadores exigidos pelo orquestrador, recuperação e limpeza de temporários comprovadas |
| AC24-32 | Geral | Entrega funcional registra evidências próprias; publicação/atualização local têm etapas separadas, `.env`/volumes mantidos e backup anterior verificado antes da troca de código |

## Testes previstos para a implementação

### Domínio, formulários e HTTP

| Grupo | Casos e verificações esperados |
| --- | --- |
| M09 / AC24-01–07 | Reproduzir primeiro a confirmação enganosa na v1.23.0. Testar relato ausente, vazio, idêntico, alterado, múltiplos campos, espaços, limites e normalização; conferir mensagem, estado, datas, valores, versões, eventos e sequências. Preparar não grava. Cobrir intenção ausente/forjada, CSRF, motivo inválido, acesso perdido, versão antiga e reenvio. Preservar contratos dos chamadores do serviço e requisitos das demais ações. |
| M10 / AC24-08–13 | Verificar destinos únicos de âncora, resumo/links para campos, erros gerais e versão, abertura dos complementares e preservação de todos os valores. Distinguir GET, preparação 200, inválido 400 e conflito 409. Exercitar preparação com valores incompletos e sem JavaScript; foco programático é coberto no navegador com JavaScript. |
| M11 / AC24-14–20 | Revisões pendente/aprovada/reprovada/retirada/invalidada, decisão existente/ausente, ciência, decisor hoje inativo e nome atual renomeado. Mesma/inversa, zero/uma/muitas revisões, plano igual com decisões diferentes, singular/plural e textos escapados/longos. Metadados legados indisponíveis em testes de apresentação sem violar constraints da instalação; nenhum dado histórico preenchido artificialmente. Consultas e sigilo após transferência/revogação são medidos. |
| M12 / AC24-21–26 | Antes/no início/antes do fim/no fim/depois da janela com relógio determinístico; dados insuficientes/legados, todos os estados, janela aberta com autorização perdida/referência inválida. Um instante por página e diagnóstico somente no detalhe; medir consultas com 1 e 20 linhas. Filtros combinados, mais de 20 registros, paginação, contadores, links autorizados e CSV completo conciliados. |
| Preservação / AC24-27–32 | Comparar estados e inventários de negócio nas leituras/recusas; manter testes de bloqueios/independência e relações. Conferir ausência de migração, compatibilidade, recuperação em cópia e origem intacta. |

Partir de [testes de execução/revisões](../helpdesk/test_execucao_revisoes_mudancas.py), [preparação](../helpdesk/test_preparacao_mudancas.py), [integridade](../helpdesk/test_mudancas_integridade.py), [domínio](../helpdesk/test_mudancas.py) e [concorrência](../helpdesk/test_execucao_mudancas_concorrencia.py). Novos casos podem ficar em arquivo próprio de consulta/relatos, sem duplicar testes que apenas espelhem a implementação.

### Disputas PostgreSQL

Manter a suíte atual e acrescentar casos necessários ao resultado efetivo de M09: relato versus outra gravação/passagem com a mesma versão; reenvios concorrentes; resultado sem alteração versus perda de autorização. Usar conexões distintas e sincronização determinística, conferindo resultados válidos de cada ordem e que o retorno não anuncia evento que não ocorreu. Não mudar ordem de bloqueios nem aceitar versão antiga por ser envio idêntico.

A indicação de janela da fila não precisa bloquear linhas: ela é diagnóstico temporal de leitura. Preservar os testes de início versus expiração/revogação, com revalidação sob os bloqueios existentes. Teste exclusivo de PostgreSQL ignorado em SQLite não é resultado PostgreSQL aprovado.

### Navegador, acessibilidade e orquestrador

Acrescentar quatro cenários ao [roteiro Chromium](../scripts/validar_fluxo_mudancas.py), nos backends SQLite e PostgreSQL, mantendo MUD-01–18:

| Caso proposto | Critérios principais | Evidência esperada |
| --- | --- | --- |
| **MUD-19 — relatos e confirmação** | AC24-01–07, 27–28 | Relatos visíveis/opcionais; envio vazio/idêntico sem evento com mensagem correta; alteração efetiva com um evento; texto e conflito preservados, inclusive passagem de executor |
| **MUD-20 — retomada da ação** | AC24-08–13, 27 | Plano longo, preparação e erros abaixo da dobra; scroll/destino/foco com JavaScript, resumo e navegação por teclado; fallback sem JavaScript; erros em complementares e versão antiga |
| **MUD-21 — contexto das revisões** | AC24-14–20, 27–28 | Reprovada/aprovada, aprovação invalidada e retirada sem decisão; ciência, parecer, mesma/inversa, plural, dados ausentes e sigilo após transferência; leituras sem escrita |
| **MUD-22 — janela na fila** | AC24-21–28 | Futura/aberta/encerrada, fronteiras controladas, mais de uma página, link ao detalhe sem prontidão indevida, filtro/CSV com contrato preservado e atualização sem JavaScript |

Previsão de **22 cenários MUD e 51 no conjunto**: 21 de atendimento/inventário, oito de PRBs e 22 de mudanças. A quantidade final de testes Django será a realmente executada, sem fixá-la nos 805 anteriores. Casos de fronteira podem usar relógio controlado em testes; não alterar o relógio do operador ou datas da instalação.

Na implementação, atualizar o [orquestrador](../scripts/homologar_navegador.py), verificadores e testes de contrato para exigir os quatro novos códigos e **quatro indicadores específicos de M09–12**, além dos indicadores atuais. Relatórios ausentes, antigos, com revisão/backend/versão divergentes, caso ou indicador omitido/falso devem ser recusados. Conferir que esse consumo existe; apenas acrescentar campos ao JSON não prova a melhoria.

Manter as três massas/processos independentes, restauração em cópia e, no PostgreSQL, comprovação dos seis bancos temporários criados/removidos. Registrar capturas reais com revisão e origem, desktop e celular (por exemplo, 1366 e 390 px), teclado, foco visível, escape e textos longos. Acessibilidade automatizada não substitui a verificação de foco/leitura. Executar as regressões completas SQLite (Linux/Windows) e PostgreSQL, verificações de atualização/migrações, interface, dependências, CSV e Excel/Open XML conforme os workflows existentes.

Comandos de referência **para a implementação em checkout e massas próprios**, não executados por este plano:

```sh
python scripts/validar_atualizacao.py
python manage.py test --settings=core.settings_postgres_test --verbosity 1
python scripts/homologar_navegador.py
python scripts/homologar_navegador.py --postgresql
```

Dependências, navegador, serviços e perfil devem estar preparados conforme [desenvolvimento](desenvolvimento.md) e [PostgreSQL de testes](postgresql-testes.md). Não apontar ensaios/fixtures para os volumes da instalação.

## Sequência de entrega e preservação dos dados

1. Revisar/integrar este planejamento e a exploração incorporada. Este PR mantém VERSION **1.23.0**, código, migrações, dependências, workflows, Compose, configuração e notas publicadas.
2. Em PR funcional próprio, reproduzir M09 e corrigir o resultado de gravação/feedback, com regressões de domínio/HTTP e contratos dos chamadores. Depois ajustar campos e navegação acessível, conservando requisitos e intenções.
3. Acrescentar contexto autorizado da comparação e classificação temporal compartilhada da fila, com medições de consulta, sigilo e legados. Manter exportação, bloqueios e estados atuais.
4. Ensaiar atualização sobre **cópia fictícia da v1.23.0** com rascunho sem executor, relatos, revisões reprovadas/retiradas/invalidadas, decisões, passagens, reversões, finais, referências e arquivos. Registrar inventário integral antes da troca de código e compará-lo depois da atualização e depois das validações. Sem migração, exigir igualdade de todas as tabelas/linhas/hashes, metadados Django, sequências e mídias anteriores, sem exceções silenciosas. Alterações legítimas dos casos de teste ocorrem em outra massa; não confundir com a comparação da origem preservada.
5. Conferir ausência de migração/configuração/dependência nova e executar os testes previstos, incluindo recuperação em destino novo e comparação de conteúdo/arquivos. Não resetar banco, apagar volumes, ajustar datas/estado na origem ou regravar históricos para fazer a validação passar. Se houver divergência, investigar e registrar antes de declarar preservação.
6. Registrar revisão, backend, contagens reais, capturas, limites e checks no PR funcional. Somente essa entrega altera VERSION/notas/índice para **1.24.0**; merge, publicação e instalação têm confirmações próprias.
7. Depois de integração/publicação, fazer a atualização local em tarefa própria: confirmar tag/commit e montagens, **reutilizar `.env` e volumes existentes**, pausar escritores e criar/verificar backup com a **imagem anterior antes de trocar código/reconstruir**. Conferir manifesto, lista exata e hashes; copiar o backup e preservar a imagem anterior.
8. Atualizar pelo inicializador oficial, conferir saúde/versão/migrações e executar `-ValidarCompleto` e `-HomologarNavegador` no perfil previsto. Comparar integralmente o inventário anterior após atualização e novamente após validações, incluindo metadados. Registrar totais reais, sem impor 54/53/1 como contagem de toda instalação futura. Ensaios de retorno usam destino novo, com código/banco/arquivos compatíveis, mantendo a origem intacta.
9. Não publicar `.env`, seu hash, credenciais, dumps, inventários completos, nomes privados ou caminhos pessoais. Usar apenas resumos sanitizados e massa fictícia nas evidências do PR.

## Validação desta revisão documental

O escopo foi confrontado com serviços, formulários, modelos, views, templates, comparação, testes e orquestrador atuais. A conferência documental local passou em 11/12/2026: **32 critérios únicos**, rastreabilidade M09–12, quatro casos novos e aritmética 22/51; **381 links locais e quatro âncoras** nos dez Markdown alterados/novos; JSON, hashes das seis capturas, 11 fontes locais e 14 arquivos de código da exploração. `git diff --check origin/main` passou e os 17 arquivos do PR são somente documentação/evidências. O checkout instalado permaneceu limpo no mesmo commit e o `.env` original foi conferido inalterado, sem publicar seu hash.

Este planejamento não executa nem aprova os testes funcionais previstos. Os resultados anteriores mantêm suas revisões e limites; eventuais checks disparados automaticamente pelo PR validam o código atual, sem comprovar funcionalidades ainda não implementadas. A instalação, `.env`, contas e dados existentes não são modificados por este PR.
