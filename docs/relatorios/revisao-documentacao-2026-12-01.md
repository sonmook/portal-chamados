# Revisão da documentação — 01/12/2026

[Índice](../README.md) · [Progresso](../progresso.md)

## Escopo

Revisão do README completo e dos guias de entrada/operação, confrontando os contratos documentados com settings, URLs, modelos, serviços de acesso, comandos, inicializadores, Docker/Compose e workflows da main após o PR #66, revisão `08eda3c`. O trabalho é documental; não é uma auditoria completa de segurança, desempenho ou de cada linha da aplicação.

## Problemas e resultado

| Encontrado | Resultado da revisão |
| --- | --- |
| README com instalação, apresentação, migrações antigas e histórico misturados | Entrada por objetivo, recursos atuais, início rápido e links para guias específicos |
| Tecnologia descrita apenas como SQLite, sem comparação dos perfis | SQLite local, PostgreSQL de testes e perfil HTTPS SQLite apresentados separadamente |
| Referências a v1.1.0 ainda sem publicação e atualização de lockfile sem evidência Windows | Instruções atuais consolidadas; versões e evidências históricas identificadas por revisão |
| Detalhes de papéis/equipes/auditoria espalhados pelo README | Guias próprios com regras, limites e referências ao código |
| Troca de ZIP por clone com volumes já existentes | Preservação do `.env`, nome fixo do Compose e sequência de atualização documentados |
| Uso genérico de “Docker inicia os alertas” | Serviço contínuo distinguido por Compose; execução pontual no PostgreSQL descrita |
| Comentários de vinculação social que não descrevem a configuração efetiva | Valores efetivos Allauth conferidos; OAuth externo continua sujeito à configuração/validação |
| Histórico volumoso no ponto de entrada | Destaques e tabela de 21 versões preservados em páginas próprias; notas e imagens sem exclusão |
| Falta de entrada para contribuição e revisão de PR | Guia de contribuição e template com validação, atualização e registro |

## Verificações

- Conferência automática dos caminhos locais e das âncoras nos arquivos Markdown versionados e novos; métricas finais registradas abaixo.
- `python scripts/check_release.py`: versão 1.17.3 consistente com VERSION, README, CHANGELOG e notas.
- Opções reais conferidas com `manage.py help` para `backup_homologacao`, `backup_postgres_teste` e `processar_alertas_sla`, além de `scripts/iniciar_local.py --help`.
- Configuração efetiva Allauth consultada no ambiente local: `EMAIL_AUTHENTICATION=False`, `EMAIL_AUTHENTICATION_AUTO_CONNECT=True` e `LOGIN_ON_GET=True`; sem consulta a credenciais.
- Diferença conferida para limitar a entrega à documentação e ao template; nenhum arquivo de código, migração, dependência, nota de versão publicada ou imagem foi modificado/removido.
- `git diff --check`: sem erros de whitespace.

**Conferência de navegação:** 72 arquivos Markdown e 554 links locais, incluindo âncoras; nenhum destino ausente após a revisão. URLs externas não são certificadas por essa conferência de caminhos locais.

## Evidências anteriores preservadas

A aprovação da recuperação no Windows é a saída fornecida pelo operador: 7 testes em 7,122 s, `OK`, banco temporário removido e relatório copiado. O JSON local não foi recebido separadamente. O [relatório de recuperação](recuperacao-postgresql-2026-12-01.md) preserva essa origem e as execuções de CI.

As capturas existentes mantêm suas versões e dados fictícios. Os [destaques anteriores](../historico-atualizacoes.md), [21 notas de versão](../releases/README.md), [CHANGELOG](../../CHANGELOG.md) e [evolução visual](../evolucao-visual.md) continuam acessíveis.

## Limites e próximos passos

As instruções foram confrontadas com os comandos e fontes presentes; esta revisão não executou instalação nova no computador do operador, envio SMTP, OAuth real, transferência externa de backup ou publicação em servidor. As rotinas de CI continuam com seus próprios gatilhos; seus resultados identificam a revisão executada.

Definição de licença de distribuição e canal privado de relatos de segurança permanecem pendentes do mantenedor; nenhum desses compromissos foi inventado pela documentação. A próxima etapa técnica continua sendo ampliar a homologação funcional PostgreSQL e preparar operação/recuperação da instalação escolhida antes do fechamento estruturado.
