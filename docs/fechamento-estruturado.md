# Fechamento estruturado por ciclo

A v1.18.0 acrescenta informações técnicas à conclusão do atendimento. Cada resultado permanece ligado ao seu ciclo; reabrir o chamado mantém os resultados anteriores e permite outro fechamento.

## Preencher a conclusão

O técnico responsável elegível utiliza **Marcar como Resolvido** no detalhe:

| Campo | Regra |
| --- | --- |
| Categoria de fechamento | Categoria ativa do catálogo; obrigatória e distinta da categoria de abertura |
| Sintoma observado | Obrigatório, até 1.000 caracteres; comportamento que foi observado |
| Diagnóstico técnico | Opcional, até 4.000 caracteres; investigação e conclusão técnica |
| Causa confirmada pelo diagnóstico | Opcional; marcar exige preencher o diagnóstico |
| Como o problema foi resolvido? | Solução obrigatória, até 10.000 caracteres; compartilhada com o solicitante |
| Evidência | Anexo opcional já existente: PNG, JPEG ou PDF de até 10 MB |

É possível concluir com causa não confirmada. Isso permite registrar a investigação conhecida sem inventar uma causa raiz. A gestão de problemas/PRBs permanece uma entrega futura.

Categoria, sintoma e diagnóstico são internos. A solução continua pública na conversa autorizada do chamado. Técnicos com acesso interno atual à equipe e administradores consultam o resultado em **Ciclos concluídos e resultados de SLA → Fechamento técnico**. Ser solicitante, mesmo com perfil técnico, não concede acesso interno. Transferências usam o escopo atual da equipe, como nas notas internas. Solicitantes mantêm acesso à solução pública.

O servidor exige responsável elegível, CSRF e versões atuais da situação/atribuição. Formulários inválidos preservam o texto e retornam 400; telas antigas retornam 409. A conclusão, o resultado do ciclo e a solução são gravados na mesma transação. Um envio duplicado não cria outro resultado. A auditoria registra os campos alterados, sem copiar o conteúdo técnico.

## Administrar categorias

Em **Administração → Categorias de fechamento**, administradores ativos podem criar, renomear, filtrar e desativar opções. A entrega inicia cinco categorias: Orientação ao usuário, Correção de configuração, Correção de software, Substituição de equipamento e Não reproduzido.

A comparação dos nomes normaliza Unicode e ignora maiúsculas/minúsculas. Edições usam versão do registro; uma edição antiga retorna 409. Desativar retira a categoria dos novos fechamentos. Cada ciclo guarda o identificador e o nome usado na conclusão: renomear ou desativar não altera o histórico. O portal não oferece exclusão; referências históricas são protegidas no banco.

## Histórico, indicadores e exportações

Cada ciclo guarda categoria histórica, sintoma, diagnóstico, confirmação da causa e solução. Registros anteriores à migração ficam sem esses dados estruturados; textos antigos não são reinterpretados como diagnóstico. Eles aparecem como **Sem fechamento estruturado**.

Os indicadores administrativos acrescentam filtros de categoria de fechamento e causa, além de um resumo por categoria histórica. Esses filtros afetam as resoluções; as aberturas e a fila ativa mantêm seus próprios recortes de equipe e período. Categoria inativa continua disponível para consulta histórica; o filtro usa sua identidade, mesmo após renomear.

CSV e Excel usam o mesmo conjunto de ciclos. Acrescentam Categoria de fechamento, Sintoma, Diagnóstico, Causa e Solução; a aba Resoluções do Excel vai até a coluna Q e mantém filtros, estilos e colunas anteriores. Exportações permanecem exclusivas de administradores ativos. Textos são exportados como literais, com proteção de fórmulas e caracteres inválidos para XML.

## Atualização e recuperação

A migração **0030_fechamento_estruturado** cria o catálogo inicial e campos compatíveis com ciclos antigos. Não altera seus prazos, autores, equipes ou soluções anteriores na conversa. Novas conclusões pelo portal passam a exigir sintoma e categoria; integrações que enviem o formulário precisam incluir esses campos, além de solução e tokens de versão.

Antes de atualizar uma instalação, pare escritores e faça backup do banco e arquivos com o código compatível atual, conforme [backup PostgreSQL](backup-postgresql.md) ou o procedimento SQLite correspondente. Aplique a atualização aprovada e suas migrações; o inicializador PostgreSQL normal faz a migração na inicialização. Reinicie o processo para carregar a versão. A reversão de código exige uma cópia compatível: desfazer a migração apaga os novos dados estruturados.

Para o ambiente local de dados fictícios, depois de atualizar e iniciar, execute `-ValidarCompleto` e `-HomologarNavegador`, separadamente. O roteiro Chromium preenche dois ciclos diferentes, confere sigilo, catálogo, CSV/Excel e navegação na cópia restaurada. O ensaio fictício SQLite → PostgreSQL e o backup também incluem os novos campos e catálogo. [Execução PostgreSQL](postgresql-testes.md) · [Notas da versão](releases/v1.18.0.md).
