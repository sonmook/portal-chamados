# Homologação no Chromium com PostgreSQL

**Atualização local v1.26.0 em 02/01/2027:** 911 testes PostgreSQL sem ignorados e 59 cenários Chromium, com recuperação e seis bancos temporários criados/removidos. `.env`/volumes e dados preservados. **Auditoria do Pillow bloqueada por exceção expirada**, sem prorrogação. [Revisão instalada, backup, resultados e limites](relatorios/v1.26.0-windows-2027-01-02.md). Esses resultados são distintos da CI da implementação e deste PR documental.

**Contrato da v1.26.0 integrada no PR #102:** o comando conjunto exige **59 cenários** (21 atendimento/inventário, oito PRBs e 30 Mudanças). MUD-27–30 e o grupo `navegacao_planejamento` exigem `transferencia`, `retomada`, `janela` e `rascunho` estritamente booleanos e verdadeiros, além dos contratos anteriores. Relatórios novos devem ter revisão/versão/backend efetivos, recuperação e, no PostgreSQL, seis bancos temporários criados/removidos. [Resultados locais e limites](relatorios/v1.26.0-2026-12-26.md). Os registros abaixo preservam suas versões históricas.

**v1.25.0 integrada e publicada:** 855 testes PostgreSQL sem ignorados e 55 cenários Chromium, com MUD-23–26, recuperação e seis bancos temporários criados/removidos. Os quatro indicadores de orientação são consumidos pelo orquestrador e pela CI. [Revisão, critérios e preservação](relatorios/v1.25.0-2026-12-16.md). A [instalação v1.25.0 em 19/12](relatorios/v1.25.0-windows-2026-12-19.md) tem registro independente.

Na **v1.23.0**, `scripts/homologar_navegador.py --postgresql` exige 47 cenários: 21 de atendimento/inventário, oito de PRBs e 18 de mudanças. MUD-15–18 cobrem condições de início, ações orientadas sem JavaScript, encerramento e comparação de revisões. O orquestrador exige quatro indicadores novos verdadeiros, além de versão/revisão/backend e recuperação. Continuam sendo seis bancos temporários independentes, criados e removidos. [Resultados e limites da entrega](relatorios/v1.23.0-2026-12-11.md). Os registros a seguir são históricos.

A [atualização Docker/Windows de 11/12/2026](relatorios/v1.23.0-windows-2026-12-11.md) aprovou 805 testes PostgreSQL e 47 cenários no ambiente instalado, com dados existentes preservados. Esse registro é separado da implementação e dos resultados históricos abaixo.

**v1.21.0 em revisão:** o comando completo passa a três roteiros independentes, com 21 casos de atendimento/inventário, oito de PRBs e dez de [mudanças](gestao-mudancas.md). São 39 casos, seis bancos temporários (três origens e três cópias) e relatório adicional em `mudancas/resultados.json`. `resumo.json` exige todos os casos, relatórios novos com revisão/versão/backend coerentes e limpeza confirmada. [Resultados atuais e limites](relatorios/v1.21.0-2026-12-03.md). Os registros abaixo identificam as entregas anteriores.

