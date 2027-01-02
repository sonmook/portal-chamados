# Documentação do Nexaltri

**Código publicado e instalado: v1.26.0.** [Notas](releases/v1.26.0.md) · [Implementação/CI](relatorios/v1.26.0-2026-12-26.md) · [Atualização Docker/Windows em 02/01/2027](relatorios/v1.26.0-windows-2027-01-02.md). `.env`/dados preservados; auditoria do Pillow bloqueada pelo prazo vencido.

[Apresentação do projeto](../README.md) · [Versão e Releases](releases/README.md) · [Progresso](progresso.md)

## Começar e manter o ambiente

| Guia | Quando usar |
| --- | --- |
| [PostgreSQL de testes](postgresql-testes.md) | Docker Desktop, porta 8001, validações e diagnóstico |
| [Desenvolvimento local](desenvolvimento.md) | Python 3.12, SQLite e execução no Windows/Linux/macOS |
| [Inicialização Windows](inicializacao-windows.md) | Portal + alertas na porta 8000, verificação e solução de erros |
| [Atualização e recuperação](atualizacao.md) | Git, troca de ZIP por clone, preservação de configuração e retorno após falha |
| [Configuração](configuracao.md) | Perfis, variáveis, arquivos locais e valores obrigatórios |
| [Dados fictícios](dados-demonstracao.md) | Contas e chamados para explorar o portal |

## Usar e administrar

| Tema | Guias |
| --- | --- |
| Gestão de Mudanças | [Planos, aprovação independente, janela, execução, validação e reversão](gestao-mudancas.md) |
| Fila | [Minha fila](minha-fila.md), [resumo operacional](resumo-operacional.md), [ordem das colunas](ordem-colunas.md) |
| Problemas / PRBs | [Investigação, acesso, ciclos, vínculos e CSV](problemas-prb.md) |
| Inventário | [Ativos, locais, responsáveis e vínculos](inventario-ativos.md) |
| Fechamento | [Dados estruturados por ciclo](fechamento-estruturado.md) |
| Atendimento | [Respostas prontas](respostas-prontas.md), [estados de espera](estados-espera.md), [reabertura e ciclos](reabertura-chamados.md) |
| Equipes | [Equipes, triagem e encaminhamento](equipes-encaminhamento.md) |
| Comunicação | [Notas internas](notas-internas.md), [notificações](notificacoes.md), [alertas de SLA](alertas-sla.md) |
| Prazos | [Calendário e fuso de SLA](calendario-sla.md) |
| Indicadores | [Relatório administrativo e CSV](indicadores-administracao.md), [Excel](relatorio-excel.md) |
| Pessoas | [Perfis e fotos](perfis.md), [conquistas](conquistas.md) |
| Administração | [Central administrativa](administracao.md), [acesso e auditoria](acesso-auditoria.md) |

## Desenvolver e validar

Exploração mais recente: [Gestão de Mudanças v1.25.0 em 26/12/2026](relatorios/v1.25.0-exploracao-mudancas-2026-12-26.md), com contas/dados fictícios independentes. Fundamentou o plano integrado no PR #101 e a [implementação v1.26.0](relatorios/v1.26.0-2026-12-26.md); seus resultados históricos não foram reescritos.

