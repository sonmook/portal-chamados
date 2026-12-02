# Planejamento do fechamento estruturado

**Atualizado em:** 02/12/2026. **Situação atual:** implementado e validado na CI da v1.18.0 no [PR #75](https://github.com/sonmook/portal-chamados/pull/75); integração/publicação e implantação local acompanhadas no progresso. O plano abaixo registra o escopo original. Consulte o [guia da implementação](fechamento-estruturado.md) e o [progresso](progresso.md).

## Ambiente e objetivo

O operador confirmou que, por enquanto, somente ele utiliza o Nexaltri para testes no próprio Windows. O ambiente continua sendo Docker Desktop com PostgreSQL, acessado em `http://127.0.0.1:8001/`, com dados fictícios. A entrada de outros testadores será planejada posteriormente, conforme rede, hospedagem e acesso escolhidos.

A base local tem regressão Django, backup/recuperação e roteiro Chromium aprovados. A próxima entrega funcional organiza a conclusão de um atendimento para permitir análise posterior, mantendo o histórico quando o chamado é reaberto. Preparação operacional, HTTPS e cópia externa de backup permanecem etapas da futura abertura de acesso e adoção operacional.

## Ponto de partida na v1.17.3

Na v1.17.3, `ResolucaoForm` exige a descrição da solução e aceita um anexo opcional. `fechar_chamado` verifica o responsável e as versões do atendimento, grava a solução na conversa e conclui o ciclo. `CicloAtendimento` preserva autor, equipe, prioridade e datas, com um resultado por chamado/número de ciclo. Essa revisão anterior ainda não possuía os campos estruturados descritos abaixo.

Referências: [formulário](../helpdesk/forms.py), [conclusão](../helpdesk/views.py), [modelo](../helpdesk/models.py) e [reabertura e ciclos](reabertura-chamados.md).

## Escopo proposto

| Informação | Finalidade e regra proposta |
| --- | --- |
| Sintoma | Registrar o comportamento observado, separado da explicação técnica; preenchimento obrigatório nas novas conclusões |
| Categoria de fechamento | Classificar o resultado por catálogo administrável, distinto da categoria de abertura; exemplos iniciais a definir durante a implementação |
| Diagnóstico | Registrar a investigação e sua conclusão; distinguir causa confirmada de causa ainda desconhecida, sem exigir uma causa raiz inventada |
| Solução | Preservar a descrição obrigatória e o anexo opcional já existentes |
| Histórico por ciclo | Guardar o conjunto da conclusão para que uma reabertura possa ter outro resultado sem alterar o ciclo anterior |

Categoria de fechamento e sintoma serão exigidos em novas conclusões. O diagnóstico poderá registrar causa não confirmada; a validação detalhada e os limites de texto serão definidos na implementação. A investigação de causa raiz vinculada a múltiplos incidentes continua parte da futura gestão de problemas/PRBs.

## Regras que a implementação deverá garantir

1. **Histórico:** guardar os dados estruturados e a solução no resultado do ciclo. Renomear ou inativar uma categoria futura não deve mudar a identificação histórica de um fechamento. Chamados antigos preservam seus registros originais, com ausência explícita dos novos dados; não reconstruir diagnósticos a partir de comentários.
2. **Acesso:** manter a permissão atual de conclusão pelo responsável elegível. A proposta é restringir diagnóstico e demais dados técnicos à TI autorizada e administradores com acesso ao chamado, mantendo a solução pública ao solicitante. Notificações não devem copiar o conteúdo técnico.
3. **Concorrência:** conferir CSRF e versões de situação/atribuição, com gravação atômica da conclusão, do resultado e da solução. Envio duplicado ou de uma tela anterior à reabertura não pode criar outro fechamento nem modificar o ciclo anterior.
4. **Consulta:** apresentar os dados no detalhe e no histórico autorizado. Acrescentar filtros e dados correspondentes aos indicadores administrativos, CSV e Excel, mantendo a distinção entre chamados abertos e ciclos resolvidos.
5. **Compatibilidade:** aplicar migração que aceite registros antigos sem os novos dados. Preservar os perfis SQLite existentes e PostgreSQL de testes, com backup/recuperação incluindo catálogo e novos campos.

## Ordem da entrega e aceite

| Passo | Critério de conclusão |
| --- | --- |
| Dados e catálogo | Migração compatível com o histórico; manutenção de categorias e preservação dos nomes usados em conclusões anteriores |
| Formulário e histórico | Campos, mensagens e visibilidade implementados; dois ciclos com dados diferentes conservam os dois resultados |
| Indicadores e exportações | Tela, CSV e Excel conciliam o mesmo conjunto de ciclos e respeitam as permissões |
| Testes e recuperação | Regressão SQLite/PostgreSQL, testes de acesso e concorrência, Chromium com dois ciclos e conferência da cópia recuperada aprovados; Excel validado na CI |
| Documentação e publicação | PR funcional com evidências, guias e README atualizados; Release somente após aprovação e integração da versão |

Este arquivo preserva o plano da revisão documental original. A implementação posterior acrescenta os campos e a migração descritos no [guia](fechamento-estruturado.md), com disponibilidade acompanhada no progresso. [Progresso do projeto](progresso.md).
