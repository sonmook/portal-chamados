# Histórico dos destaques do projeto

Registro dos destaques publicados no README até 01/12/2026. Os resultados e os tempos pertencem às revisões citadas. Para instalar ou atualizar o código atual, use o [índice de documentação](README.md); para acompanhar o estado das entregas, veja [progresso](progresso.md).


### 01/12/2026 — Backup e recuperação PostgreSQL validados no Windows

Os [PRs #67](https://github.com/sonmook/portal-chamados/pull/67) e [#68](https://github.com/sonmook/portal-chamados/pull/68) estão integrados à main: backup com anexos, recuperação em destino novo e correção da inicialização após clone no Windows. Após atualizar o clone, o operador confirmou banco e aplicação **Healthy** e executou `-ValidarBackup`: **7 testes em 7,122 s, resultado OK**, com remoção do banco temporário e cópia do relatório para `artifacts/backup-postgresql/relatorio.json`.

A CI também aprovou o build com script deliberadamente em CRLF e as suítes PostgreSQL de ambiente, migração e recuperação. A etapa de backup automatizado do ambiente local está validada; a próxima etapa é ampliar a homologação funcional PostgreSQL e conferir a operação da instalação escolhida. A versão funcional continua **1.17.3**. [Progresso e pendências](progresso.md) · [Relatório de recuperação](relatorios/recuperacao-postgresql-2026-12-01.md).

### 01/12/2026 — Preparação PostgreSQL e ensaio de migração integrados

O [PR #65](https://github.com/sonmook/portal-chamados/pull/65) foi integrado à main: ambiente local PostgreSQL com Docker Desktop, inicializador Windows e ensaio SQLite → PostgreSQL com origem fictícia. O ensaio conferiu **223 registros e 4 arquivos**, incluindo IDs, relacionamentos, microssegundos, login, permissões, notas internas e dois ciclos de resolução.

A CI PostgreSQL aprovou **35 testes do ambiente/reabertura e 4 testes do ensaio**; a CI principal também foi aprovada. A execução local do ambiente no Windows foi confirmada pelo operador com 35 testes aprovados. A versão funcional continua **1.17.3**; esta preparação não publica uma nova Release nem migra a instalação operacional.

O backup e a recuperação foram acrescentados na entrega posterior, registrada acima. [Registro de progresso e pendências](progresso.md) · [Relatório e evidências do ensaio](relatorios/ensaio-postgresql-2026-12-01.md) · [Como executar](postgresql-testes.md).

### v1.17.3 — Identificação clara do responsável pelo atendimento

A tela do chamado substitui o aviso **“Acesso Bloqueado”** por **“Responsável pelo atendimento”**, com nome completo do técnico ou seu usuário quando não houver nome preenchido. O solicitante autorizado recebe a orientação **“Você pode responder pelo formulário abaixo”**; outros perfis com acesso de consulta recebem a indicação dos perfis que podem responder quando o chamado está ativo. Chamados concluídos mantêm a identificação sem sugerir uma resposta indisponível.

A apresentação corrige a observação encontrada na homologação da v1.17.2. A validação cobre solicitante, responsável, outro técnico e administrador; o roteiro Chromium também confere a mensagem e a aplicação restaurada. Sem migração ou nova dependência. [Notas da v1.17.3](releases/v1.17.3.md).

### Homologação funcional da v1.17.2

Novo roteiro automatizado em **Chromium**, com sessões independentes de solicitante, técnicos e administrador. Executa os formulários reais de abertura com anexo, atribuição, resposta, nota interna, espera, transferência, resolução e reabertura; confere os indicadores e os downloads CSV/Excel. Depois, cria um backup, restaura em diretório isolado e repete a navegação na aplicação restaurada.

**Execução de 24/11/2026 aprovada:** 15 cenários funcionais no Chromium, 568 testes em Linux e Windows, 45 verificações visuais e zero erros Open XML nos dois Excel baixados. Backup restaurado com tabelas e arquivos conferidos, seguido de nova navegação na cópia. A revisão visual registrou uma observação de texto no banner do solicitante, sem impedir a resposta. [Relatório com resultados e seis capturas](relatorios/homologacao-v1.17.2-2026-11-24.md) · [Roteiro e limites](homologacao-funcional.md).

### v1.17.2 — Validação de backups no Windows

Corrige os erros **WinError 32** nos testes de backup ao liberar explicitamente conexões SQLite e o cursor de verificação de anexos antes da remoção de arquivos temporários. A rejeição de backup incompleto mantém a mensagem original e permite remover a cópia parcial.

O teste com link simbólico real identifica especificamente o **WinError 1314** e fica marcado como não executado quando o Windows não oferece esse privilégio. Um teste simulado mantém a verificação de rejeição de links em qualquer máquina. A suíte não exige execução como administrador.

A CI do Windows passa a executar **a validação completa**, além de conferir a inicialização por outra pasta. Revisões históricas mantêm as verificações anteriores. Sem migração ou nova dependência. [Notas da v1.17.2](releases/v1.17.2.md) · [Validação das atualizações](validacao-atualizacoes.md).

### v1.17.1 — Correção de compatibilidade do relatório com o Excel

Corrige a configuração de impressão duplicada nas abas do arquivo `.xlsx`, que podia provocar o aviso **“Encontramos um problema em um conteúdo”** no Microsoft Excel. As margens do modelo são atualizadas sem criar um segundo elemento; dados, filtros, marca, gráficos e tabelas permanecem com os mesmos critérios.

A validação passa a conferir a estrutura de impressão de cada aba e a usar o **Open XML SDK da Microsoft** na CI para verificar o modelo e um relatório gerado em banco temporário, incluindo um controle que precisa rejeitar a duplicação anterior. Abertura no LibreOffice ou leitura de ZIP/XML, isoladamente, não comprovam compatibilidade com o Excel.

**Como aplicar:** atualize o projeto, valide, reinicie e **exporte o arquivo novamente**. O código novo não altera arquivos já baixados. Sem migração ou nova dependência da aplicação. [Notas da v1.17.1](releases/v1.17.1.md) · [Validação do formato](relatorio-excel.md#validação-do-formato).

### v1.17.0 — Relatório Excel com identidade Nexaltri

Em **Administração → Indicadores**, aplique equipe e período e clique em **Exportar Excel formatado**. O arquivo `.xlsx` reúne o relatório completo, com marca Nexaltri, azul-marinho e turquesa, indicadores em destaque e gráficos editáveis.

- **Resumo:** nove indicadores, gráficos de SLA e categorias, período, equipe, data de geração e critérios de contagem.
- **Desempenho:** tabelas de equipes, analistas e top 20 solicitantes, com cabeçalhos formatados e filtros.
- **Resoluções:** todos os ciclos dos filtros aplicados, com datas e números próprios do Excel, duração em horas, cabeçalho fixado e destaque de SLA.
- **Mesmas regras da tela:** preservação do histórico de reabertura e transferência, distinção entre resultados no período e fila atual, ausência de SLA identificada como sem dados e download exclusivo de administradores ativos.
- **CSV preservado:** continua disponível para os dados dos ciclos. O Excel é a opção para apresentação visual.

**Validação local:** 565 testes aprovados, abas renderizadas e arquivo aberto no LibreOffice Calc, com conferência de indicadores, gráficos e datas nativas. Sem nova migração ou dependência de execução. [Uso, conteúdo e validação](relatorio-excel.md) · [Notas da v1.17.0](releases/v1.17.0.md).

![Resumo do relatório Excel Nexaltri com dados fictícios](imagens/v1.17.0/relatorio-excel-resumo.png)

### v1.16.0 — Exportação dos indicadores para CSV

Agora o administrador pode baixar as resoluções do relatório para analisar no Excel ou apresentar os resultados do atendimento.

- **Onde usar:** Administração → Indicadores → aplique equipe e período → Ciclos concluídos → **Exportar CSV**.
- **Todos os resultados:** o arquivo inclui todas as páginas dos filtros aplicados, com uma linha por ciclo concluído.
- **Histórico preservado:** número do chamado e do ciclo, título, equipe e autor registrados na resolução, status do ciclo, início, vencimento, fechamento e resultado de SLA. Reabrir ou transferir o chamado mantém os resultados anteriores.
- **Leitura no Excel:** UTF-8 com acentos, separador ponto e vírgula, datas no fuso do portal e proteção de textos que poderiam ser interpretados como fórmulas.
- **Controle de acesso:** download exclusivo de administradores ativos. Filtros inválidos exibem os erros no formulário.

**Validação da entrega:** 553 testes, 42 verificações visuais e os cinco jobs da CI aprovados, incluindo o download em desktop, tablet e celular. [Execução validada](https://github.com/sonmook/portal-chamados/actions/runs/44757295256).

**Atualização da instalação:** sem nova migração ou dependência de execução. As [notas da v1.16.0](releases/v1.16.0.md) descrevem a atualização; o [guia de exportação](indicadores-administracao.md#exportar-resoluções-para-csv-v1160) detalha colunas, filtros e formato.

