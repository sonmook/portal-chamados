# Homologação funcional no navegador

**Atualização local v1.26.0 em 02/01/2027:** 911 testes PostgreSQL sem ignorados e 59 cenários Chromium, com recuperação e seis bancos temporários criados/removidos. `.env`/volumes e dados preservados. **Auditoria do Pillow bloqueada por exceção expirada**, sem prorrogação. [Revisão instalada, backup, resultados e limites](relatorios/v1.26.0-windows-2027-01-02.md). Esses resultados são distintos da CI da implementação e deste PR documental.

**Contrato da v1.26.0 integrada no PR #102:** o comando conjunto exige **59 cenários** (21 atendimento/inventário, oito PRBs e 30 Mudanças). MUD-27–30 e o grupo `navegacao_planejamento` exigem `transferencia`, `retomada`, `janela` e `rascunho` estritamente booleanos e verdadeiros, além dos contratos anteriores. Relatórios novos devem ter revisão/versão/backend efetivos, recuperação e, no PostgreSQL, seis bancos temporários criados/removidos. [Resultados locais e limites](relatorios/v1.26.0-2026-12-26.md). Os registros abaixo preservam suas versões históricas.

Na **v1.25.0**, integrada no PR #99 e publicada, o orquestrador exige **55 cenários**: 21 atendimento/inventário, oito PRBs e 26 mudanças, com MUD-23–26 e os quatro indicadores booleanos de `orientacao_consulta`. Confere revisão esperada, versão/backend, recuperação e contratos anteriores. [Resultados e limites](relatorios/v1.25.0-2026-12-16.md).

Na **v1.24.0**, `python scripts/homologar_navegador.py` exige 51 cenários SQLite: 21 de atendimento/inventário, oito de PRBs e 22 de mudanças. MUD-19–22 ampliam relatos, retomada acessível, contexto de revisões e janela na fila, com teclado e uso sem JavaScript. O resumo exige os quatro indicadores de `consulta_relatos`, além dos indicadores anteriores, e recuperação/limpeza de cada massa. [Resultados da implementação e limites](relatorios/v1.24.0-2026-12-11.md); registros abaixo preservam as versões anteriores.

A [atualização Docker/Windows da v1.24.0 em 11/12/2026](relatorios/v1.24.0-windows-2026-12-11.md) aprovou 826 testes PostgreSQL sem ignorados e 51 cenários no ambiente instalado, com dados existentes preservados. Esse registro é separado da implementação e dos resultados históricos abaixo.

Na v1.21.0, o comando completo acrescenta MUD-01–10 em um terceiro processo isolado. O resumo exige os 39 casos e relatórios novos com versão, revisão, backend, recuperação e limpeza coerentes. Evidências de mudanças ficam em `mudancas/`. [Cobertura e resultados](relatorios/v1.21.0-2026-12-03.md); o histórico abaixo preserva as versões anteriores.

Desde a v1.20.0, execute `python scripts/homologar_navegador.py` para a homologação completa: 21 cenários deste roteiro e oito de [Problemas/PRBs](problemas-prb.md), com processos, massas e recuperação independentes. `resumo.json` só aprova se os dois roteiros e a limpeza forem aprovados. O comando antigo continua executando somente a parte de atendimento/inventário.

[Resultado aprovado em 24/11/2026, com capturas e uma observação de interface](relatorios/homologacao-v1.17.2-2026-11-24.md).

O comando `scripts/validar_fluxo_atendimento.py` complementa os testes Django, a validação visual e a homologação Docker/HTTPS. Executa os formulários reais no Chromium com CSRF e sessões independentes: um solicitante, outro solicitante sem acesso, um técnico coordenador da equipe inicial, um técnico da equipe de destino e uma administradora.

Todas as contas, chamados e arquivos são fictícios. O modo padrão usa SQLite em diretório temporário exclusivo; `--postgresql` usa dois bancos temporários próprios, pelo serviço Docker de [homologação PostgreSQL](homologacao-postgresql.md). Uploads e backup também são temporários. O roteiro não lê nem modifica o banco da instalação.

## Cobertura do roteiro

