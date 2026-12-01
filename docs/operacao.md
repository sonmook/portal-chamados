# Operação e ambientes

[Índice](README.md) · [Configuração](configuracao.md) · [Atualização](atualizacao.md)

## Escolher o procedimento correto

| Ambiente | Persistência e processos | Guia |
| --- | --- | --- |
| Desenvolvimento SQLite | `db.sqlite3`, `media/`, chave local; portal e alertas supervisionados no terminal | [Desenvolvimento](desenvolvimento.md) |
| PostgreSQL de testes | Volumes de banco e arquivos do Compose; `app` e `banco`; porta local 8001 | [Testes PostgreSQL](postgresql-testes.md) |
| Homologação HTTPS existente | SQLite e arquivos privados persistentes; Gunicorn, processo de alertas e Caddy | [Homologação](homologacao.md) |

O perfil `core.settings_production` permanece SQLite. A configuração PostgreSQL integrada é de testes e não provisiona o banco operacional. O piloto é planejado para uma empresa por instalação; não existe isolamento multiempresa implementado. [Progresso](progresso.md).

## Inicialização e atualização

Use o procedimento do ambiente escolhido. No SQLite local, o inicializador verifica dependências, migrações e porta; ele não instala nem migra automaticamente. Nos contêineres, os scripts de início aplicam migrações; a imagem HTTPS também executa checks de produção e coleta estáticos.

Antes de atualizar uma instalação com dados, pare todos os escritores e crie backup de banco + uploads. Inclua o processo de alertas quando estiver ativo. Atualize uma revisão aprovada, valide os checks, migre e reinicie os serviços corretos. [Passo a passo](atualizacao.md).

Não altere diretamente equipe/status/autor para reparar um chamado sem examinar os contratos de domínio. O fluxo do portal preserva versões, autorização e auditoria. [Equipes](equipes-encaminhamento.md) · [Arquitetura](arquitetura.md).

## Verificações do operador

| Verificação | Evidência esperada |
| --- | --- |
| Disponibilidade | Login responde pelo endereço do ambiente; healthchecks de app/banco quando definidos |
| Migrações | Nenhuma pendência; schema compatível com a revisão do código |
| Atendimento | Login por papel, chamado com anexo, atribuição, resposta e resolução/reabertura |
| Restrição de acesso | Escopo por solicitante/equipe e sigilo de notas/anexos internos |
| Alertas | Processo ativo e heartbeat quando definido; notificações por destinatário elegível |
| Backup | Conjunto completo, cópia privada, verificação e recuperação em destino separado |
| Provedor externo | SMTP recebido, OAuth autorizado e HTTPS no domínio real, quando usados |

A disponibilidade da página não comprova todos os itens. Os relatórios distinguem o que foi executado em CI, no Windows do operador e o que depende da infraestrutura externa.

## Alertas de SLA

`processar_alertas_sla --continuo` verifica a cada 60 segundos por padrão. O inicializador SQLite e o Compose HTTPS iniciam o serviço correspondente. O Compose PostgreSQL de testes atual não inicia esse processo. Para um ensaio pontual PostgreSQL:

```powershell
docker compose --env-file deploy/postgres-teste/.env -f deploy/postgres-teste/compose.yml exec app python manage.py processar_alertas_sla
```

Esse comando usa os dados do portal de testes e pode criar notificações internas elegíveis. O perfil usa e-mail em memória. [Regras e operação dos alertas](alertas-sla.md).

## Configuração e rede

O perfil HTTPS exige chave explícita, hosts exatos, caminhos absolutos privados/públicos separados e proxy confiável. O proxy substitui o IP recebido e não expõe uploads; apenas estáticos coletados são públicos. Variáveis e arquivos estão em [configuração](configuracao.md).

HTTPS e cookies Secure ficam ativos no perfil operacional. HSTS inicial de uma hora, sem subdomínios/preload, mantém as observações W005/W021 visíveis no check; `scripts/check_production.py` falha para outros diagnósticos. Não estenda HSTS para domínios cuja configuração ainda não foi conferida.

O Compose HTTPS inicia um worker Gunicorn e um processo de alertas sobre SQLite. Isso não comprova capacidade de produção; não aumente concorrência sem testar o backend e a infraestrutura escolhidos. Não use `runserver` como servidor operacional. [Procedimento de homologação](homologacao.md).

## Dados e recuperação

Banco, uploads privados e auditoria devem ser recuperados como um conjunto consistente. Pare escritores conforme o procedimento. O comando exige declaração do operador e não detecta todos os processos de escrita. A cópia de banco não substitui a cópia dos arquivos referenciados.

- SQLite: [backup e restauração no Compose HTTPS](homologacao.md#backup-e-restauração) e [exemplo local](atualizacao.md#atualizar-sqlite-local).
- PostgreSQL de testes: [dump, manifesto e recuperação em destinos novos](backup-postgresql.md).

A recuperação automatizada fictícia foi aprovada no PostgreSQL da CI e do Docker Desktop do operador. Cópia externa, política de retenção, agendamento, objetivos de recuperação e infraestrutura operacional continuam pendentes. Não confunda essa evidência com recuperação externa já implantada.

## Segurança e gestão

[Acesso e auditoria](acesso-auditoria.md) descreve os papéis, limitador de login, arquivos privados e limites da trilha. Cadastro público é fechado; Google e SMTP dependem de configuração e testes externos. MFA não está implementado. A chave de desenvolvimento não deve ser reutilizada no perfil operacional.

Segredos são fornecidos no ambiente ou gerenciador da instalação, sem commit de bancos/uploads/tokens. O repositório ainda não define uma licença de distribuição nem um canal privado de relatos de segurança; essas decisões pertencem ao mantenedor.

## CI e evidências

O workflow [Validação](../.github/workflows/ci.yml) roda em PRs, pushes à main, acionamento manual e semanalmente. Ele verifica metadados, dependências, testes, produção/estáticos, Windows, Docker/HTTPS, interface e Excel. Os cenários de navegador atuais usam SQLite. O [workflow PostgreSQL](../.github/workflows/postgres-test.yml) tem filtros de arquivos e acionamento manual próprios.

Os workflows não publicam a instalação no servidor. O workflow de [Releases](versionamento.md) publica versões quando seus critérios são atendidos. Exigir checks por proteção de branch depende das regras do repositório; elas não são alteradas por esses guias.

Registre resultado, revisão, backend e origem da evidência nos [relatórios](relatorios/README.md) e atualize o [progresso](progresso.md). Alertas de vulnerabilidades usam o estado conhecido na consulta; auditorias antigas de dependências não são garantias permanentes.
