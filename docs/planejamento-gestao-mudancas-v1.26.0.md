# Planejamento da v1.26.0 — navegação e recuperação em Gestão de Mudanças

**Data:** 26/12/2026. **Situação:** proposta para revisão. Este PR incorpora a exploração da v1.25.0 e planeja MEL-M17–20; a implementação, seus testes e a atualização Docker serão entregas posteriores. Código, Release e instalação permanecem na **v1.25.0**.

[Documentação](README.md) · [Progresso](progresso.md) · [Guia atual](gestao-mudancas.md) · [Exploração de origem](relatorios/v1.25.0-exploracao-mudancas-2026-12-26.md) · [Evidências sanitizadas](relatorios/evidencias/v1.25.0-exploracao-mudancas-2026-12-26.json) · [Capturas reais](imagens/v1.25.0-exploracao-mudancas-2026-12-26/README.md)

## Objetivo, base e evidências

**Manutenção posterior no mesmo PR:** [exceção temporária controlada do Pillow](relatorios/triagem-pillow-pr101-2026-12-26.md), autorizada pelo mantenedor em 26/12/2026, com auditoria integral, guardas e prazo máximo 02/01/2027 00:00 UTC. Essa manutenção altera CI/ferramentas e tem validações próprias; a conferência documental original do planejamento, no commit `18923abfe9cc6ad8d2b43a2fab43457717a9202f`, conserva suas contagens e escopo históricos. As quatro melhorias funcionais continuam previstas.

Dar um retorno claro após transferir uma mudança, orientar o retorno de um plano reprovado, localizar mudanças por condição temporal da janela e facilitar a leitura do rascunho em conflito. Manter as regras de acesso, revisão independente, execução, aceite e controle de versão já existentes.

