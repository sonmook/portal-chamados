# Correção da auditoria de dependências do PR #98 — 15/12/2026

[Relatórios](README.md) · [Dependências](../dependencias.md) · [Planejamento v1.25.0](../planejamento-gestao-mudancas-v1.25.0.md) · [Evidências sanitizadas](evidencias/correcao-dependencias-pr98-2026-12-15.json)

## Erro e correção

O [PR #98](https://github.com/sonmook/portal-chamados/pull/98), inicialmente documental, falhou no check `dependencies` na revisão `afd96622a989ea1bafdc71c5e0763621950434bd`. A [execução original](https://github.com/sonmook/portal-chamados/actions/runs/49573921717) teve cinco checks aprovados e auditoria reprovada: nove vulnerabilidades conhecidas no Django 6.0.9 herdado da base.

IDs reportados: CVE-2026-111211, CVE-2026-111362, CVE-2026-132092, CVE-2026-132809, CVE-2026-115868, CVE-2026-127929, CVE-2026-124827, CVE-2026-119642 e CVE-2026-125673. Não houve avaliação de exploração dessas falhas nesta instalação. As [notas oficiais do Django 6.0.11](https://docs.djangoproject.com/en/6.0/releases/6.0.11/) e a [publicação do fornecedor](https://www.djangoproject.com/weblog/2026/dec/02/security-releases/) identificam a correção de dezembro; ela acumula as correções de 6.0.10.

`requirements.in` passa a exigir `Django>=6.0.11,<6.1`; `requirements.txt` fixa **6.0.11** com hashes regenerados pelo pip-tools 7.6.2 em Linux/Python 3.12. Apenas a versão e os dois hashes do Django mudaram no lockfile; todas as outras versões e o complemento PostgreSQL foram preservados. Auditoria, hashes e TLS permanecem ativos, sem exceções de CVE.

Comando da geração dirigida, preservando as outras dependências já fixadas:

```sh
python -m piptools compile --generate-hashes --strip-extras --upgrade-package Django==6.0.11 --no-emit-index-url --no-emit-trusted-host --output-file requirements.txt requirements.in
```

## Validações concluídas nesta correção

Checkout separado da instalação, após a revisão documental acima e com os requisitos identificados por SHA-256 no JSON. Instalação de teste nova, sem copiar o `.env` ou os volumes originais; ferramentas de auditoria separadas da aplicação.

| Execução | Resultado observado |
| --- | --- |
| `pip install --require-hashes -r requirements.txt` / Windows Python 3.12 | Instalação nova aprovada; Django 6.0.11 confirmado. A instalação Linux é validada pelos checks da revisão final. |
| `pip-audit --require-hashes -r requirements.txt` / pip-audit 2.10.1 | **17 dependências, zero vulnerabilidades conhecidas**, nenhuma ignorada; consulta PyPI em 15/12/2026. |
| `python scripts/validar_atualizacao.py` / Linux SQLite | Metadados, `pip check`, configuração Django e ausência de migrações aprovados. **826 testes em 175.633 s**, sem falhas/erros; **29 exclusivos PostgreSQL ignorados** neste backend. |
| Mesmo comando / Windows SQLite local | Etapas preliminares aprovadas; 826 testes com **14 erros de `git init`** ao criar repositórios temporários dos testes de publicação e 30 ignorados, incluindo os exclusivos PostgreSQL. Os mesmos 14 testes passaram quando repetidos isoladamente; isso não transforma a suíte completa local em aprovada. A validação Windows completa da CI tem resultado próprio. |
| Preservação da instalação | Checkout instalado limpo no mesmo commit v1.24.0 e `.env` idêntico por hash privado antes/depois. Nenhum comando de atualização, restauração, migração ou escrita nos volumes originais. |

A situação dos checks Linux, Windows, auditoria, Docker/HTTPS, visual, Excel e PostgreSQL pertence à **revisão final do [PR #98](https://github.com/sonmook/portal-chamados/pull/98)** e deve ser conferida ali antes do merge. Este registro local não declara antecipadamente sucesso da CI. Os 51 cenários e 826 testes da instalação anterior continuam com sua origem histórica; os MUD-23–26/55 cenários do plano v1.25.0 permanecem previstos.

## Limites e implantação

O PR agora combina planejamento e manutenção de uma dependência existente. Não implementa MEL-M13–16, não altera modelos/migrações, workflows ou configuração, não incrementa `VERSION` e não modifica tags/notas publicadas. É preparação técnica para corrigir os checks, sem nova Release ou atualização Docker nesta etapa.

A instalação continua na v1.24.0 publicada, com seu código, configuração e volumes preservados. Os testes desta correção usam ambiente separado; não houve nova conferência integral do banco/arquivos instalado nem novo backup, pois a instalação não foi atualizada. Uma futura implantação segue o procedimento existente: backup verificado com a imagem anterior, reutilização de `.env`/volumes e comparação integral dos dados. Dados, configuração e seu hash permanecem privados. A auditoria consulta vulnerabilidades conhecidas nas dependências Python; não é varredura da infraestrutura, das imagens base ou prova de ausência de falhas desconhecidas.
