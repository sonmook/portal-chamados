# Inventário de ativos

[Documentação](README.md) · [Acesso e auditoria](acesso-auditoria.md) · [Atualização](atualizacao.md)

Disponível no código **v1.19.0**. Inventário manual de equipamentos para uma empresa por instalação. O uso atual continua individual e local, com dados fictícios.

## Começar

1. Entre como administrador e abra **Inventário → Locais → Cadastrar local**. Exemplos: Escritório · Sala 1 e Laboratório · Sala 2.
2. Em **Cadastrar ativo**, informe patrimônio/identificador único, nome, tipo, situação, local e equipe de TI. Fabricante, modelo, série, responsável pelo uso e observações internas são opcionais.
3. No detalhe do equipamento, use **Editar / movimentar ativo** para mudar local, equipe, responsável ou situação. Informe o motivo; o histórico preserva autor, momento e valores anteriores/posteriores.
4. No chamado, a TI autorizada pode abrir **Ativo do chamado**, escolher um equipamento da equipe atual, explicar o vínculo e salvar. Para remover, selecione **Sem ativo** e informe o motivo.

O patrimônio ignora espaços nas pontas, diferenças de caixa e representações Unicode equivalentes na verificação de unicidade. A busca cobre patrimônio, nome, fabricante, modelo e série. A lista filtra situação, tipo, equipe, local e responsável; filtros inválidos são recusados.

## Permissões

| Operação | Administrador ativo | TI ativa integrante da equipe ativa | Solicitante / responsável pelo uso |
| --- | --- | --- | --- |
| Consultar inventário e histórico | Todos os ativos | Somente ativos das próprias equipes | Sem acesso |
| Cadastrar, editar, movimentar e baixar | Sim | Não | Não |
| Gerenciar locais e exportar CSV | Sim | Não | Não |
| Vincular, substituir ou remover ativo do chamado | Sim, em chamado ativo de equipe ativa | Técnico atribuído ou coordenador da equipe atual | Não |
| Ler referência e histórico do vínculo no chamado | Sim | Acesso interno atual ao chamado | Não |

Atribuir responsabilidade de uso não concede acesso à TI. Um técnico solicitante de outra equipe também não herda acesso interno por ser solicitante. Links, filtros e endpoints aplicam o mesmo escopo. O painel Django permite somente consulta dos novos cadastros e históricos; as alterações usam o fluxo do portal.

## Movimentação e histórico

As situações são **Em uso**, **Disponível**, **Em manutenção** e **Baixado**. A baixa conserva cadastro, vínculos e histórico, e impede novos vínculos. Não há exclusão pelo portal. Locais podem ser inativados; novos cadastros e trocas exigem local, equipe e responsável ativos. Vínculos já existentes com cadastros inativos podem permanecer ao editar outros campos.

O motivo é obrigatório nas alterações e limitado a 500 caracteres. Uma gravação sem mudança não cria evento. Formulários antigos recebem conflito e precisam ser reabertos; a aplicação usa versões e transações para impedir sobrescrita silenciosa. O vínculo do chamado também confere as versões de situação, atribuição e ativo.

Ao mover um equipamento para outra equipe, a TI anterior perde a consulta ao cadastro atual. O chamado conserva apenas o patrimônio e nome do momento do vínculo, como referência histórica interna; o link ao cadastro aparece somente para quem ainda pode consultá-lo. O histórico completo do próprio ativo acompanha o equipamento e fica disponível à equipe atual. O detalhe lista vínculos atuais e anteriores somente de chamados acessíveis ao usuário.

Cada conclusão registra o ativo, patrimônio e nome no ciclo. Reabertura, movimentação, renomeação ou troca posterior não reescrevem ciclos concluídos. Vincular um ativo não altera prazo, situação, conversa ou data de interação do chamado. Indicadores de atendimento continuam contando chamados e ciclos; “ativos agora” nesses indicadores significa chamados em atendimento, não equipamentos.

## Exportação e recuperação

O CSV administrativo inclui todos os resultados filtrados, independente da paginação: patrimônio, nome, tipo, fabricante, modelo, série, situação, local, equipe, responsável e observações internas. Usa UTF-8 com BOM, separador `;` e proteção das células interpretáveis como fórmulas. Contém informações internas e deve ser acessado com a conta administrativa.

A migração **0031_inventario_ativos** acrescenta quatro tabelas e referências opcionais em chamados/ciclos. Chamados anteriores permanecem sem ativo associado; não são inferidos equipamentos de textos antigos. Banco e código precisam estar na mesma versão. Voltar a migração apaga os dados do inventário e suas referências; prefira recuperação com backup/código compatíveis.

Os novos modelos participam do ensaio fictício SQLite → PostgreSQL, backup e restauração. O roteiro Chromium acrescenta IN-01 a IN-06 aos 15 cenários do atendimento: cadastro, vínculo, movimentação/revogação, troca entre ciclos/baixa, CSV/locais e navegação/edição isolada na cópia recuperada. [Executar no PostgreSQL](homologacao-postgresql.md).

Esta entrega é um inventário manual. Descoberta automática, agentes, importação em massa, dependências de CMDB, depreciação financeira e manutenção preventiva ficam para evoluções próprias. Problemas/PRBs e mudanças continuam planejados.

[Capturas reais](imagens/v1.19.0/README.md) · [Evidências de validação](relatorios/v1.19.0-2026-12-02.md) · [PR #77](https://github.com/sonmook/portal-chamados/pull/77). A v1.19.0 foi integrada/publicada; a correção v1.19.1 reforça o acesso no painel Django e a consulta pelo celular. O operador confirmou a regressão PostgreSQL e os 21 cenários de navegador no Windows; veja o [registro local e seus limites](relatorios/v1.19.1-windows-2026-12-02.md).
