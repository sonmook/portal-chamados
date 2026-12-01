# Desenvolvimento local

[Índice](README.md) · [Arquitetura](arquitetura.md) · [Contribuir](../CONTRIBUTING.md)

## Escolher o ambiente

Para testar no Windows com PostgreSQL, siga [o guia Docker](postgresql-testes.md). Os comandos abaixo preparam desenvolvimento com Python e **SQLite**, em `core.settings`, na porta **8000**. O login local não depende do Google.

Pré-requisitos: Git e Python **3.12**, conforme [.python-version](../.python-version). Crie a `.venv` dentro da pasta do clone; não é necessário ativá-la quando o caminho completo do Python é usado.

## Clonar

Na pasta que guardará o projeto, execute um comando por vez:

```sh
git clone --branch main https://github.com/sonmook/portal-chamados.git nexaltri-git
cd nexaltri-git
```

Use uma pasta nova. Se já possui dados/configuração em outro checkout ou ZIP, veja [atualização](atualizacao.md) antes de iniciar outro ambiente.

## Windows / PowerShell

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --require-hashes -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\iniciar-portal.cmd
```

Pare se ocorrer erro em qualquer comando. `createsuperuser` é necessário apenas para o primeiro administrador do banco novo. Abra **http://127.0.0.1:8000/**. O inicializador supervisiona portal e alertas; Ctrl+C encerra ambos. Ele não instala dependências nem aplica migrações por conta própria. [Parâmetros e diagnóstico](inicializacao-windows.md).

## Linux/macOS

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install --require-hashes -r requirements.txt
.venv/bin/python manage.py migrate
.venv/bin/python manage.py createsuperuser
.venv/bin/python scripts/iniciar_local.py
```

Use Python 3.12 mesmo quando o comando disponível tiver outro nome. O inicializador é voltado ao desenvolvimento. A execução nativa em macOS não possui a mesma evidência de CI de Linux/Windows.

## Configuração e dados locais

O perfil padrão lê variáveis do processo e gera `.django-secret-key` quando a chave não foi fornecida; ele não carrega um `.env` automaticamente. SQLite usa `db.sqlite3`, e uploads ficam em `media/`. Esses arquivos são ignorados pelo Git. Uma chave de desenvolvimento nova invalida sessões antigas; preserve a configuração ao atualizar a mesma instalação.

Para verificar o ambiente sem iniciar serviços:

```powershell
.\iniciar-portal.cmd --verificar
```

Dados fictícios opcionais, no Windows:

```powershell
.\.venv\Scripts\python.exe manage.py criar_dados_demo
```

O comando imprime as senhas das contas que cria; não há senha padrão fixa na documentação. Veja [dados de demonstração](dados-demonstracao.md). Clientes são cadastrados por administradores no portal; o cadastro público está fechado.

## Validar o trabalho

Windows:

```powershell
.\.venv\Scripts\python.exe scripts/validar_atualizacao.py
```

Linux/macOS:

```sh
.venv/bin/python scripts/validar_atualizacao.py
```

O comando verifica metadados de versão, compatibilidade de dependências, checks Django, migrações e suíte de testes. Use o perfil adequado: executar no SQLite não demonstra comportamento de bloqueio de linha do PostgreSQL. [Validação e limites](validacao-atualizacoes.md).

Testes de navegador exigem ferramentas separadas, descritas em [auditoria visual](auditoria-visual.md) e [homologação funcional](homologacao-funcional.md). Não são dependências para iniciar o portal.

## Dependências e alterações de banco

`requirements.in` declara as dependências diretas e `requirements.txt` fixa versões/hashes. `requirements-postgres-test.txt` acrescenta o driver para o perfil PostgreSQL; o build instala esse conjunto. Regere lockfiles em ambiente de ferramentas e revise o diff; não acrescente instalações avulsas para contornar hashes. [Manutenção](dependencias.md).

Mudanças de modelos devem incluir migração e cenários dos dados afetados. Antes de atualizar uma instalação com dados, siga [backup e atualização](atualizacao.md). Banco de desenvolvimento, banco temporário de testes e instalação operacional têm finalidades diferentes.
