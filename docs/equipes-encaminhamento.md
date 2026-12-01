# Equipes, triagem e encaminhamento

[Índice](README.md) · [Administração](administracao.md) · [Acesso e auditoria](acesso-auditoria.md)

## Organização do atendimento

Administradores gerenciam equipes, integrantes e coordenadores no portal. Um técnico pode pertencer a várias equipes; coordenadores precisam ser integrantes e técnicos ativos. O papel técnico sem vínculo não concede acesso global. A equipe de triagem é identificada por um campo próprio e pode ser renomeada sem perder sua função.

O cadastro inicial contém Central de Serviços — N1, Suporte Especializado — N2, Infraestrutura e Redes, Sistemas e Aplicações, Identidades e Acessos e Segurança da Informação. As equipes existentes podem ter sido renomeadas pelo operador.

A desativação preserva vínculos e histórico, mas exige transferir os chamados ativos. A triagem permanece ativa para receber solicitações. Um responsável com chamados ativos não pode ser removido de sua equipe antes da redistribuição.

## Encaminhamento na abertura

Administradores acessam **Gerenciar Equipes → Encaminhamento por categoria**. A configuração inicial é:

| Categoria | Equipe inicial de destino |
| --- | --- |
| Rede | Infraestrutura e Redes |
| Acessos | Identidades e Acessos |
| Hardware | Suporte Especializado — N2 |
| Software | Sistemas e Aplicações |
| Outros | Triagem, inicialmente Central de Serviços — N1 |

O encaminhamento escolhe a equipe, sem atribuir um técnico. Regra ausente/inativa, destino inativo ou equipe sem conta técnica ativa elegível levam à triagem. A própria triagem pode receber sem integrantes, preservando a entrada de novos chamados. Elegibilidade considera o cadastro; não representa presença online ou capacidade disponível.

A decisão vale na abertura pelo portal e pelo Django Admin. Alterar a regra não reclassifica chamados antigos nem transferências já realizadas. Uma mudança de regra detectada durante o processamento também usa a triagem. Categoria, regra/versão, equipe e motivo do fallback ficam na auditoria.

A categoria de uma regra existente é fixa. Não há exclusão pelo portal; é possível cadastrar categorias ainda sem regra. O Django Admin oferece consulta das regras. Formulários antigos retornam HTTP 409 e precisam ser reabertos.

## Atribuição e transferência

Coordenadores distribuem chamados ativos da equipe que coordenam; administradores têm alcance geral. Nos detalhes, use **Redistribuir chamado**, escolha uma equipe ativa, carregue seus integrantes, indique um técnico ativo opcional ou deixe na fila e informe motivo de até 500 caracteres.

A transferência preserva situação, prazo, conversa e resultados históricos. O técnico escolhido precisa pertencer ao destino. A equipe anterior perde o acesso técnico, exceto para quem também participa do destino; o acesso do solicitante permanece. O autor, a data, IDs anterior/novo e motivo integram a auditoria. Não inclua credenciais no motivo.

A versão de atribuição recusa telas antigas, inclusive após transferências de ida e volta. Em conflito, confira o estado atual antes de reenviar. Chamados concluídos não são transferidos; use as regras de [reabertura](reabertura-chamados.md) quando aplicáveis.

## Contas com pendências

Antes de bloquear/rebaixar uma conta técnica ou remover seu vínculo, redistribua seus chamados ativos. A edição do colaborador mostra links para as pendências, até 20 por vez. O fluxo também permite recuperar chamados que ficaram atribuídos a técnicos já inativos. Conclusões antigas não mudam de autor ao redistribuir pendências.

O Django Admin mantém equipe/responsável como consulta para preservar esse fluxo. Usuários, chamados e comentários referenciados pelo histórico possuem proteções de relacionamento; prefira desativação onde a exclusão é impedida.

## Desenvolvimento e dados anteriores

A criação transacional usa `helpdesk.encaminhamento.criar_chamado_encaminhado` com objeto novo. `Chamado.save()`, SQL e gravações em lote não reproduzem automaticamente as regras de encaminhamento.

As migrações 0015/0016 introduziram equipe obrigatória, versão de atribuição e regras iniciais. A evolução preservou chamados/status/datas e vínculos existentes; destinos padrão renomeados podem resultar em regra inicial desativada na triagem para revisão. Não execute correções manuais para recriar equipes sem analisar o cadastro. O comando `migrate` aplica somente migrações pendentes. [Atualização](atualizacao.md).

SQLite não oferece os mesmos bloqueios de linha do PostgreSQL. Os testes de concorrência PostgreSQL aprovados estão registrados no [progresso](progresso.md); dimensionamento da instalação continua sendo uma etapa própria.