| Código | Cenário e verificação |
| --- | --- |
| HF-01 | Solicitante abre chamado com PNG; regra de encaminhamento, prazo e download do anexo conferidos. |
| HF-02 | Outro solicitante recebe 404 no chamado/anexo e 403 no Excel administrativo. |
| HF-03 | Técnico assume pelo formulário; responsável muda e prazo é preservado. |
| HF-04 | Resposta pública aparece ao solicitante e gera notificação. |
| HF-05 | Nota e PNG internos aparecem somente à TI; solicitante recebe 404 no arquivo e não recebe aviso privado. |
| HF-06 | Espera por solicitante e resposta do cliente retomam atendimento sem mudar o prazo. |
| HF-07 | Coordenador transfere entre equipes; SLA é preservado, técnico anterior perde acesso e destino recebe o histórico autorizado. |
| HF-08 | Primeiro encerramento salva solução, autor, equipe e ciclo. |
| HF-09 | Solicitante abre aviso e reabre com justificativa; nova contagem de ciclo e histórico anterior conferidos. |
| HF-10 | Segundo encerramento mantém as duas resoluções e os autores históricos. |
| HF-11 | Administradora aplica filtros e confere um chamado, duas resoluções, 100% de SLA e nenhum ativo. |
| HF-12 | Downloads reais de CSV e Excel conferidos: filtros, ciclos, título, equipe e autor; resumo Excel concilia números. |
| HF-13 | Auditoria acessível à administradora e nenhuma exceção JavaScript nas páginas do fluxo. |
| HF-14 | Backup/restauração com todas as tabelas logicamente idênticas, arquivos privados idênticos e banco de origem preservado. |
| HF-15 | Nova instância sobre a cópia restaurada: login, histórico, anexos autorizados, nota oculta ao cliente e indicadores/Excel novamente conferidos. |
| IN-01 | Cadastro administrativo de locais, equipamentos e responsáveis, com histórico; captura desktop/celular. |
| IN-02 | Vínculo pelo técnico; responsável pelo uso continua sem acesso interno. |
| IN-03 | Movimentação entre equipes registra antes/depois e revoga consulta da equipe anterior. |
| IN-04 | Substituição após reabertura preserva ativo do ciclo anterior; baixa impede novos vínculos. |
| IN-05 | CSV filtrado, catálogo de locais administrativo e inativação sem perda histórica. |
| IN-06 | Inventário e vínculos recuperados; edição na cópia restaurada não escreve na origem. |

O job também valida os **dois arquivos Excel baixados no navegador** com o Open XML SDK da Microsoft, além da checagem do modelo e de outra exportação no job `excel`.

## Verificações adicionais da v1.17.3

O roteiro confere a identificação do responsável e a orientação de resposta no perfil do solicitante, a ausência dessa orientação no perfil administrativo de consulta e no chamado concluído da aplicação restaurada. A captura `07-responsavel-administrador.png` documenta a consulta administrativa. As evidências originais da v1.17.2 permanecem no relatório histórico.

## Executar

Com as dependências do projeto instaladas em ambiente de desenvolvimento:

```sh
python -m pip install playwright==1.62.0
python -m playwright install --with-deps chromium
python scripts/validar_fluxo_atendimento.py
```

Use o Python da venv. Playwright e Chromium são ferramentas de teste; o portal não depende deles para executar. A verificação exige disponibilidade dos recursos CDN já usados pelas páginas, com TLS validado. No workflow principal, a CI instala essas ferramentas no job visual. A imagem opcional do workflow PostgreSQL também as instala para o mesmo roteiro.

No modo SQLite, as evidências ficam em `artifacts/homologacao-funcional/`: relatório `resultados.json` com versão, commit e resultados por cenário; capturas com hashes; CSV e dois Excel. Esse diretório é ignorado pelo Git. O artefato `nexaltri-visual` da CI reúne essas evidências e as capturas responsivas por 14 dias. Uma falha interrompe o roteiro e produz resultado parcial e capturas de diagnóstico quando o navegador já iniciou.

## Interpretação dos resultados

Uma execução aprovada comprova o cenário descrito com dados fictícios, na revisão identificada pelo relatório. O teste usa navegador, servidor Django e armazenamento SQLite reais, em processo isolado; não usa `force_login` nem POST direto para simular as ações dos formulários.

A restauração é comparada antes de fazer login na cópia, pois o login cria sessões e avisos administrativos próprios da nova navegação. Depois, a cópia restaurada é aberta pelo navegador com os perfis autorizados.

SMTP externo, Google OAuth real, domínio público e capacidade sob carga não fazem parte deste roteiro. Os avisos validados são as notificações internas do portal. A leitura e a validação Open XML complementam os testes do Excel; não representam automação do aplicativo Microsoft Excel.

[Homologação Docker/HTTPS e implantação](homologacao.md) · [Validação completa Linux/Windows](validacao-atualizacoes.md).
