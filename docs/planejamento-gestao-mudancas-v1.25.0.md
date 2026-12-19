# Planejamento da v1.25.0 — conflitos, diagnósticos e leitura de mudanças

**Data do plano:** 15/12/2026. **Situação:** integrado no [PR #98](https://github.com/sonmook/portal-chamados/pull/98). A implementação v1.25.0 está em branch com [resultados próprios de 16/12](relatorios/v1.25.0-2026-12-16.md). Release e instalação permanecem v1.24.0. O PR #98 incorporou a exploração, planejou MEL-M13–16 e incluiu a manutenção do Django 6.0.11; sua conferência documental histórica não substitui as validações da implementação.

[Documentação](README.md) · [Progresso](progresso.md) · [Guia atual](gestao-mudancas.md) · [Exploração de origem](relatorios/v1.24.0-exploracao-mudancas-2026-12-15.md) · [Evidências sanitizadas](relatorios/evidencias/v1.24.0-exploracao-mudancas-2026-12-15.json)

## Objetivo e base

Facilitar a recuperação consciente de um formulário em conflito, explicar por que o início não está autorizado, localizar diferenças entre revisões e orientar quem não pode dar aceite por ter participado da execução. A apresentação deve derivar das regras existentes, preservando autorização, controle de versão, independência, histórico e dados anteriores.

Na elaboração do plano, a main consultada estava em `ff9f2196c9722c9ff740033be215bc687045fa7a`, com o [PR #97](https://github.com/sonmook/portal-chamados/pull/97) integrado. A base funcional instalada é a [v1.24.0 publicada](https://github.com/sonmook/portal-chamados/releases/tag/v1.24.0), commit `ce5a70fcc5c3f38a175c79f812ea5da4ddd10dd3`. O registro local da exploração, commit `40b3a34e40b82f5a5161346de2fbdf264da71c8b`, foi incluído no PR #98 com relatório e JSON sanitizado.

Na exploração, sete contas independentes percorreram seis mudanças fictícias até Concluída, Revertida, Falhou e três Canceladas. Foram conferidos oito revisões, seis decisões, três execuções e 50 eventos, com decisões/aceites independentes. A instalação manteve 54 tabelas, 53 sequências, um arquivo privado e `.env` iguais antes/depois; essas contagens são daquela instalação, não metas universais. Os **826 testes/51 cenários** pertencem à atualização anterior; a exploração e este plano não os repetiram nem comprovam a futura v1.25.0.

| Melhoria / prioridade proposta | Evidência de origem | Entrega planejada |
| --- | --- | --- |
| **MEL-M13 · P2 — conflito recuperável** | EXP25-05: texto preservado, erro no topo com foco BODY/scroll 0 e instrução genérica para reabrir | Resumo acessível, consulta autorizada da versão atual e orientação para recuperar o rascunho sem sobrescrita ou atualização silenciosa de versão |
| **MEL-M14 · P2 — diagnóstico de autorização/janela** | EXP25-12/13: fim da janela aciona orientação para revalidar aprovador, sem mudança na conta | Causas específicas de impedimento e próximo passo coerente, com o mesmo instante de avaliação e as regras transacionais mantidas |
| **MEL-M15 · P3 — diferenças localizáveis** | EXP25-03: uma diferença entre 14 campos, na décima linha, a 1860 px do topo em tela de 720 px | Opção de leitura das diferenças e campos indisponíveis, preservando contexto, contagens globais, referências e modo completo |
| **MEL-M16 · P3 — aceite independente orientado** | EXP25-10: coordenador entra na reversão, torna-se participante e perde o formulário sem explicação contextual | Orientação somente de leitura sobre participação, papel e situação exigida para aceite, sem conceder permissão ou expor outras contas |

## MEL-M13 — recuperar o conflito de planejamento

O escopo é **Nova mudança e Editar planejamento**, em `Planejar mudança`. Erros 400 e conflitos 409 devem apresentar resumo identificado, erros gerais e de campos, links para destinos existentes e instrução de recuperação. Com JavaScript, levar o foco ao resumo; sem JavaScript, usar âncora de resposta, ordem de leitura e links funcionais. GET normal não deve capturar foco. Carregar executores continua sendo preparação sem gravação, preservando a intenção e os valores recebidos; compartilhar o template não deve alterar o contrato de distribuição.

No conflito de uma mudança existente, manter o formulário ligado ao **POST original e à versão recebida**, inclusive textos brutos e datas inválidas. Apresentar uma seção recolhível **Versão atual salva**, somente leitura, com registro, situação, instante da consulta e valores atuais autorizados do planejamento. Os rótulos distinguem claramente o rascunho enviado da versão salva. Se o estado atual não permitir editar, informar isso e oferecer somente o caminho de consulta permitido. Se o acesso foi perdido, aplicar a recusa atual sem apresentar dados novos.

Ler a versão salva novamente por consulta autorizada, em objeto separado do formulário: a validação de um ModelForm pode modificar sua instância em memória, que não pode ser confundida com os valores persistidos. A consulta representa um instante e não reserva uma versão. Não reconstruir a versão antiga que nunca foi armazenada nem anunciar uma comparação de três versões inexistente.

Orientar explicitamente a copiar os trechos úteis do rascunho, consultar a versão atual e abrir um formulário novo para reaplicar conscientemente as mudanças. O acesso à versão atual deve poder ocorrer em outra aba, anunciado como tal, conservando a página do rascunho. O novo formulário só obtém sua versão pelo GET autorizado normal. Não oferecer merge automático, botão que aceite o POST antigo, renovação silenciosa de `versao_atual` ou salvamento ao consultar. Uma nova disputa deve voltar a receber conflito.

Não colocar conteúdo do POST em query string, URL, log, armazenamento local, cookie ou nova persistência de rascunho. A recuperação é efêmera na resposta e controlada pelo usuário. Textos e valores persistidos precisam de escape e formatação segura; dados inválidos continuam visíveis no rascunho sem receber significado inventado na versão salva.

## MEL-M14 — explicar as causas de impedimento

Refinar a avaliação somente de leitura do detalhe para distinguir, quando constatáveis: situação/revisão/decisão inadequada, divergência do plano congelado, aprovador que perdeu elegibilidade, equipe inativa e janela indisponível/encerrada. Executor e referências continuam com seus itens de avaliação próprios. Uma janela futura é impedimento para início, mas não deve ser apresentada como aprovação perdida apenas por ainda não ter aberto.

Quando o único impedimento da autorização for o fim da janela, explicar **a expiração temporal** e o replanejamento necessário; não encaminhar a correção para a conta do aprovador. Se houver causas combinadas, apresentar as causas constatadas de modo consistente, sem atribuir exclusividade a uma delas. Metadados ausentes/inválidos recebem diagnóstico de informação indisponível, sem inferência sobre decisões antigas. A situação da revisão e a decisão preservada continuam distintas da autorização vigente.

Derivar o diagnóstico das mesmas condições que sustentam `autorizacao_vigente`, mantendo seu retorno booleano e os contratos dos chamadores. Se necessário, extrair uma avaliação comum com causas estruturadas e um adaptador booleano, sem criar duas definições concorrentes de autorização. Manter os códigos de itens de `avaliar_inicio` compatíveis ou documentar/testar uma alteração de contrato deliberada; mensagens não devem ser decididas por comparação de texto.

Receber um único `agora` por avaliação, vindo do servidor, e reutilizá-lo em autorização, classificação da janela e mensagens do detalhe. Preservar as fronteiras `início <= agora < fim`, com horário de São Paulo explicitado. Não usar relógio do navegador nem cache de uma resposta anterior como autorização. A fila permanece com classificação temporal leve; não executar diagnóstico completo por linha nem introduzir N+1. O CSV mantém dez colunas e o significado atual de autorização vigente; requisições diferentes podem legitimamente representar instantes diferentes.

Consultar/atualizar o diagnóstico não grava, não reserva início e não amplia acesso a aprovadores, referências ou perfis. O POST de início continua revalidando versão, autorização, janela e referências sob os bloqueios existentes. Não acrescentar início automático ou permitido por um diagnóstico antigo.

## MEL-M15 — recortar diferenças sem perder contexto

Na comparação autorizada, acrescentar seleção GET **Todos os campos** (padrão compatível) e **Diferenças e campos indisponíveis**. O segundo modo mantém linhas classificadas como `alterado` ou `indisponivel`; uma ausência de dado não é uma diferença comprovada e conserva seu rótulo próprio. Não ocultar indisponibilidades como se tudo o que restou fosse comparação completa.

Calcular a classificação e as contagens sobre o mesmo conjunto completo de campos da comparação atual. Informar tanto os totais globais de alterados/iguais/indisponíveis quanto a quantidade mostrada pelo recorte, com singular/plural correto. Quando o recorte ficar vazio, mostrar explicação e retorno ao modo completo. O modo completo continua sendo a referência disponível sem JavaScript; o recorte também funciona por formulário GET sem JavaScript.

Preservar seleção A/B, contexto das duas revisões, submissões, decisões, pareceres, avisos históricos e seções de referências nos dois modos. Inversão e mesma revisão mantêm seus significados. Um valor de modo inválido recebe erro de formulário/HTTP 400, sem consulta ampliada silenciosa. URLs antigas sem modo continuam no padrão completo. Não colocar textos do plano no URL nem depender de armazenamento local.

Carregar apenas as revisões autorizadas selecionadas, inclusive antigas além da página atual, e filtrar as linhas já classificadas em memória. Não criar consultas por campo ou por linha visível. Não comparar identificadores de referências inacessíveis, revelar títulos redigidos, regravar snapshots ou alterar as contagens globais por esconder linhas.

## MEL-M16 — orientar o aceite que não está disponível

Nas situações de execução, validação e reversão, apresentar bloco contextual somente de leitura sobre o próximo desfecho e a independência exigida. Quem participou deve entender que executor, sucessor, coordenador ou administrador participante não pode dar aceite, mesmo mantendo outras ações. Uma conta sem participação, mas sem papel elegível, recebe orientação sobre o papel necessário; não prometer que qualquer outra conta pode aceitar.

Para uma conta elegível e independente, distinguir os requisitos de situação: **Aceitar e concluir** só em validação, **Aceitar restauração e encerrar** só em reversão e **Encerrar como falha** nas situações já admitidas. O bloco não substitui os campos obrigatórios nem transforma disponibilidade de uma ação em confirmação do resultado. Finais são apresentados como encerrados, sem promessa de novo aceite, exclusão ou reabertura.

Derivar o texto das permissões, situação e participação atuais, incluindo quem iniciou a reversão ou recebeu uma passagem. Evitar uma regra paralela baseada somente no executor atual ou no autor da última ação. Não listar candidatos a aceitante, nomes/e-mails de contas inacessíveis ou links administrativos para contornar o impedimento. Para legado sem execução/participação disponível, informar o limite do registro sem fabricar participantes ou aceites.

A mensagem deve aparecer mesmo quando o formulário de ação não existe. Não esconder outras ações legítimas, conceder novos privilégios, remover participantes ou permitir POST direto de aceite indevido. Autorização, controle de versão e revalidação transacional continuam obrigatórios.

## Compatibilidade e escopo excluído

Expectativa **sem migração, novo modelo, dependência ou configuração**, sem mudança de Compose ou `.env`, sem backfill e sem regravação de eventos, decisões, participantes, relatos, datas ou snapshots. Alteração estrutural inesperada exige revisão do desenho antes de entrar na implementação.

O escopo não inclui recuperação de conflito em outros módulos/formulários, armazenamento permanente de rascunhos, merge automático, filtro temporal da fila, coluna nova no CSV, atalho de replanejamento após reprovação, novos estados, anexos/notificações/integrações, reabertura de finais, aprovação múltipla/emergencial, mudança de SLA, acesso de outros testadores ou preparação operacional. EXP25-02 e EXP25-11 permanecem no backlog. Distribuição, vínculos, notas e o formulário de ação mantêm seus contratos; recebem regressões de compatibilidade quando compartilharem componentes.

Pontos de partida: [views e conflitos](../helpdesk/views_mudancas.py), [formulários](../helpdesk/forms_mudancas.py), [serviços/permissões/avaliação](../helpdesk/mudancas.py), [comparação](../helpdesk/revisao_mudancas.py), [planejamento](../helpdesk/templates/helpdesk/mudancas/formulario.html), [detalhe](../helpdesk/templates/helpdesk/mudancas/detalhe.html), [condições de início](../helpdesk/templates/helpdesk/mudancas/inicio.html), [comparação HTML](../helpdesk/templates/helpdesk/mudancas/comparacao.html), [execução](../helpdesk/templates/helpdesk/mudancas/execucao.html) e [retomada da ação atual](../helpdesk/static/helpdesk/js/mudancas-acao.js). Não são arquivos alterados por este plano.

## Critérios de aceite do planejamento

| ID | Melhoria | Critério verificável |
| --- | --- | --- |
| AC25-01 | M13 | Nova/Editar planejamento exibem resumo navegável em 400/409, incluindo erros gerais, versão e campos; destinos únicos existem e são acessíveis por teclado |
| AC25-02 | M13 | Com JavaScript, erro retoma/foca o resumo; sem JavaScript, âncora e links funcionam; GET comum não captura foco e preparação não exige formulário completo |
| AC25-03 | M13 | Conflito conserva POST bruto e versão recebida, inclusive datas/textos inválidos; consulta e recusa não alteram dados, histórico, datas ou sequências |
| AC25-04 | M13 | Versão atual salva vem de nova leitura autorizada, independente da instância em memória do ModelForm, com registro/situação/instante explícitos e valores escapados |
| AC25-05 | M13 | Usuário pode consultar a versão atual conservando o rascunho e abrir formulário novo para reaplicação manual; nenhuma versão é renovada silenciosamente e nova disputa continua 409 |
| AC25-06 | M13 | Perda de acesso/situação de edição é respeitada; não há dados do POST em URL/log/storage nem persistência nova, merge automático ou gravação ao consultar |
| AC25-07 | M13 | Intenção, CSRF, erros e semântica de carregar executores/salvar permanecem; componentes compartilhados não alteram distribuição, vínculos ou retomada da ação existente |
| AC25-08 | M14 | Fim da janela é diagnosticado como causa temporal quando for o único impedimento, sem instrução indevida de corrigir o aprovador |
| AC25-09 | M14 | Revisão/decisão/plano, elegibilidade, equipe e metadados inválidos têm causas coerentes; impedimentos combinados são explicitados sem inventar fatos históricos |
| AC25-10 | M14 | Diagnóstico e booleano de autorização derivam das mesmas condições; retorno booleano, chamadores e códigos dos itens têm contrato conferido |
| AC25-11 | M14 | Um instante de servidor sustenta a avaliação e suas mensagens, fuso explícito e fronteiras corretas; janela futura não é confundida com autorização expirada |
| AC25-12 | M14 | Atualizar/consultar é somente leitura; diagnóstico não concede acesso, reserva execução ou revela referências/contas restritas |
| AC25-13 | M14 | Início revalida todos os impedimentos sob transação, inclusive expiração/revogação após o GET; ordem de bloqueios e proteção de versão permanecem |
| AC25-14 | M14 | Fila não chama diagnóstico completo por linha nem ganha N+1; filtros, paginação e CSV de dez colunas preservam contrato e instantes por requisição |
| AC25-15 | M15 | Todos os campos é padrão para URLs existentes; modo Diferenças e campos indisponíveis mostra alterados e indisponíveis com rótulos distintos, sem afirmar diferença em legado ausente |
| AC25-16 | M15 | Totais globais são idênticos nos modos e quantidade mostrada é explícita; zero/um/vários, mesma revisão e modo vazio têm texto correto e retorno ao completo |
| AC25-17 | M15 | Seleção A/B, contexto histórico, pareceres, referências autorizadas e inversão são preservados no recorte e nos links/formulários |
| AC25-18 | M15 | Formulário GET funciona sem JavaScript; modo inválido recebe 400 com orientação, sem ampliar silenciosamente a consulta ou incluir textos no URL |
| AC25-19 | M15 | Outra mudança/equipe, solicitante, inativo e referências restritas continuam recusados/redigidos; não são comparados identificadores de alvos indisponíveis |
| AC25-20 | M15 | Leitura carrega somente revisões selecionadas, sem N+1 por campo; plano, metadados e snapshots permanecem intactos e textos longos/HTML são seguros |
| AC25-21 | M16 | Participante entende o impedimento de aceite mesmo sem formulário, inclusive executor anterior, sucessor, coordenador e administrador que participaram |
| AC25-22 | M16 | Conta não participante sem papel elegível recebe orientação distinta, sem prometer aceite a qualquer outra pessoa ou listar candidatos inacessíveis |
| AC25-23 | M16 | Orientação respeita execução/validação/reversão e requisitos das três ações de encerramento; finais não apresentam pendência ou possibilidade indevida de novo aceite |
| AC25-24 | M16 | Texto deriva de situação/permissões/participação atuais, cobre passagem e início da reversão e não inventa dados ausentes em legado |
| AC25-25 | M16 | Bloco somente de leitura conserva outras ações legítimas, participantes e sigilo; visitante/equipe sem acesso não recebe conteúdo ou nomes adicionais |
| AC25-26 | M16 | POST direto indevido, versão antiga e perda de elegibilidade continuam recusados; resultado confirmado e relatos exigidos continuam necessários para cada ação |
| AC25-27 | Geral | Leituras, filtros, preparações e recusas não gravam dados de negócio/relacionados/arquivos; gravações legítimas conservam seus efeitos previstos |
| AC25-28 | Geral | Não há migração pendente, novo modelo/dependência/configuração ou backfill; datas, nulos, decisões e snapshots anteriores conservam o conteúdo |
| AC25-29 | Geral | Ensaio em cópia fictícia v1.24.0 confere igualdade integral de tabelas, metadados, sequências e mídias antes/depois da atualização e após testes; recuperação usa destino novo |
| AC25-30 | Geral | Regressões completas SQLite/Windows/Linux e PostgreSQL, casos MUD-23–26 e indicadores consumidos pelos verificadores registram versão/revisão/backend reais, recuperação e limpeza |
| AC25-31 | Geral | Desktop/celular, teclado, foco, textos longos, escape e caminhos sem JavaScript são conferidos; novos modos e mensagens não alteram regras de negócio |
| AC25-32 | Geral | PR funcional registra critérios/resultados e limites; publicação/atualização são separadas, com `.env`/volumes reutilizados e backup verificado com a imagem anterior antes da troca de código |

## Testes previstos para a implementação

### Domínio, formulários, HTTP e consultas

| Grupo | Casos e verificações previstos |
| --- | --- |
| M13 / AC25-01–07 | Reproduzir primeiro o conflito da v1.24.0 em duas abas. Testar GET, intenção ausente/forjada, carregar executores, dados inválidos 400, conflito 409 antes e depois da validação ModelForm/serviço, texto bruto e data inválida. Conferir que a seção salva mostra dados do banco, não os da instância contaminada pelo POST. Perda de acesso, estado que deixa de permitir edição e novo conflito após reaplicação; nenhum salvamento silencioso ou evento extra. Conferir CSRF e componentes compartilhados. |
| M14 / AC25-08–14 | Antes/no início/antes do fim/no fim/depois da janela com relógio determinístico. Expiração isolada, aprovador inativo/revogado, autor incompatível, revisão retirada/invalidada/sem decisão, plano/referência divergente, equipe inativa e causas combinadas. Paridade do diagnóstico com o booleano e códigos de itens; ausência de escrita e medições de consultas. CSV não é comparado à tela de instante antigo como se fossem uma única avaliação. |
| M15 / AC25-15–20 | Todos/recorte, parâmetro ausente/inválido, zero/uma/várias alterações, somente iguais, somente indisponíveis e mistura. Mesma/inversa e revisões antigas fora da página atual; contagens globais invariáveis. Campos ausentes, nulos, tipos/datas inválidos, textos longos e HTML; manter contexto e referências redigidas. Medir consultas com um e 14 campos, sem trabalho por linha escondida. |
| M16 / AC25-21–26 | Executor/sucessor, coordenador e administrador participantes; não participante sem papel elegível; finalizador independente e permissão revogada. Situações de execução/validação/reversão/finais, passagem e coordenação que inicia reversão. Confirmar explicação sem formulário, manutenção de outras ações, ausência de lista de contas e recusa de POST indevido. Legados são testes de apresentação sem adulterar a instalação. |
| Preservação / AC25-27–32 | Retratos antes/depois de GET, recortes, preparação, recusa e conflito, incluindo relacionados e arquivos; no-op já corrigido continua fiel. Conferir migrações/dependências, ensaio de atualização, restauração em destino novo, origem intacta e evidências sanitizadas. |

Partir dos [testes de consulta/relatos](../helpdesk/test_consulta_relatos_mudancas.py), [execução/revisões](../helpdesk/test_execucao_revisoes_mudancas.py), [preparação](../helpdesk/test_preparacao_mudancas.py), [integridade](../helpdesk/test_mudancas_integridade.py), [domínio](../helpdesk/test_mudancas.py) e [concorrência](../helpdesk/test_execucao_mudancas_concorrencia.py). Acrescentar casos de comportamento e contratos, sem duplicar testes que apenas espelhem a implementação.

### Disputas PostgreSQL

Preservar a suíte com conexões separadas e sincronização determinística. Para M13, exercitar edição contra outra edição, replanejamento/situação que impede editar e perda de acesso entre leitura e gravação; o perdedor conserva rascunho/versão antiga e não cria evento. Para M14/M16, manter início contra expiração/revogação e aceite contra participação/perda de elegibilidade. Uma leitura explicativa não adquire bloqueios de escrita nem garante futura autorização. Não mudar ordem de locks, tornar GET transacionalmente mutante ou aceitar POST antigo porque foi consultada uma versão atual.

Testes exclusivos de PostgreSQL ignorados em SQLite devem ser identificados como não executados nesse backend, sem contá-los como validação PostgreSQL aprovada.

### Navegador, acessibilidade e orquestrador

Acrescentar quatro cenários ao [roteiro Chromium de mudanças](../scripts/validar_fluxo_mudancas.py), em SQLite e PostgreSQL, mantendo MUD-01–22:

| Caso proposto | Critérios principais | Evidência esperada |
| --- | --- | --- |
| **MUD-23 — recuperar conflito de planejamento** | AC25-01–07, 27 | Duas abas, rascunho antigo preservado, resumo/foco e versão salva correta; consulta sem perda do rascunho e reaplicação manual em formulário novo; nova disputa recusada; teclado/sem JavaScript |
| **MUD-24 — causas do impedimento de início** | AC25-08–14, 27 | Janela expirada isolada, revogação real e combinação; mensagens coerentes com um instante e o booleano; reavaliação de leitura e POST revalidado, sem relaxar bloqueios |
| **MUD-25 — recorte das diferenças** | AC25-15–20, 27 | Um campo alterado entre muitos iguais, recorte e modo completo com contexto; indisponíveis explícitos, zero diferenças, mesma/inversa, sigilo e GET sem JavaScript |
| **MUD-26 — aceite independente explicado** | AC25-21–27 | Passagem e coordenador/administrador participante sem aceite, orientação mesmo sem formulário; outra conta elegível encerra; finais claros e participantes/relacionados preservados |

Previsão de **26 cenários MUD e 55 no conjunto**: 21 de atendimento/inventário, oito de PRBs e 26 de mudanças. A contagem final de testes Django será a realmente executada, não os 826 anteriores por convenção. Relógio controlado é permitido em testes isolados; não alterar relógio do operador ou datas da instalação para fazer casos passarem.

Na implementação, atualizar o [orquestrador](../scripts/homologar_navegador.py), os [testes de contrato](../helpdesk/test_homologacao_conjunta.py), verificadores e guardas de CI que consumam totais/indicadores. Exigir MUD-23–26 e o grupo explícito **`orientacao_consulta`**, com **`conflito`, `diagnostico`, `diferencas` e `aceite` verdadeiros**, além dos contratos e indicadores anteriores. Casos/indicadores omitidos, duplicados, falsos, antigos ou com revisão/versão/backend divergentes não aprovam. Acrescentar campo ao JSON sem consumo efetivo não satisfaz o critério.

Manter as três massas/processos independentes, recuperação em cópia e comprovação dos seis bancos temporários PostgreSQL criados/removidos. Registrar capturas reais de desktop e celular (por exemplo, 1366 e 390 px), teclado, foco visível, ordem de leitura, campos longos e escape. O teste de foco não é substituído por verificar apenas atributos HTML. Preservar verificações atuais de atualização, migrações, dependências, visual, CSV e Excel/Open XML nos workflows.

Comandos de referência **para a implementação em checkout/massas próprios**, não executados por este plano:

```sh
python scripts/validar_atualizacao.py
python manage.py test --settings=core.settings_postgres_test --verbosity 1
python scripts/homologar_navegador.py
python scripts/homologar_navegador.py --postgresql
```

Preparar dependências e ambientes conforme [desenvolvimento](desenvolvimento.md), [PostgreSQL de testes](postgresql-testes.md) e [homologação de navegador](homologacao-funcional.md). Ensaios/fixtures não usam os volumes da instalação. Os inicializadores oficiais continuam como caminho de validação do perfil correspondente.

## Sequência de entrega e preservação dos dados existentes

1. Revisar/integrar este PR de planejamento com a exploração incorporada. Preservar VERSION **1.24.0**, código funcional de mudanças, modelos/migrações, workflows, Compose, configuração e notas publicadas. Exceção técnica no mesmo PR: atualização dirigida do Django 6.0.9 para 6.0.11 com hashes/auditoria/regressão próprios, sem adicionar dependências. Não atualizar Docker nem criar novos dados na instalação por esta revisão.
2. Em PR funcional próprio, reproduzir M13/M14 e acrescentar regressões; implementar recuperação do planejamento e avaliação causal compartilhada, mantendo versões, bloqueios, intenção, CSRF e autorização. Implementar recorte de comparação e orientação de aceite com consultas somente de leitura e sem novas permissões.
3. Preparar **cópia fictícia da v1.24.0**, com rascunho sem executor, relatos, versões em conflito, revisões reprovadas/retiradas/invalidadas, decisões, participantes/passagens, reversões, finais, referências e arquivos. Capturar inventário integral antes da troca de código. Usar outra massa para gravações legítimas dos testes.
4. Ensaiar atualização da cópia e comparar integralmente após a troca e novamente após validações: mesmas tabelas/linhas/hashes, metadados Django sem exceções, valores/indicadores de sequências, referências e conjunto/hashes de mídias. Não tratar 54/53/1 como contagem obrigatória de toda instalação. Se surgir divergência, investigar antes de declarar preservação; não resetar banco, apagar volumes, alterar datas ou regravar históricos para contorná-la.
5. Executar regressões completas e MUD-23–26 nos backends previstos, conferir consumo dos indicadores, medições de consultas e acessibilidade. Ensaiar backup/recuperação com código, banco e arquivos compatíveis em **banco e diretório novos**, mantendo origem intacta. Comprovar recuperação e limpeza dos temporários próprios.
6. Registrar revisão, backend, comandos, contagens reais, 32 critérios, imagens e limites no PR funcional. Somente essa entrega altera VERSION/notas para **1.25.0**. Publicação pelo workflow existente e atualização local posterior mantêm confirmações próprias; não mover tags publicadas.
7. Na futura atualização da instalação, confirmar tag/commit, contêineres e montagens. **Reutilizar `.env` e volumes existentes**. Pausar escritores e criar/verificar backup com a **imagem anterior antes de trocar o código ou reconstruir a aplicação**; conferir manifesto, lista exata, hashes e referências, copiar o backup e preservar a imagem anterior. Não gerar outra senha sobre volume PostgreSQL existente.
8. Atualizar pelo inicializador oficial, conferir saúde/versão/migrações e executar `-ValidarCompleto` e `-HomologarNavegador`. Comparar o inventário anterior após reconstrução e novamente após os testes. Retorno ensaiado usa destino novo, sem restauração sobre a origem; manter backup e evidências até concluir a conferência.
9. Publicar somente resumos sanitizados e dados fictícios. `.env`, seu hash, credenciais, dumps, inventários completos, nomes privados e caminhos pessoais permanecem locais. Cópia no mesmo computador não comprova cópia externa nem implantação operacional.

## Validação do planejamento original e da correção

O plano foi confrontado com os serviços, formulários, views, modelos, templates, comparação, testes e orquestrador da base v1.24.0. A conferência documental local aprovou **32 critérios únicos**, rastreabilidade MEL-M13–16, quatro casos propostos e aritmética **26/55**; **443 links relativos/âncoras**, **20 tabelas Markdown**, JSON, hashes das **15 fontes locais e 18 arquivos de código** da exploração, metadados da versão e `git diff --check`. Esse resultado pertence à revisão documental `afd96622a989ea1bafdc71c5e0763621950434bd`, com dez arquivos documentais, nove Markdown e um JSON. A posterior ampliação para corrigir o Django tem [validações e evidências próprias](relatorios/correcao-dependencias-pr98-2026-12-15.md); não é incluída nessas contagens históricas. Código instalado limpo e `.env` original conferido inalterado, sem publicar seu hash.

Este planejamento não executa nem aprova as funcionalidades futuras. A exploração conserva seus resultados próprios de 15/12; os 826 testes/51 cenários da atualização v1.24.0 conservam sua revisão e data. Checks automáticos disparados por este PR validam o código atual e serão registrados separadamente; não comprovam MUD-23–26 ainda não implementados. A instalação, `.env`, contas e dados existentes são preservados; a correção da dependência ocorre em checkout e ambientes de teste separados.