Na v1.20.0, `-HomologarNavegador` executa [dois roteiros independentes](problemas-prb.md#atualização-e-recuperação): os 21 cenários existentes de atendimento/inventário e oito de PRBs. O resumo dos 29 fica em `resumo.json`; os relatórios anteriores ficam na raiz e os de PRBs em `prbs/`. Cada roteiro cria e remove sua própria origem e cópia recuperada, totalizando quatro bancos temporários. A execução Windows da nova versão será confirmada separadamente.

Desde a v1.19.0, o roteiro inclui IN-01 a IN-06 para o inventário. Na validação da v1.19.1, o operador confirmou os **21 cenários aprovados no Windows/Docker Desktop**, código 0 e cópia das evidências para pasta nova. A regressão também aprovou 650 testes sem ignorados. [Registro local e limites](relatorios/v1.19.1-windows-2026-12-02.md).

O roteiro compartilhado de [21 cenários funcionais](homologacao-funcional.md#cobertura-do-roteiro) também pode executar com PostgreSQL: abertura, anexos, acesso, atendimento, notas internas, espera, transferência, dois ciclos, indicadores, CSV, Excel, auditoria, backup e navegação na cópia recuperada.

A [CI foi aprovada no PR #72](relatorios/homologacao-postgresql-2026-12-01.md): 15 cenários, dois bancos temporários criados/removidos e ambos os Excel sem erros Open XML. O PR está integrado à `main`; o [operador confirmou os 15 cenários no Windows em 02/12/2026](relatorios/homologacao-postgresql-windows-2026-12-02.md), com código 0 e cópia das evidências. Open XML é uma validação da CI, separada desse comando local.

## Executar no Windows

Com a entrega já integrada à `main`, Git e Docker Desktop abertos, na pasta do clone, execute um comando por vez e pare se houver erro:

```powershell
git pull --ff-only
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar-postgres-teste.ps1
powershell -NoProfile -ExecutionPolicy Bypass -File .\iniciar-postgres-teste.ps1 -HomologarNavegador
```

O primeiro build da imagem opcional instala Playwright 1.62.0, Chromium e suas bibliotecas; pode levar alguns minutos. Não exige instalar Python ou navegador no Windows. O build normal do portal continua sem essas ferramentas. É necessário acesso aos repositórios de dependências, ao download oficial do Chromium e aos recursos CDN usados nas páginas, com TLS validado.

O comando usa o serviço `navegador`, perfil Compose `homologacao`. Aguarde concluir uma execução antes de iniciar outra; o inicializador recusa substituir um contêiner de homologação em execução. Não execute outros comandos de validação simultaneamente.

## Mensagens esperadas

O roteiro testa tentativas deliberadas de acesso sem permissão. Por isso, `Not Found` (404), `Forbidden` (403) e o traceback de `PermissionDenied` podem aparecer antes de `PASS`, especialmente em HF-02, HF-05, HF-07, HF-15, IN-03, IN-05 e IN-06. Nesses cenários, o bloqueio é o resultado esperado. Confira os `PASS`, o resultado consolidado dos 29 cenários, mantendo o relatório próprio dos 21 anteriores e o código de saída; mensagens semelhantes fora desses testes precisam de diagnóstico próprio.

`Aborting on container exit...` é a mensagem normal do Compose usado com `--abort-on-container-exit` depois que o serviço termina. Uma execução aprovada encerra `navegador-1` com código 0 e informa a pasta copiada para o Windows.

## Isolamento e recuperação

- Exige o perfil `core.settings_postgres_test` e a configuração dos bancos de testes esperada pelo projeto.
- Cria um banco `nexaltri_browser_<UUID>` para o roteiro e outro `nexaltri_restore_browser_<UUID>` para a recuperação. Não utiliza o conteúdo de `nexaltri_test` nem de `test_nexaltri_test`.
- Usuários, chamados, senha, anexos e uploads são fictícios e temporários. O serviço não publica portas nem monta o volume privado do portal. O servidor do roteiro escuta somente no loopback do próprio contêiner.
- Após encerrar os escritores, usa os helpers reais de `pg_dump`/`pg_restore`. Compara inventário de tabelas, sequências e hashes dos arquivos; depois abre nova instância na cópia recuperada e repete a navegação de conferência.
- Ao sair, inclusive em falhas normais, tenta remover somente os bancos cuja criação foi confirmada por essa execução. Uma colisão com nome existente não autoriza sua exclusão. Aprovação exige também a limpeza bem-sucedida.

Encerramento forçado do contêiner ou indisponibilidade do servidor pode impedir a limpeza. Nessa situação, examine os logs e os bancos temporários antes de remover qualquer item; nunca exclua os bancos compartilhados ou volumes para tentar obter um resultado aprovado.

## Evidências

O inicializador copia as evidências para uma pasta nova em `artifacts/homologacao-postgresql/AAAAmmdd-HHMMSS-mmm/`, sem reutilizar o resultado de uma execução anterior:

- `resultados.json`: status, backend, versão/revisão quando disponível, 21 resultados, hashes das capturas e contagens de bancos criados/removidos.
- Capturas PNG e downloads de CSV e dois Excel, incluindo a exportação da cópia recuperada.

Falhas podem produzir evidência parcial; confira o status geral e o código de saída. O diretório é ignorado pelo Git. Dumps, mídia privada e credenciais não são copiados como evidência.

Na CI, o workflow [PostgreSQL](../.github/workflows/postgres-test.yml) executa a suíte Django completa e o serviço opcional. Confere 21 cenários aprovados e dois bancos criados/removidos, valida os dois Excel com Open XML SDK e publica `nexaltri-navegador-postgresql` por 14 dias. O parser PowerShell também confere a sintaxe do inicializador; a execução real no Docker Desktop depende da máquina do operador.

## Limites

A navegação automatizada usa contas fictícias e o servidor WSGI de testes. Não mede carga nem homologa HTTPS, OAuth real, SMTP externo, alertas contínuos, agendamento/retenção, transferência externa de backup ou infraestrutura de produção. A validação desses itens continua no [plano de evolução](progresso.md). A versão do código é definida em `VERSION`; publicação e implantação têm registros próprios.
