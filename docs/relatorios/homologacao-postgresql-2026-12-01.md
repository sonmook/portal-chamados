# Chromium com PostgreSQL — 01/12/2026

[Índice de relatórios](README.md) · [Progresso](../progresso.md) · [PR #72](https://github.com/sonmook/portal-chamados/pull/72)

**Resultado:** aprovado na CI na revisão de origem [`b277137`](https://github.com/sonmook/portal-chamados/commit/b2771373ea476ec12ba2c29674447fd18df9dc9f). O PR foi integrado à `main`; a [execução Windows foi confirmada em 02/12/2026](homologacao-postgresql-windows-2026-12-02.md), em registro próprio que preserva os resultados de CI abaixo. Versão funcional 1.17.3.

## Evidências observadas

| Verificação | Resultado |
| --- | --- |
| Regressão Django com PostgreSQL padrão | 593 testes em 128,860 s, `OK`, nenhum ignorado |
| Chromium com PostgreSQL | HF-01 a HF-15 aprovados; formulários reais, CSRF e cinco sessões fictícias |
| Backup e recuperação | HF-14 compara inventário de todas as tabelas, sequências, referências e hashes dos arquivos; origem preservada |
| Aplicação recuperada | HF-15 confere login, histórico, sigilo de notas/anexos, indicadores e novo download Excel |
| Limpeza do roteiro | Coleta da CI confirma status aprovado, backend PostgreSQL e exatamente dois bancos criados/removidos |
| Excel baixado na origem e na cópia | Ambos com `0 erro(s) Open XML` no Open XML SDK |
| CI principal | Linux, Windows, dependências, homologação HTTPS, visual e Excel aprovados |
| Roteiro compartilhado com SQLite | 15 cenários aprovados; dois downloads Excel com zero erros Open XML |
| Auditoria visual SQLite | 45 verificações aprovadas em desktop, tablet e celular |
| Sintaxe do inicializador Windows | Parser PowerShell aprovado na CI |
| Validação local deste desenvolvimento | 593 testes Django em 49,788 s, `OK (skipped=6)` em SQLite; cinco testes de proteção incluídos |

Execuções: [PostgreSQL 46786186152](https://github.com/sonmook/portal-chamados/actions/runs/46786186152) e [CI principal 46786186069](https://github.com/sonmook/portal-chamados/actions/runs/46786186069). Os logs completos dos jobs e as etapas concluídas foram consultados; os arquivos binários do artefato não foram baixados nem inspecionados separadamente neste registro. A CI interpreta `resultados.json`, exige os 15 resultados aprovados e confere a remoção dos bancos antes de aprovar a coleta.

A revisão acima identifica a origem do PR; a CI executa o merge preparado pelo GitHub, cuja revisão é informada ao processo por `NEXALTRI_VALIDACAO_COMMIT`. Os tempos pertencem a estas execuções. A contagem aumentou de 588 para 593 pelos cinco cenários de proteção acrescentados; o [resultado Windows anterior](regressao-postgresql-2026-12-01.md) continua válido para sua revisão.

## Entrega

O mesmo roteiro aceita SQLite por padrão ou PostgreSQL com `--postgresql`. O adaptador PostgreSQL recusa outro perfil/configuração, gera dois nomes UUID exclusivos e acessa somente os bancos cuja criação confirmou. Testes verificam a recusa de outros bancos, perfil operacional e colisões na criação/recuperação. O encerramento tenta remover os bancos de sua própria execução; aprovação só é registrada após concluir a limpeza.

O serviço opcional `navegador`, perfil Compose `homologacao`, tem imagem própria com Playwright 1.62.0/Chromium. Não publica portas nem monta os uploads do portal. Usuários, senha, chamados, mídia e backup são temporários e fictícios. O portal de testes na porta 8001 continua usando seus volumes próprios.

`-HomologarNavegador` constrói/executa esse serviço e copia evidências para uma pasta nova com data/hora. Recusa substituir uma execução em andamento e não copia evidências de um contêiner anterior quando o build falha. [Como executar](../homologacao-postgresql.md).

## Artefatos e limites

O artefato `nexaltri-navegador-postgresql`, ID `15560421405`, foi publicado com JSON, PNG, CSV e XLSX, com retenção de 14 dias. Seu digest informado pelo GitHub é `sha256:9b90edb58d8727e465b293b7a9c3727f8e555dc46e637ebbea5b979d8a9339bc`. Dump, uploads e credenciais não integram o conjunto de evidências publicado. A mesma execução publicou os três relatórios de regressão, migração e recuperação.

O download do Chromium recebeu HTTP 403 no executor local de desenvolvimento. A execução real no Docker foi confirmada pela CI, que instalou as ferramentas com TLS validado; não houve desativação da validação de certificados.

Os resultados demonstram esse roteiro automatizado e os testes dessa revisão. Não homologam SMTP/OAuth reais, carga, HTTPS PostgreSQL, alertas contínuos, transferência externa de backup, agendamento, retenção ou a infraestrutura operacional. O parser do PowerShell não substitui a execução real no Docker Desktop do operador. O PR já foi integrado e a [execução Windows confirmada](homologacao-postgresql-windows-2026-12-02.md). A próxima etapa é definir a instalação do piloto e conferir sua preparação operacional e recuperação externa.
