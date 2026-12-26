# PR #101 — proposta de triagem temporária do Pillow

**Situação: proposta local, desativada e pendente de aprovação do mantenedor.** Nenhuma exceção foi publicada no PR #101. A instalação permanece na v1.25.0; banco, arquivos, `.env` e volumes não são utilizados por esta proposta.

## Fatos conferidos em 26/12/2026

- A revisão `18923abfe9cc6ad8d2b43a2fab43457717a9202f` do PR #101 tem cinco checks aprovados e auditoria bloqueada por Pillow 13.0.0 / CVE-2026-137940.
- O [aviso oficial](https://github.com/python-pillow/Pillow/security/advisories/GHSA-rr9w-vmjp-9cg9) descreve falha nas operações matemáticas de ImageMath e indica correção em 13.1.0. A consulta ao [PyPI oficial](https://pypi.org/pypi/pillow/json) retornou 13.0.0 como atual e nenhum arquivo 13.1.0.
- Foram revisados [validação da foto](../../helpdesk/forms_perfil.py) e [exibição do perfil](../../helpdesk/perfis.py), além de busca nas fontes helpdesk/core/scripts. Não foram encontradas chamadas a ImageMath. O formulário aceita JPEG/PNG, limita tamanho/dimensões, normaliza para PNG e redimensiona. Essa revisão não é prova formal de inexistência de todo caminho indireto em dependências.
- A [documentação do pip-audit](https://github.com/pypa/pip-audit#troubleshooting) admite triagem de um alerta específico quando não aplicável ao uso. Essa é uma decisão temporária de risco do mantenedor; não significa dependência corrigida nem auditoria sem vulnerabilidades.

## Caminhos para continuar

1. **Correção definitiva:** quando uma versão corrigida oficial estiver disponível, atualizar Pillow e seu piso, regenerar hashes preservando as demais dependências, auditar e executar regressões antes de integrar. A publicação e a atualização Docker da v1.26.0 continuam separadas.
2. **Opção temporária proposta para revisão:** aceitar somente este alerta no pacote/versão revisados, até 02/01/2027 00:00 UTC, com as condições automáticas abaixo. A política real está `pendente`, com aprovação sem data: portanto não libera a auditoria.
3. Enquanto a decisão ou a versão oficial não chegam, a implementação da v1.26.0 pode ser desenvolvida em branch e banco fictício separados, mantendo a instalação atual e seu bloqueio de integração.

## Condições da proposta

- Auditoria completa continua executando `pip-audit --require-hashes`, em formato JSON. Não usa `continue-on-error`, filtro geral por pacote ou comando que esconda todas as falhas.
- Só pode ser aceito um alerta, identificado por CVE-2026-137940/GHSA-rr9w-vmjp-9cg9, em Pillow 13.0.0. Novo alerta, outro pacote/versão, relato incompleto, dependência não auditada ou erro da ferramenta mantêm o bloqueio.
- Aprovação explícita, datada e prazo máximo são obrigatórios. A partir de 02/01/2027 00:00 UTC a exceção deixa de valer.
- Se a distribuição oficial 13.1.0 for publicada, a exceção deixa de valer, exigindo atualização e nova auditoria. Falha de rede/consulta ou metadados inconclusivos bloqueiam; não são interpretados como ausência de correção.
- Mudança no lockfile ou nos dois arquivos de imagem revisados exige nova triagem. As impressões dos textos normalizam LF para funcionar em Windows/Linux.
- Novos imports Pillow fora do conjunto revisado, referências a ImageMath ou introdução de execução/importação dinâmica reconhecível bloqueiam. A verificação estática é conservadora, não é um analisador formal de fluxo de dados.
- O relatório mantém o alerta visível e usa status `aprovado_com_excecao_temporaria` quando a exceção for válida, sem chamar isso de zero vulnerabilidades. A CI proposta conserva o relatório como artefato.

## Preservação e sequência posterior

O preparo e os testes desta proposta ocorrem somente em checkout e ambiente de ferramentas separados. Não é necessário atualizar Docker, restaurar banco, alterar `.env`, remover volume ou importar dados para tratar a auditoria.

Após eventual aprovação: datar e ativar a política, alinhar a descrição/documentação do PR #101 para registrar a exceção, publicar a revisão e acompanhar todos os checks. As quatro melhorias e 36 critérios da v1.26.0 continuam no planejamento; aprovação da exceção não implementa nem instala a versão.

Antes da atualização Docker futura: confirmar tag/commit, pausar escritores, criar/verificar backup com a imagem anterior antes de trocar código/reconstruir, preservar a imagem anterior, reutilizar `.env`/volumes e comparar inventário integral antes/depois. Recuperação somente em destino novo.

## Validação local da proposta desativada

Em 26/12/2026: 27 testes das condições de segurança aprovados, incluindo alerta novo, erro da ferramenta, relatório incompleto, política pendente, vencimento inclusive durante a consulta, publicação da correção, falha de rede, alteração de dependências/fontes e nova API. Conferidos 125 arquivos Python de aplicação/scripts; consulta real ao endpoint oficial confirmou ausência da 13.1.0. A auditoria real registrou o alerta e continuou bloqueada com o motivo de aprovação pendente, sem aplicar exceção. Não houve execução das suítes completas do portal nem alteração na instalação nesta proposta.