Main consultada: `7bd48293f3af4d687466c8ed1068e652fa6f6a4f`, com o [PR #100 integrado](https://github.com/sonmook/portal-chamados/pull/100). A base funcional é a [v1.25.0 publicada](https://github.com/sonmook/portal-chamados/releases/tag/v1.25.0), instalada no commit `a673b633e13fbd09e1abaa5fb61ad7a70e4d9825`. O registro da exploração, commit `94ff04be447d9a6df6a8d869b4ce1967b5e90d90`, é incorporado a esta branch documental, incluindo relatório, JSON sanitizado e oito capturas. As indicações de publicação no JSON conservam a etapa da exploração local; este PR é uma etapa posterior.

Na exploração, sete contas independentes percorreram seis mudanças fictícias até Concluída, Revertida, Falhou e três Canceladas. Conferidas sete revisões, seis decisões, três execuções, uma nota e 48 eventos, sem lacunas. As comparações integrais confirmaram mesmas 54 tabelas, 53 sequências, um arquivo privado e `.env` da instalação; essas contagens descrevem aquela instalação e não são metas universais. Os 855 testes/55 cenários pertencem à atualização de 19/12 e não foram repetidos pela exploração nem por este planejamento local.

| Melhoria / prioridade | Origem | Entrega planejada |
| --- | --- | --- |
| **MEL-M17 · P2 — retorno após transferência** | EXP26-10–12/14: transferência gravada e acesso anterior retirado, mas o coordenador de origem termina em 404 | Destino ainda permitido e confirmação fiel, mantendo detalhe para quem conserva acesso e todas as recusas atuais |
| **MEL-M18 · P3 — retomada após reprovação** | EXP26-01/02: retorno dentro do seletor geral, sem orientação específica no cabeçalho; reconfirma EXP25-02 | Parecer e próximo passo contextualizados, com navegação até a ação permitida e retorno explicitamente registrado |
| **MEL-M19 · P3 — filtro temporal da fila** | EXP26-08/09/16: Aprovada inclui janela futura e encerrada, sem filtro próprio; reconfirma EXP25-11 | Filtro GET de janela aplicado antes de contadores/paginação, também no CSV administrativo, com um instante por requisição |
| **MEL-M20 · P3 — diferenças no rascunho em conflito** | EXP26-05/06/22: recuperação funciona; localizar diferenças exige ler duas listas completas | Resumo dos valores diferentes/indisponíveis, entre o rascunho enviado e a versão salva autorizada, sem mescla ou renovação da versão |

M17 é o defeito novo de retorno de navegação observado; M18/M19 promovem observações anteriores reconferidas. M20 refina a recuperação entregue em MEL-M13: não pressupõe perda do rascunho, sobrescrita ou falha da preservação já validada.

## MEL-M17 — confirmar a transferência sem devolver uma página restrita

Após o serviço de distribuição concluir uma gravação, conferir o acesso atual do autor à mudança usando a mesma seleção autorizada do detalhe. Se continuar acessível, manter o retorno ao detalhe; se deixar de ser acessível pela transferência, retornar à fila permitida de Gestão de Mudanças. A confirmação nessa fila deve informar sucesso sem apresentar conteúdo do registro agora restrito, nomes ou links adicionais. Não usar um destino fornecido livremente pelo navegador.

A escolha de destino ocorre depois do sucesso e não participa da autorização da gravação. Não conceder acesso para exibir a confirmação, desfazer a transferência, efetuar outra gravação no GET ou repetir a operação. Administração que continua com acesso permanece no detalhe. Acesso direto posterior do coordenador anterior ao detalhe continua recusado conforme a regra atual; o destinatário continua vendo apenas as referências autorizadas.

Conflitos 409, erros 400, falta de permissão e preparação de executores conservam seus contratos: valores/motivo/versão preservados quando cabível, sem mensagem de sucesso nem redirecionamento que esconda erro. Salvar sem alteração mantém a confirmação de nenhuma alteração e não gera evento. Se outra revogação impedir até a fila, aplicar o fluxo normal de acesso do produto, sem redirecionar repetidamente ou revelar a mudança. Não prometer acesso durável em razão da confirmação.

Pontos de partida: [distribuição HTTP](../helpdesk/views_mudancas.py), [seleção autorizada e serviço](../helpdesk/mudancas.py) e [formulário compartilhado](../helpdesk/templates/helpdesk/mudancas/formulario.html). O caso de origem foi confirmado no registro 9 da MUD fictícia #6; não exige alterar estado, histórico ou modelo.

## MEL-M18 — orientar a retomada do plano reprovado

No detalhe de uma mudança Reprovada, apresentar orientação visível perto do resumo: a revisão foi reprovada, seu parecer deve ser conferido e a edição exige registrar primeiro o retorno ao planejamento. Mostrar o parecer da decisão correspondente à revisão atual, com identificação da revisão, data e autor disponíveis, sem buscar uma reprovação antiga apenas por ser a primeira encontrada no histórico.

Para quem pode replanejar, oferecer navegação clara para o formulário/controle já existente. O usuário ainda seleciona a ação, informa o motivo, pode preparar os requisitos e registra explicitamente o retorno. Um link GET ou uma simples visita não pode executar a transição, iniciar edição, submeter nova revisão ou sobrescrever a ação/motivo que já estejam preenchidos. Sem permissão de replanejar, explicar a limitação sem oferecer um comando indisponível nem listar contas alternativas.

O parecer relevante deve ser alcançável mesmo quando o histórico/revisões estiverem em outra página. Usar dados atuais autorizados da revisão/decisão, com escape, sem reconstruir autor histórico a partir de suposições. Se a decisão ou seus metadados estiverem ausentes, informar a indisponibilidade; não inventar parecer ou recuperar conteúdo de registros inacessíveis. O bloco não substitui o histórico preservado.

Manter a versão no envio e a validação transacional de replanejamento. Um estado alterado depois da leitura pode recusar o POST. Navegação por teclado, foco visível, âncoras existentes e uso sem JavaScript devem permitir encontrar o parecer e a ação. Não exibir a orientação como se o retorno ainda fosse necessário em registros já em Planejamento, Aprovados ou finais.

## MEL-M19 — filtrar a fila e o CSV pela janela

Adicionar ao formulário da fila o parâmetro GET **`janela`**, com rótulo **Condição da janela**. Valores omitido/vazio mantêm **Todas as condições** e o comportamento atual, incluindo outras situações. Os valores `futura`, `aberta`, `encerrada` e `indisponivel` consideram **somente mudanças Aprovadas**; explicitar isso junto ao controle. Não selecionar Aprovada nem limpar outros filtros silenciosamente: uma combinação incompatível, como situação Falhou e janela aberta, produz recorte vazio explicado.

| Valor | Classificação no instante do servidor |
| --- | --- |
| omitido ou vazio | Sem recorte temporal adicional; compatibilidade com URLs antigas |
| `futura` | Aprovada, janela válida e `agora < início` |
| `aberta` | Aprovada, janela válida e `início <= agora < fim` |
| `encerrada` | Aprovada, janela válida e `agora >= fim` |
| `indisponivel` | Aprovada, início/fim ausentes ou janela não classificável; não presumir expiração ou abertura |

Usar a classificação temporal existente como referência de equivalência. Aplicar o predicado no banco antes da agregação, ordenação e paginação; não filtrar somente os vinte itens já paginados nem carregar toda a fila em Python. Preservar visibilidade por equipe/usuário, busca, risco, executor, intervalo de datas e ordenação atual. Valores inválidos ou parâmetros temporais repetidos de forma ambígua recebem HTTP 400 com erro de formulário, sem ignorar o filtro e exportar um conjunto ampliado.

Capturar **um `agora` do servidor no início de cada requisição**, antes de selecionar os registros, e reutilizá-lo no predicado, rótulos, horário apresentado e, no CSV, na autorização vigente de todas as linhas. Explicitar São Paulo na interface; não depender do relógio do navegador. Requisições diferentes continuam tendo instantes próprios e podem obter resultados diferentes ao cruzar uma fronteira. O filtro não reserva início e não substitui o diagnóstico ou a revalidação transacional do POST.

**Contrato do CSV decidido neste plano:** aplicar exatamente os mesmos filtros GET autorizados, incluindo `janela`, a todos os resultados do recorte, sem limitar à página. Preservar dez colunas, cabeçalho, ordem, BOM UTF-8, `;`, proteção de fórmulas e acesso administrativo. Não acrescentar coluna temporal, linhas de metadados ou parâmetro que reutilize uma autorização antiga. A coluna Autorização vigente mantém seu sentido atual; janela aberta não equivale a autorização ou prontidão. A tela informa que a exportação reavalia o recorte no instante da própria requisição.

Preservar o parâmetro nos links de paginação e exportação, e removê-lo ao limpar os filtros. Invalidar o filtro também impede CSV 200 ou download parcial. Medir consultas: o filtro temporal não deve acrescentar consulta por item nem diagnóstico completo por linha. Para condições legadas incompatíveis com constraints atuais, testar a classificação com objetos isolados e a seleção com fixtures válidas representáveis; não enfraquecer constraints ou regravar dados para construir os testes.

## MEL-M20 — comparar valores recebidos com a versão salva

No conflito 409 de **Editar planejamento**, conservar o resumo/foco, o formulário ligado ao POST bruto e a seção Versão atual salva da v1.25.0. Acrescentar resumo somente de leitura com estados **Diferente**, **Igual** e **Comparação indisponível**, totais e links para os campos existentes. Destacar os diferentes/indisponíveis, mantendo acesso aos dois valores autorizados. Se todos forem iguais, explicar que a versão ainda está desatualizada e que um formulário novo continua necessário.

O conjunto é a lista permitida de campos do planejamento editável (`PLANO`), limitada aos campos presentes e autorizados. Não incluir CSRF, versão, intenção, chaves arbitrárias do POST, distribuição/equipe/executor, referências inacessíveis ou campos de outros formulários. São **dois lados** — valores enviados e versão salva consultada —, sem a versão original de abertura. Não atribuir quem alterou um campo, afirmar qual lado é correto ou anunciar comparação de três versões.

Comparar textos válidos de forma literal, preservando espaços e quebras recebidos; deixar claro que o resumo descreve valores enviados e não prevê a normalização de uma futura gravação. Comparar risco pelo código válido, datas válidas pelo instante no fuso aplicável e vazios válidos por sua ausência. Um valor ausente, inválido, fora do limite ou não interpretável recebe comparação indisponível, sem fabricar diferença comprovada ou igualdade por truncamento. O texto bruto inválido permanece no formulário como hoje.

Reconsultar os valores persistidos por acesso autorizado em instância separada do ModelForm, sem tomar como salvo o objeto que a validação pode ter modificado em memória. Identificar registro, situação e instante dessa consulta; não reservar versão. O formulário mantém a versão antiga inclusive após abrir o resumo. Estado que deixou de ser editável oferece somente consulta/recuperação permitida; perda de acesso respeita a recusa atual sem apresentar valores novos.

Reaplicação permanece manual em formulário novo. Não aceitar o POST antigo, mesclar conteúdo, renovar `versao_atual`, armazenar rascunhos ou introduzir gravação por consulta. Não enviar os valores em query string, logs, cookies, armazenamento local ou nova persistência. Usar escape e links para destinos existentes; nenhuma diferença pode ser inferida de um dado inacessível. As comparações de revisões congeladas e os contratos da distribuição e do formulário de ação permanecem preservados.

## Critérios de aceite

| ID | Melhoria | Critério verificável |
| --- | --- | --- |
| AC26-01 | M17 | Transferência válida que retira acesso do autor confirma sucesso em destino permitido, sem terminar no detalhe restrito. |
| AC26-02 | M17 | Quem conserva acesso, inclusive administração elegível, continua recebendo o detalhe após sucesso. |
| AC26-03 | M17 | Detalhe continua recusado ao autor anterior; destinatário consulta somente dados/referências permitidos, sem ampliação de acesso. |
| AC26-04 | M17 | Conflito, erro e falta de permissão não mostram sucesso nem ocultam a recusa; carregamento mantém intenção, motivo e versão. |
| AC26-05 | M17 | Gravação bem-sucedida cria somente evento/versão previstos; GET/recarregamento e envio inalterado não repetem a transferência. |
| AC26-06 | M17 | Destino deriva do acesso atual e de rotas internas, sem URL livre, ciclo de redirecionamento ou retorno forçado a conteúdo restrito. |
| AC26-07 | M18 | Reprovada apresenta orientação de retomada com identificação da revisão atual e seu parecer disponível. |
| AC26-08 | M18 | Parecer permanece alcançável fora da página atual do histórico; ausências de decisão/metadados são explicadas sem inferência. |
| AC26-09 | M18 | Navegação para a ação é oferecida somente a quem pode replanejar; demais leitores recebem orientação compatível com suas permissões. |
| AC26-10 | M18 | Acesso à orientação/atalho é somente leitura e não sobrescreve valores; retorno exige motivo, ação, versão e confirmação explícita do envio. |
| AC26-11 | M18 | Mudança posterior de versão/situação é revalidada; revisão reprovada, decisão e parecer permanecem preservados após o retorno. |
| AC26-12 | M18 | Parecer/ação são utilizáveis com teclado e sem JavaScript; orientação não se apresenta como retorno pendente em outra situação. |
| AC26-13 | M19 | Ausência/vazio de `janela` preserva a fila atual; quatro opções temporais limitam-se a Aprovadas e explicam esse limite. |
| AC26-14 | M19 | Predicados equivalem à classificação existente, incluindo início inclusivo, fim exclusivo e informação indisponível. |
| AC26-15 | M19 | Um instante do servidor por requisição sustenta filtro, rótulos e avaliações; página e CSV informam que requisições podem ter instantes diferentes. |
| AC26-16 | M19 | Filtro é aplicado à seleção autorizada antes de contadores/paginação, mantendo combinações, ordenação e resultados vazios coerentes. |
| AC26-17 | M19 | Paginação/exportação preservam `janela`, Limpar remove o recorte; valor inválido ou ambíguo retorna 400 sem CSV ampliado. |
| AC26-18 | M19 | CSV aplica o mesmo filtro a todo o conjunto, mantendo acesso administrativo, dez colunas, BOM, separador e proteção de fórmulas. |
| AC26-19 | M19 | Autorização vigente do CSV conserva o significado, usa o instante da requisição e não é deduzida apenas de janela aberta. |
| AC26-20 | M19 | Consulta não escreve nem reserva início; predicado no banco não acrescenta N+1 e POST mantém bloqueios/revalidação atuais. |
| AC26-21 | M20 | Resumo de conflito distingue rascunho enviado e versão salva, mostra totais e destaca valores diferentes/indisponíveis. |
| AC26-22 | M20 | Comparação usa somente campos permitidos; texto válido é literal, risco por código, datas por instante e vazio válido por ausência. |
| AC26-23 | M20 | Campo inválido/ausente/não interpretável é indisponível, sem truncamento que fabrique igualdade; rascunho bruto permanece visível. |
| AC26-24 | M20 | Fonte salva é reconsultada em objeto separado e identificada por registro/situação/instante; não é o ModelForm modificado pela validação. |
| AC26-25 | M20 | Resumo mantém POST e versão antiga; consulta não mescla, não grava e não renova versão. Nova disputa continua recusada. |
| AC26-26 | M20 | Ausência de diferenças explica a versão antiga; links levam a campos existentes e reaplicação continua manual por GET novo autorizado. |
| AC26-27 | M20 | Mudança para situação não editável ou perda de acesso respeita a recusa/orientação atual sem revelar dados novos. |
| AC26-28 | M20 | Não há comparação de três versões, atribuição de autoria ou exposição de valores por URL/log/armazenamento; formulários e comparação histórica conservam contratos. |
| AC26-29 | Geral | Novos blocos/filtros/resumos têm rótulos, escape, foco e ordem de leitura verificáveis, desktop/celular/teclado e funcionamento sem JavaScript. |
| AC26-30 | Geral | Regressões de autor/participante/solicitante/conta inativa/outra equipe e POST direto preservam acesso, CSRF, intenção, versão e independência. |
| AC26-31 | Geral | Sem migração, backfill, dependência ou configuração nova; ensaio da cópia anterior conserva inventário integral, metadados, sequências, referências e arquivos. |
| AC26-32 | Geral | Modelos/estados/histórico/decisões/participantes/datas não são regravados para atender à apresentação; recuperação usa destino novo e preserva origem. |
| AC26-33 | Geral | Medições demonstram ausência de N+1 novo nos filtros, parecer e resumo; fixtures de medição ficam fora da instalação. |
| AC26-34 | Geral | MUD-27–30 e indicadores estritamente booleanos são consumidos efetivamente por orquestrador, testes de contrato e guardas de CI, além dos contratos anteriores. |
| AC26-35 | Geral | Regressões e Chromium em SQLite/PostgreSQL registram revisão/versão/backend reais, preservação e recuperação/limpeza; futuro total previsto 30 MUD/59 globais. |
| AC26-36 | Geral | PR funcional documenta os 36 critérios, comandos, resultados reais, capturas, consultas e limites; publicação e atualização Docker mantêm registros próprios. |

## Testes previstos e evidências da implementação futura

| Camada | Cobertura prevista |
| --- | --- |
| Domínio/seleção | Paridade classificação/predicado temporal, fronteiras com instantes controlados e combinações; replanejamento e independência existentes intactos; consultas sem escrita. |
| HTTP/formulários | Perda/manutenção de acesso na transferência, mensagem/destino seguros, erro/conflito e envio inalterado; parecer da revisão correta, páginas do histórico, legado e revalidação do retorno. |
| Fila/CSV | URLs antigas, vazio/inválido/ambíguo, mistura de situações, mais de vinte itens, contadores e paginação, limpeza, CSV completo/admin/fórmulas e um instante por requisição, inclusive fronteira durante iteração. |
| Conflito | Título salvo diferente e objetivo só no rascunho; datas equivalentes/inválidas, branco/espaços, Unicode, HTML e comprimento inválido; zero diferenças; ModelForm com instância modificada; nova disputa, estado final e acesso perdido. |
| Acessibilidade | Foco efetivo após erro e navegação, resumo acessível, controles/parecer/âncoras existentes; desktop e 390 px, conteúdo longo, teclado e JavaScript desativado. |
| PostgreSQL/concorrência | Retomar/distribuir com versão antiga, revogação ou alteração após GET, revalidação do início; nenhum evento parcial ou sobrescrita. Testar com conexões/contas independentes, sem alterar relógio ou dados do operador. |
| Consultas/contratos | Quantificar consultas com massas de tamanhos distintos; rejeitar relatórios antigos, incompletos, duplicados ou divergentes em revisão/versão/backend e indicadores falsos/não booleanos. |
| Preservação/recuperação | Cópia fictícia v1.25.0 antes/depois de atualizar e validar; dados/metadados/sequências/mídias integrais. Restaurar backup compatível em banco/diretório novos e comprovar limpeza somente dos temporários próprios. |

| Cenário Chromium proposto | Rastreabilidade principal | Exercício observável |
| --- | --- | --- |
| **MUD-27 — transferência com retorno permitido** | AC26-01–06, 29–36 | Coordenador perde acesso e recebe confirmação na fila; destino autorizado/administrador mantém detalhe; consulta anterior recusada, sigilo e evento único. |
| **MUD-28 — retomada da reprovação** | AC26-07–12, 29–36 | Parecer correto acessível, orientação por permissão, ida ao formulário e retorno com motivo/versão; sem transição no GET e sem perder revisão. |
| **MUD-29 — condição temporal na fila e CSV** | AC26-13–20, 29–36 | Futura/aberta/encerrada/indisponível, fronteiras, combinações, mais de uma página e download CSV real com contrato preservado. |
| **MUD-30 — resumo do conflito de planejamento** | AC26-21–28, 29–36 | Duas abas com título salvo e texto local diferentes, resumo/foco, valor inválido e zero diferenças, versão antiga preservada e reaplicação manual segura. |

Projeção: **30 cenários MUD e 59 no conjunto**, sendo 21 de atendimento/inventário, oito de PRBs e 30 de mudanças. A contagem Django será a realmente executada, sem copiar os 855 anteriores como resultado futuro. Acrescentar regressões focadas e conservar as suítes atuais, inclusive concorrência específica PostgreSQL e ignorados justificados no SQLite.

Na implementação, ampliar [roteiro de mudanças](../scripts/validar_fluxo_mudancas.py), [orquestrador](../scripts/homologar_navegador.py), [testes de contrato](../helpdesk/test_homologacao_conjunta.py), validadores e [guardas PostgreSQL da CI](../.github/workflows/postgres-test.yml). Exigir MUD-27–30 e o grupo explícito **`navegacao_planejamento`**, com **`transferencia`, `retomada`, `janela` e `rascunho`** estritamente booleanos e verdadeiros. Preservar `orientacao_consulta`, `consulta_relatos`, `execucao_revisoes` e demais contratos/indicadores existentes. Não basta adicionar flags ao JSON sem consumo e casos negativos de sua ausência/falsidade/tipo indevido.

Manter três processos/massas independentes, recuperação após navegação e evidência dos seis bancos temporários PostgreSQL criados/removidos. Relatórios precisam ser novos, do commit/versão/backend efetivos, com códigos exatos sem duplicação. Usar instantes controlados apenas em testes isolados, sem mudar relógio do sistema ou datas da instalação.

Comandos de referência **para a implementação futura em checkout/massas próprios**, não executados por este plano:

```sh
python scripts/validar_atualizacao.py
python manage.py test --settings=core.settings_postgres_test --verbosity 1
python scripts/homologar_navegador.py
python scripts/homologar_navegador.py --postgresql
```

Preparar dependências conforme [desenvolvimento](desenvolvimento.md), [PostgreSQL de testes](postgresql-testes.md) e [homologação](homologacao-funcional.md). Usar os inicializadores oficiais do perfil; preservar checks atuais de migrações, dependências, visual e Excel/Open XML. Os cenários futuros só serão aprovados por resultados executados, não pela inclusão nesta tabela.

## Compatibilidade, limites de escopo e preservação

Previsão **sem novos modelos, migrações, dependências, variáveis de configuração ou mudança de Compose**. Sem backfill ou regravação de decisões, eventos, snapshots, participantes, relatos e datas. Uma necessidade estrutural inesperada deve ser explicitada e ter o desenho revisto antes de entrar na implementação.

Ficam fora: novas permissões/estados, revisão de SLA/outros módulos, persistência de rascunhos, mescla automática, comparação de três versões, atribuição de autoria das diferenças, aprovação múltipla/emergencial, anexos/notificações/integrações, reabertura de finais, novo formato/coluna do CSV, acesso de outros testadores e implantação operacional. O filtro temporal não faz diagnóstico completo da autorização; o resumo do conflito não substitui a comparação de revisões congeladas.

1. Integrar este planejamento e a exploração incorporada. Neste PR, preservar VERSION **1.25.0**, código, workflows, modelos/migrações, requisitos/lockfiles, notas publicadas, configuração e instalação. Somente documentação e imagens fictícias da exploração.
2. Em PR funcional próprio, reproduzir M17 antes/depois, criar regressões e implementar as quatro melhorias. Atualizar VERSION/notas para **1.26.0** somente nessa entrega, conservando referências históricas e publicações anteriores.
3. Preparar cópia fictícia da v1.25.0 com planos/reprovações, transferência, janelas, conflitos, decisões/participantes/reversões/finais, referências redigidas e arquivo privado. Registrar inventário integral antes da troca; usar outra massa para os testes que gravam fatos novos.
4. Ensaiar atualização e comparar integralmente depois da troca e de novo após os testes: tabelas/linhas/hashes, metadados Django, valores/indicadores de sequências, referências e conjunto/hashes dos arquivos. Não usar 54/53/1 como regra universal nem ignorar metadados. Investigar divergências sem reset, remoção de volumes, alteração de datas ou regravação de histórico.
5. Executar regressões, MUD-27–30, contratos negativos, medições e acessibilidade previstos. Ensaiar backup/restauração com código, banco e arquivos compatíveis em **banco e diretório novos**, mantendo origem intacta e registrando a limpeza dos temporários próprios.
6. Registrar evidências reais no PR funcional, com os 36 critérios, revisão, comandos, backend, contagens, capturas e limites. Publicação e futura atualização local são etapas próprias; não mover tags publicadas ou afirmar instalação por haver merge/Release.
7. Na atualização local posterior, confirmar tag/commit e montagens, reutilizar **o `.env` e os volumes existentes** e pausar escritores. Criar/verificar backup com **a imagem anterior antes de trocar o código ou reconstruir a aplicação**; conferir manifesto, lista exata/hashes/referências, cópia local e imagem anterior preservada. Não gerar nova senha sobre volume PostgreSQL existente.
8. Atualizar pelo inicializador oficial, conferir versão/saúde/migrações e executar `-ValidarCompleto` e `-HomologarNavegador`. Comparar inventário após reconstrução e após validações. Retorno/recuperação usa destino novo, sem restauração sobre a origem. Manter backup e evidências até concluir a conferência.
9. Publicar somente resumos sanitizados e material fictício. `.env`, seu hash, credenciais, dumps, inventários completos, nomes privados e caminhos pessoais permanecem locais. Cópia no mesmo computador não comprova cópia externa nem implantação operacional.

## Validação desta proposta e separação das etapas

O desenho foi confrontado com as views, seleção, classificação de janela, permissões, formulários, templates, comparação e orquestrador da v1.25.0. A revisão documental deve conferir os **36 critérios AC26**, rastreabilidade das quatro melhorias, quatro cenários futuros e aritmética **30/59**; links/âncoras, tabelas, JSON, 17 fontes locais, 19 arquivos de código e oito capturas da exploração; metadados da versão, escopo somente documental e `git diff --check`. Os resultados efetivamente obtidos ficam no [registro de validação documental](relatorios/evidencias/planejamento-v1.26.0-2026-12-26.json) e na descrição do PR.

As validações funcionais de 19/12 e a exploração de 26/12 conservam revisões e origens próprias. As verificações da CI deste PR executam o **código atual v1.25.0**; não comprovam MUD-27–30 ou a futura v1.26.0. O planejamento local não executa a implementação, não revalida o backup histórico nem grava na instalação. `.env`, volumes e dados existentes permanecem preservados; código, Release e portal continuam na **v1.25.0**.
