# Contribuir com o Nexaltri

[README](README.md) · [Documentação](docs/README.md) · [Desenvolvimento](docs/desenvolvimento.md)

## Preparar o trabalho

Leia o [progresso](docs/progresso.md), identifique o ambiente/backend da mudança e parta de uma main atualizada. Use uma branch com finalidade clara, por exemplo `fix/descricao`, `feat/descricao` ou `docs/descricao`. Não trabalhe diretamente sobre a instalação operacional para experimentar uma alteração.

Registre o problema, comportamento esperado e critérios verificáveis. Quando houver erro, inclua passos de reprodução e revisão do código. Remova senhas, tokens, dados pessoais e conteúdo real de chamados dos exemplos. O canal privado para vulnerabilidades ainda precisa ser definido pelo mantenedor; não publique detalhes sensíveis em uma issue aberta.

## Implementação

- Mantenha autorização no servidor e use os serviços de domínio/transações apropriados. [Arquitetura](docs/arquitetura.md).
- Mudanças de modelos incluem migrações e cuidado com dados anteriores; não apague histórico para simplificar o novo fluxo.
- Alterações de SLA, acesso, ciclos, anexos e concorrência exigem cenários relevantes. Mudanças apenas documentais devem conferir links, comandos e coerência com o código.
- Instale com hashes e mantenha os lockfiles; ferramentas de teste ficam separadas das dependências de execução.
- Preserve imagens/relatórios históricos e identifique a versão de qualquer nova captura fictícia.

## Validação

No Windows, com a venv preparada:

```powershell
.\.venv\Scripts\python.exe scripts/validar_atualizacao.py
```

No Linux:

```sh
.venv/bin/python scripts/validar_atualizacao.py
```

Para o PostgreSQL, use o [ambiente isolado](docs/postgresql-testes.md) e as suítes específicas; um teste ignorado no SQLite não é um cenário PostgreSQL executado. Para interface/relatórios, siga [auditoria visual](docs/auditoria-visual.md), [homologação funcional](docs/homologacao-funcional.md) e [Excel](docs/relatorio-excel.md).

Confira o diff e os metadados antes do PR:

```sh
git diff --check
```

Verifique também links relativos e âncoras alteradas. Documente o que foi realmente executado, com comando, resultado, backend e limites. Não repita testes completos por alterações triviais de texto quando a verificação necessária for somente documental; os workflows do repositório continuam com seus próprios gatilhos.

## Pull request

O PR deve explicar o problema e o comportamento resultante, a validação e qualquer efeito de migração/configuração/atualização. Use o [modelo](.github/PULL_REQUEST_TEMPLATE.md). Antes de integrar, confira a revisão final, a situação de todos os checks e eventuais conflitos. Merge, Release e instalação no computador do usuário são estados diferentes.

Em cada entrega, atualize o resumo atual do README, o CHANGELOG e [progresso](docs/progresso.md). Se houver nova versão funcional, atualize também VERSION, notas e índice de versões conforme [versionamento](docs/versionamento.md). Uma alteração de documentação não incrementa por si só a versão do produto.

## Publicação e decisões do mantenedor

A publicação usa o workflow existente e notas versionadas; não mova tags já publicadas nem reescreva relatórios como se fossem evidências de outra revisão. A implantação segue os procedimentos de backup, atualização e validação do ambiente.

Não há arquivo LICENSE nesta revisão. Este guia não atribui uma licença ao projeto nem define prazos de suporte/revisão. Licença e canal privado de segurança são decisões pendentes do mantenedor.
