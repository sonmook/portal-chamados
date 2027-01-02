# Dependências e auditorias

## Pendência atual — Pillow, 02/01/2027

A auditoria real da atualização v1.26.0 retornou **bloqueado**, com `excecao_aplicada=false`: a exceção do PR #101 venceu em **02/01/2027 00h UTC (01/01 às 21h São Paulo)**. Mantido o alerta CVE-2026-137940/GHSA-rr9w-vmjp-9cg9 em Pillow 13.0.0. A consulta oficial registrada às 04:20 UTC ainda mostrou a versão atual 13.0.0 e o endpoint 13.1.0 ausente (404). [Horários, fontes e limites](relatorios/v1.26.0-windows-2027-01-02.md#pendência-da-auditoria-do-pillow).

Prazo, política, dependências e guardas não foram alterados. Resultados funcionais de 911 testes/59 cenários não constituem aprovação da auditoria. Os 7/7 checks de 26/12 pertencem àquela data, anterior à expiração. Este PR documental preserva o bloqueio; a correção exige manutenção específica e novas validações.

[Índice](README.md) · [Desenvolvimento](desenvolvimento.md) · [Validação](validacao-atualizacoes.md)

## Manutenção atual

Use Python 3.12. `requirements.in` declara dependências diretas, `requirements.txt` fixa versões e hashes e `requirements-postgres-test.txt` acrescenta o driver do ambiente PostgreSQL de testes. Instale com `python -m pip install --require-hashes -r requirements.txt`, usando o Python da venv; o build PostgreSQL instala seu complemento com o mesmo modo de hashes.

Para atualizar o lockfile principal, use um ambiente de ferramentas com pip-tools 7.6.2 e `pip-compile --generate-hashes --strip-extras --upgrade --no-emit-index-url --no-emit-trusted-host --output-file requirements.txt requirements.in`. Revise o diff, confira compatibilidade/auditoria e valide os backends afetados; não edite hashes para contornar falhas.

Os registros abaixo são históricos. Contagens de pacotes/testes e resultados de vulnerabilidades correspondem à data e revisão indicadas. A CI repete a consulta de dependências e as verificações de instalação Linux/Windows; isso não representa uma varredura de toda a infraestrutura ou das bibliotecas de CDN.

## Exceção temporária do Pillow — PR #101, 26/12/2026

Pillow continua em **13.0.0**, com o alerta **CVE-2026-137940/GHSA-rr9w-vmjp-9cg9** visível. O mantenedor autorizou uma exceção restrita e datada, no máximo até **02/01/2027 00:00 UTC**, encerrada antes se a correção 13.1.0 for publicada. A triagem do fluxo JPEG/PNG não encontrou uso de ImageMath nas fontes revisadas; é avaliação limitada ao código/dependências identificados, não prova formal de ausência de todos os caminhos indiretos.

A CI executa `python scripts/auditar_dependencias.py`, que mantém a consulta integral do pip-audit com hashes, exige política/escopo/prazo válidos e bloqueia novos alertas, falhas ou mudanças nas condições. Guarda o relatório explícito como artefato; aprovação com exceção não significa zero vulnerabilidades. Uma vez disponível, atualizar a correção oficial e remover esta exceção após validar. [Fonte, condições e resultados](relatorios/triagem-pillow-pr101-2026-12-26.md).

## Correção da auditoria do PR #98 — 15/12/2026

Django 6.0.9 → **6.0.11**, mantendo a série 6.0 e todas as outras versões fixadas. Piso de `requirements.in` e hashes de `requirements.txt` regenerados por pip-tools 7.6.2 com atualização dirigida (`--upgrade-package Django==6.0.11`); complemento PostgreSQL inalterado. Auditoria pip-audit 2.10.1/PyPI: 17 dependências e zero vulnerabilidades conhecidas, sem exceções. [Resultados, comandos e limites](relatorios/correcao-dependencias-pr98-2026-12-15.md). Preparação técnica no PR, sem instalação ou nova Release; a v1.24.0 do Docker permanece inalterada.

## Auditoria de dependências — 01/11/2026

Ferramenta: pip-audit 2.10.1, serviço PyPI. Escopo: dependências Python de execução,
incluindo transitivas. A consulta inicial encontrou 25 registros em Django 6.0.4,
com duplicações na resposta do serviço: 13 IDs distintos.

Atualizações aplicadas: Django 6.0.4 → 6.0.9; sqlparse 0.6.0 → 0.6.1.
O lockfile final contém 14 dependências de execução, fixadas com hashes.
A consulta do lockfile final não reportou vulnerabilidades conhecidas.

IDs encontrados antes da atualização:

- PYSEC-2026-197
- PYSEC-2026-198
- PYSEC-2026-199
- PYSEC-2026-200
- PYSEC-2026-201
- PYSEC-2026-2090
- PYSEC-2026-2091
- PYSEC-2026-2092
- PYSEC-2026-3717
- PYSEC-2026-4035
- PYSEC-2026-50
- PYSEC-2026-54
- PYSEC-2026-55

Para repetir (em ambiente de ferramentas com pip-audit instalado):

```bash
python -m pip_audit --require-hashes -r requirements.txt
```

Nenhum advisory foi ignorado e nenhuma verificação TLS/hash foi desativada.
Os 67 testes, instalação em venv vazio, checks e coleta de estáticos foram
validados em Linux/Python 3.12. A consulta reflete os dados disponíveis nessa data;
não é garantia de ausência de vulnerabilidades desconhecidas. O CI repete a
consulta semanalmente e em alterações.

Não inclui bibliotecas do navegador/CDNs, imagens de sistema, infraestrutura,
ferramentas de desenvolvimento ou testes de exploração das falhas reportadas.
A confirmação de execução do workflow no GitHub é separada da validação local.


## Complemento de homologação — 01/11/2026

Adicionados Gunicorn 25.3.0 e packaging 26.3 para o servidor WSGI. A auditoria
PyPI do lockfile com 16 dependências não reportou vulnerabilidades conhecidas.
A imagem Docker foi construída com verificação de hashes/TLS. Este resultado não
é uma varredura das imagens base Python/Caddy nem dos pacotes do sistema operacional.

## Preparação da v1.2.0 — Fotos de perfil

Pillow 13.0.0 adicionado para decodificar, validar, orientar e normalizar as fotos de perfil. As dependências anteriores foram mantidas; o lockfile foi regenerado com hashes.

## Preparação da v1.8.0 — Instalação no Windows

`tzdata==2026.6` passa a ser dependência explícita, com hashes oficiais do wheel e do sdist. Isso permite instalar `requirements.txt` em modo de hashes no Windows sem pré-instalar `tzdata` manualmente. A dependência fica fixada também no Linux para manter o lockfile reproduzível entre plataformas; os pacotes anteriores permanecem nas mesmas versões. O CI inclui instalação nativa no Windows.
