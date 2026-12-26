# PR #101 — exceção temporária controlada do Pillow

**Situação: ativação autorizada pelo mantenedor em 26/12/2026.** Aprovação registrada em `2026-12-26T16:01:32.802298+00:00`; validade máxima até **02/01/2027 00:00 UTC (01/01/2027 às 21h de São Paulo)**, sujeita às condições abaixo. Esta revisão do PR #101 ativa a política; a publicação e os checks têm resultados próprios no PR. A instalação permanece na v1.25.0; banco, arquivos, `.env` e volumes não são utilizados pela auditoria.

## Fatos conferidos em 26/12/2026

- A revisão anterior `18923abfe9cc6ad8d2b43a2fab43457717a9202f` do PR #101 teve cinco checks aprovados e auditoria bloqueada por Pillow 13.0.0 / CVE-2026-137940.
- O [aviso oficial](https://github.com/python-pillow/Pillow/security/advisories/GHSA-rr9w-vmjp-9cg9) descreve falha nas operações matemáticas de ImageMath e indica correção em 13.1.0. A consulta ao [PyPI oficial](https://pypi.org/pypi/pillow/json) retornou 13.0.0 como atual e nenhum arquivo 13.1.0.
- Foram revisados [validação da foto](../../helpdesk/forms_perfil.py) e [exibição do perfil](../../helpdesk/perfis.py), além de busca nas fontes helpdesk/core/scripts. Não foram encontradas chamadas a ImageMath. O formulário aceita JPEG/PNG, limita tamanho/dimensões, normaliza para PNG e redimensiona. Essa revisão não é prova formal de inexistência de todo caminho indireto em dependências.
- A [documentação do pip-audit](https://github.com/pypa/pip-audit#troubleshooting) admite triagem de um alerta específico quando não aplicável ao uso. Essa é uma decisão temporária de risco do mantenedor; não significa dependência corrigida nem auditoria sem vulnerabilidades.

## Caminhos para continuar

1. **Correção definitiva:** quando uma versão corrigida oficial estiver disponível, atualizar Pillow e seu piso, regenerar hashes preservando as demais dependências, auditar e executar regressões antes de integrar. A publicação e a atualização Docker da v1.26.0 continuam separadas.
2. **Opção temporária autorizada:** aceitar somente este alerta no pacote/versão revisados, até 02/01/2027 00:00 UTC, com as condições automáticas abaixo. A política real está `aprovada`, com data de aprovação explícita. A permissão é conferida em cada auditoria; não equivale a aprovação incondicional dos checks.
3. A implementação da v1.26.0 continua sendo uma entrega posterior em branch e banco fictício separados. Esta autorização cobre auditoria, publicação da revisão e acompanhamento das validações; não integra o PR nem atualiza o Docker.

## Condições da exceção autorizada

- Auditoria completa continua executando `pip-audit --require-hashes`, em formato JSON. Não usa `continue-on-error`, filtro geral por pacote ou comando que esconda todas as falhas.
- Só pode ser aceito um alerta, identificado por CVE-2026-137940/GHSA-rr9w-vmjp-9cg9, em Pillow 13.0.0. Novo alerta, outro pacote/versão, relato incompleto, dependência não auditada ou erro da ferramenta mantêm o bloqueio.
- Aprovação explícita, datada e prazo máximo são obrigatórios. A partir de 02/01/2027 00:00 UTC a exceção deixa de valer.
- Se a distribuição oficial 13.1.0 for publicada, a exceção deixa de valer, exigindo atualização e nova auditoria. Falha de rede/consulta ou metadados inconclusivos bloqueiam; não são interpretados como ausência de correção.
- Mudança no lockfile ou nos dois arquivos de imagem revisados exige nova triagem. As impressões dos textos normalizam LF para funcionar em Windows/Linux.
- Novos imports Pillow fora do conjunto revisado, referências a ImageMath ou introdução de execução/importação dinâmica reconhecível bloqueiam. A verificação estática é conservadora, não é um analisador formal de fluxo de dados.
- O relatório mantém o alerta visível e usa status `aprovado_com_excecao_temporaria` quando a exceção for válida, sem chamar isso de zero vulnerabilidades. A CI conserva o relatório como artefato por sete dias.

## Preservação e sequência posterior

O preparo e os testes desta manutenção ocorrem somente em checkout e ambiente de ferramentas separados. Não é necessário atualizar Docker, restaurar banco, alterar `.env`, remover volume ou importar dados para tratar a auditoria.

Após a autorização recebida: política datada e ativada nesta revisão, documentação/descrição do PR #101 alinhadas, publicação e acompanhamento de todos os checks. O resultado local aprovado com exceção e os resultados da CI ficam separados; não há alegação de zero vulnerabilidades. As quatro melhorias e 36 critérios da v1.26.0 continuam no planejamento; aprovação da exceção não implementa nem instala a versão.

Antes da atualização Docker futura: confirmar tag/commit, pausar escritores, criar/verificar backup com a imagem anterior antes de trocar código/reconstruir, preservar a imagem anterior, reutilizar `.env`/volumes e comparar inventário integral antes/depois. Recuperação somente em destino novo.

## Validação local da proposta desativada

Em 26/12/2026: 27 testes das condições de segurança aprovados, incluindo alerta novo, erro da ferramenta, relatório incompleto, política pendente, vencimento inclusive durante a consulta, publicação da correção, falha de rede, alteração de dependências/fontes e nova API. Conferidos 125 arquivos Python de aplicação/scripts; consulta real ao endpoint oficial confirmou ausência da 13.1.0. A auditoria real registrou o alerta e continuou bloqueada com o motivo de aprovação pendente, sem aplicar exceção. Não houve execução das suítes completas do portal nem alteração na instalação nesta proposta.

## Separação das evidências

A validação do planejamento original, no commit `18923abfe9cc6ad8d2b43a2fab43457717a9202f`, conferiu vinte arquivos somente documentais. Esse resultado permanece histórico e não descreve o escopo ampliado desta manutenção, que altera workflow e acrescenta ferramenta/testes de auditoria. Os 36 critérios e MUD-27–30 são futuros; os testes de guardas da auditoria não implementam os cenários da v1.26.0. Os comandos/resultados de ativação e da revisão final serão registrados separadamente no PR.

## Ativação autorizada e validação local

A aprovação do mantenedor foi recebida nesta conversa em 26/12/2026 e registrada na política com data UTC, mantendo o prazo e o escopo da proposta. A política ativada passou novamente pelos **27 testes**, sem falhas/erros/ignorados. A auditoria real do lockfile Windows concluiu às **16:02:10 UTC** com status **`aprovado_com_excecao_temporaria`**, um único alerta Pillow 13.0.0 / CVE-2026-137940, alias GHSA-rr9w-vmjp-9cg9, **125 fontes** conferidas e correção oficial ainda ausente no endpoint consultado.

O alerta continua presente no JSON. O resultado local comprova a aplicação das condições naquele instante e ambiente; a CI Linux da revisão publicada faz sua própria consulta. A instalação local permanece no commit `a673b633e13fbd09e1abaa5fb61ad7a70e4d9825`, limpa, com `.env` atual conferido por comparação privada e sem operações no Docker/banco.

[Registro sanitizado de ativação e conferência](evidencias/triagem-pillow-pr101-2026-12-26.json). Resultados dos checks da revisão final, com comandos e contagens reais, ficam registrados na descrição do PR #101; não são antecipados por este relatório.