| Guia | Conteúdo |
| --- | --- |
| [Arquitetura](arquitetura.md) | Componentes, módulos, dados e contratos de integração |
| [Contribuição](../CONTRIBUTING.md) | Branches, PRs, validação e documentação |
| [v1.26.0 — navegação e recuperação](planejamento-gestao-mudancas-v1.26.0.md) | Plano PR #101 implementado no PR #102; versão publicada e instalada. [Implementação/CI](relatorios/v1.26.0-2026-12-26.md) e [atualização/pendência da auditoria](relatorios/v1.26.0-windows-2027-01-02.md) com registros próprios |
| [v1.25.0 — conflitos, diagnósticos e leitura de mudanças](planejamento-gestao-mudancas-v1.25.0.md) | Plano do PR #98 implementado no PR #99, publicado e instalado: 32 critérios, [implementação/CI](relatorios/v1.25.0-2026-12-16.md) e [instalação Docker](relatorios/v1.25.0-windows-2026-12-19.md) com resultados e preservação próprios |
| [v1.24.0 — relatos, navegação, revisões e janela](planejamento-gestao-mudancas-v1.24.0.md) | Plano do PR #95 implementado no PR #96, publicado e instalado; [implementação/CI](relatorios/v1.24.0-2026-12-11.md) e [atualização Docker/Windows](relatorios/v1.24.0-windows-2026-12-11.md), com dados preservados, 826 testes e 51 cenários aprovados |
| [v1.23.0 — execução, encerramento e comparação](planejamento-gestao-mudancas-v1.23.0.md) | MEL-M05–08 integradas e publicadas; [implementação/CI](relatorios/v1.23.0-2026-12-11.md) e [atualização Docker/Windows](relatorios/v1.23.0-windows-2026-12-11.md), com dados preservados, 805 testes e 47 cenários aprovados |
| [v1.22.0 — preparação e revisão de mudanças](planejamento-gestao-mudancas-v1.22.0.md) | Plano do PR #89 implementado no PR #90, publicado e [instalado no Docker/Windows em 07/12](relatorios/v1.22.0-windows-2026-12-07.md), com dados preservados, 774 testes e 43 cenários aprovados |
| [Gestão de Mudanças — planejamento](planejamento-gestao-mudancas.md) | Plano aprovado no PR #83, implementado no PR #84 e publicado na v1.21.0; instalação Docker/Windows validada em 04/12/2026 |
| [Problemas/PRBs — planejamento](planejamento-problemas-prb.md) | Plano aprovado no PR #80, referência da v1.20.0 integrada no PR #81, publicada e com validação Windows registrada |
| [Fechamento estruturado — planejamento](planejamento-fechamento-estruturado.md) | Plano histórico da entrega implementada na v1.18.0; comportamento atual no guia do módulo |
| [Validação de atualizações](validacao-atualizacoes.md) | Comando único e checks no GitHub |
| [Homologação funcional](homologacao-funcional.md) | Roteiro Chromium compartilhado, cobertura e evidências históricas SQLite |
| [Chromium com PostgreSQL](homologacao-postgresql.md) | Execução Docker no Windows, bancos temporários e navegação após recuperação |
| [Auditoria visual](auditoria-visual.md) | Verificação responsiva de desktop, tablet e celular |
| [Dependências](dependencias.md) | Lockfiles/auditorias e [bloqueio atual do Pillow](relatorios/v1.26.0-windows-2027-01-02.md#pendência-da-auditoria-do-pillow): exceção expirada sem renovação; [triagem histórica](relatorios/triagem-pillow-pr101-2026-12-26.md) |

## Operar e recuperar

| Guia | Conteúdo |
| --- | --- |
| [Operação](operacao.md) | Rotina, observação, persistência, processos e limites atuais |
| [Homologação Docker/HTTPS](homologacao.md) | Compose SQLite, Caddy, Gunicorn, SMTP, OAuth e recuperação |
| [Backup PostgreSQL](backup-postgresql.md) | Dump, arquivos privados, integridade e restauração em banco/pasta novos |
| [Configuração](configuracao.md) | Comparação dos perfis e variáveis de infraestrutura |

## Evidências, versões e identidade

- [Atualização v1.26.0 no Docker/Windows — 02/01/2027](relatorios/v1.26.0-windows-2027-01-02.md): `.env`/volumes, backup anterior, dados preservados, 911 testes/59 cenários e auditoria do Pillow bloqueada por prazo vencido.

- [Atualização v1.25.0 no Docker/Windows — 19/12/2026](relatorios/v1.25.0-windows-2026-12-19.md): `.env`/volumes reutilizados, backup anterior, dados preservados, 855 testes e 55 cenários aprovados.

- [Implementação v1.25.0](relatorios/v1.25.0-2026-12-16.md): 32 critérios, 855 testes/55 cenários por backend, ensaio e volumes preservados; [capturas](imagens/v1.25.0/README.md).

- [Exploração da v1.24.0 para planejar a v1.25.0](relatorios/v1.24.0-exploracao-mudancas-2026-12-15.md): sete contas fictícias, seis finais, oito revisões, seis decisões, 50 eventos e propostas MEL-M13–16; preservação conferida em 15/12/2026.

- [Atualização v1.24.0 no Docker/Windows](relatorios/v1.24.0-windows-2026-12-11.md): instalação local em 11/12/2026, `.env`/volumes reutilizados, backup anterior íntegro, dados preservados e 826 testes/51 cenários aprovados.

- [Exploração da v1.23.0 para planejar a v1.24.0](relatorios/v1.23.0-exploracao-mudancas-2026-12-11.md): sete contas fictícias, seis finais, sete revisões, seis decisões, 47 eventos e quatro propostas MEL-M09–12; capturas e preservação conferidas em 11/12/2026.
- [Atualização v1.23.0 no Docker/Windows](relatorios/v1.23.0-windows-2026-12-11.md): instalação local em 11/12/2026, `.env`/volumes reutilizados, backup íntegro, dados preservados e 805 testes/47 cenários aprovados.

- [Progresso e planejamento](progresso.md): situação real das entregas e próximos módulos.
- [Exploração completa de Mudanças em 10/12/2026](relatorios/v1.22.0-exploracao-mudancas-2026-12-10.md): sete contas fictícias independentes, cinco mudanças finais, 18 pontos, preservação e quatro melhorias candidatas à v1.23.0.
- [Relatórios permanentes](relatorios/README.md): resultados, backend, revisão e limites de cada ensaio.
- [Atualização v1.22.0 no Docker/Windows](relatorios/v1.22.0-windows-2026-12-07.md): instalação local em 07/12/2026, `.env`/volumes reutilizados, backup íntegro, dados preservados e 774 testes/43 cenários aprovados.
- [Atualização v1.21.1 no Docker/Windows](relatorios/v1.21.1-windows-2026-12-06.md): instalação local em 06/12/2026, configuração/dados preservados, 749 testes e 39 cenários aprovados.
- [CHANGELOG](../CHANGELOG.md), [notas das versões](releases/README.md), [destaques históricos](historico-atualizacoes.md) e [publicação](versionamento.md).
- [Identidade visual](identidade-visual.md), [evolução visual](evolucao-visual.md) e [acervo de imagens](imagens/README.md).
- [Imagens v1.15.0](imagens/v1.15.0/README.md), [prévia Excel v1.17.0](imagens/v1.17.0/README.md) e [fontes locais](../helpdesk/static/helpdesk/fonts/README.md).

## Como interpretar a documentação

O README apresenta o estado atual. Os guias explicam operação e regras; as notas e relatórios preservam o comportamento e as evidências da revisão identificada. Tempos e contagens de testes históricos não são metas de desempenho nem contagens fixas para futuras versões.

A documentação descreve o código versionado. Merge, Release, execução local e implantação externa são estados diferentes. Consulte o [progresso](progresso.md) antes de considerar um módulo disponível ou uma instalação homologada.
