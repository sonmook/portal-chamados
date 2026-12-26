"""Auditoria integral; exceção proposta exige aprovação e condições verificadas."""
import argparse
import ast
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from urllib.error import HTTPError, URLError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent.parent
IDS = frozenset({'CVE-2026-137940', 'GHSA-rr9w-vmjp-9cg9'})
LIMITE = datetime(2027, 1, 2, tzinfo=timezone.utc)
ARQUIVOS = frozenset({'helpdesk/forms_perfil.py', 'helpdesk/perfis.py'})
PIL_PERMITIDO = frozenset({'Image', 'ImageOps', 'UnidentifiedImageError'})
PYPI = 'https://pypi.org/pypi/pillow/13.1.0/json'


class AuditoriaBloqueada(ValueError):
    pass


def exigir(condicao, mensagem):
    if not condicao:
        raise AuditoriaBloqueada(mensagem)


def hash_lf(caminho):
    return hashlib.sha256(caminho.read_bytes().replace(b'\r\n', b'\n')).hexdigest()


def instante(valor):
    exigir(isinstance(valor, str), 'Data da política ausente ou inválida.')
    try:
        data = datetime.fromisoformat(valor.replace('Z', '+00:00'))
    except ValueError as erro:
        raise AuditoriaBloqueada('Data da política inválida.') from erro
    exigir(data.utcoffset() is not None, 'Data da política sem fuso.')
    return data.astimezone(timezone.utc)


def conferir_relatorio(dados, retorno):
    exigir(retorno in (0, 1), 'pip-audit não concluiu a auditoria.')
    exigir(isinstance(dados, dict), 'Relatório de auditoria inválido.')
    deps = dados.get('dependencies')
    exigir(isinstance(deps, list) and bool(deps), 'Relatório sem dependências auditadas.')
    achados = []
    for dep in deps:
        exigir(isinstance(dep, dict), 'Dependência inválida no relatório.')
        exigir(not dep.get('skip_reason'), 'Uma dependência não foi auditada.')
        exigir(all(isinstance(dep.get(k), str) and dep[k] for k in ('name', 'version')),
               'Identificação de dependência inválida.')
        vulns = dep.get('vulns')
        exigir(isinstance(vulns, list), 'Lista de alertas ausente.')
        for vuln in vulns:
            exigir(isinstance(vuln, dict) and isinstance(vuln.get('id'), str) and bool(vuln['id']),
                   'Identificação de alerta inválida.')
            aliases = vuln.get('aliases', [])
            fixes = vuln.get('fix_versions')
            exigir(isinstance(aliases, list) and all(isinstance(a, str) and a for a in aliases),
                   'Aliases de alerta inválidos.')
            exigir(isinstance(fixes, list) and all(isinstance(v, str) and v for v in fixes),
                   'Versões corrigidas ausentes ou inválidas.')
            achados.append(dict(pacote=dep['name'], versao=dep['version'], id=vuln['id'],
                                aliases=aliases, versoes_corrigidas=fixes))
    exigir((retorno == 1) == bool(achados), 'Saída e código de retorno da auditoria divergentes.')
    return achados


def conferir_achados(achados):
    exigir(len(achados) == 1, 'Alertas adicionais ou duplicados bloqueiam a exceção.')
    a = achados[0]
    exigir(a['pacote'].lower().replace('_', '-') == 'pillow' and a['versao'] == '13.0.0',
           'Exceção não cobre este pacote ou versão.')
    identidades = {a['id'], *a['aliases']}
    exigir(bool(identidades & IDS), 'Alerta fora da exceção proposta.')
    exigir(all(not s.startswith(('CVE-', 'GHSA-')) or s in IDS for s in identidades),
           'Outro alerta de segurança não pode ser dispensado.')
    exigir(set(a['versoes_corrigidas']) <= {'13.1.0'}, 'Correção diferente exige nova avaliação.')


def conferir_fontes(raiz, politica):
    exigir(hash_lf(raiz/'requirements.txt') == politica.get('requirements_sha256_lf'),
           'Dependências mudaram; reavaliar a triagem.')
    fontes = politica.get('fontes_sha256_lf')
    exigir(isinstance(fontes, dict) and set(fontes) == ARQUIVOS, 'Escopo das fontes inválido.')
    for nome, checksum in fontes.items():
        exigir(hash_lf(raiz/nome) == checksum, 'Fluxo de imagens mudou; reavaliar a triagem.')
    total = 0
    for pasta in ('helpdesk', 'core', 'scripts'):
        for arquivo in sorted((raiz/pasta).rglob('*.py')):
            if arquivo.name.startswith('test_') or arquivo.name == 'tests.py':
                continue
            if arquivo.relative_to(raiz).as_posix() == 'scripts/auditar_dependencias.py':
                continue
            arvore = ast.parse(arquivo.read_text(encoding='utf-8-sig'), filename=arquivo.name)
            total += 1
            for no in ast.walk(arvore):
                if isinstance(no, ast.Import):
                    exigir(all(not a.name.startswith('PIL') for a in no.names),
                           'Nova forma de importar Pillow exige revisão.')
                elif isinstance(no, ast.ImportFrom) and (no.module or '').startswith('PIL'):
                    exigir(no.module == 'PIL' and {a.name for a in no.names} <= PIL_PERMITIDO,
                           'API Pillow fora do conjunto revisado.')
                elif isinstance(no, ast.ImportFrom) and no.module == 'importlib':
                    exigir(all(a.name != 'import_module' for a in no.names),
                           'Importação dinâmica exige revisão da triagem.')
                elif isinstance(no, ast.Call):
                    if isinstance(no.func, ast.Name):
                        exigir(no.func.id not in {'eval', 'exec', '__import__'},
                               'Execução dinâmica exige revisão da triagem.')
                    elif isinstance(no.func, ast.Attribute):
                        exigir(no.func.attr not in {'import_module', 'eval', 'point', 'lambda_eval', 'unsafe_eval'},
                               'Operação dinâmica ou matemática exige revisão.')
                if isinstance(no, ast.Constant) and isinstance(no.value, str):
                    exigir('imagemath' not in no.value.lower() and '_imagingmath' not in no.value.lower(),
                           'Referência a ImageMath exige revisão.')
                if isinstance(no, ast.Attribute):
                    exigir(no.attr.lower() not in {'imagemath', '_imagingmath'},
                           'Acesso a ImageMath exige revisão.')
    exigir(total > 0, 'Nenhuma fonte de aplicação foi conferida.')
    return total


def conferir_politica(politica, agora):
    exigir(isinstance(politica, dict) and type(politica.get('schema')) is int
           and politica['schema'] == 1, 'Política inválida.')
    exigir(politica.get('pacote') == 'pillow' and politica.get('versao') == '13.0.0',
           'Pacote ou versão da política inválido.')
    exigir(isinstance(politica.get('ids'), list) and all(isinstance(s, str) for s in politica['ids'])
           and len(politica['ids']) == 2
           and set(politica['ids']) == IDS, 'Exceção genérica ou identificadores inválidos.')
    exigir(politica.get('versao_corrigida') == '13.1.0', 'Versão corretiva diferente exige revisão.')
    exigir(politica.get('aprovacao') == 'aprovada', 'Exceção pendente de aprovação do mantenedor.')
    aprovada = instante(politica.get('aprovada_em_utc'))
    prazo = instante(politica.get('expira_em_utc'))
    exigir(aprovada <= agora < prazo <= LIMITE, 'Exceção expirada ou prazo/aprovação inválidos.')
    exigir(isinstance(politica.get('justificativa'), str) and bool(politica['justificativa'].strip()),
           'Exceção sem justificativa.')
    return prazo


def correcao_publicada(abrir=urlopen):
    try:
        with abrir(PYPI, timeout=15) as resposta:
            exigir(resposta.geturl() == PYPI and resposta.status == 200, 'Resposta inesperada do PyPI.')
            dados = json.load(resposta)
    except HTTPError as erro:
        if erro.code == 404 and erro.url == PYPI:
            return False
        raise AuditoriaBloqueada('Não foi possível confirmar a publicação da correção.') from erro
    except (URLError, TimeoutError, OSError, ValueError) as erro:
        raise AuditoriaBloqueada('Consulta oficial ao PyPI falhou; exceção bloqueada.') from erro
    exigir(isinstance(dados, dict) and isinstance(dados.get('info'), dict)
           and dados['info'].get('version') == '13.1.0' and isinstance(dados.get('urls'), list),
           'Metadados da correção inválidos.')
    # Mesmo arquivos retirados indicam publicação e exigem nova triagem.
    exigir(bool(dados['urls']), 'Metadados sem arquivos não autorizam a exceção.')
    return True


def avaliar(dados, retorno, raiz, politica, relogio, publicada):
    achados = conferir_relatorio(dados, retorno)
    resultado = dict(status='aprovado_sem_excecao', alertas=achados, excecao_aplicada=False)
    if not achados:
        return resultado
    conferir_achados(achados)
    prazo = conferir_politica(politica, relogio())
    fontes = conferir_fontes(raiz, politica)
    estado_publicacao = publicada()
    exigir(type(estado_publicacao) is bool, 'Publicação da correção não foi confirmada.')
    exigir(not estado_publicacao, 'Correção oficial publicada; atualizar Pillow e retirar a exceção.')
    # Rede e conferência de fontes podem atravessar o prazo da exceção.
    instante_final = relogio()
    conferir_politica(politica, instante_final)
    resultado.update(status='aprovado_com_excecao_temporaria', excecao_aplicada=True,
                     expira_em_utc=prazo.isoformat(), fontes_conferidas=fontes,
                     excecao_avaliada_em_utc=instante_final.isoformat(),
                     aviso='Há um alerta conhecido aceito temporariamente; não equivale a dependência corrigida.')
    return resultado


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--saida', type=Path, default=ROOT/'artifacts/auditoria-dependencias.json')
    args = parser.parse_args()
    agora = datetime.now(timezone.utc)
    resultado = dict(status='bloqueado', avaliado_em_utc=agora.isoformat(), excecao_aplicada=False)
    codigo = 1
    try:
        processo = subprocess.run([sys.executable, '-m', 'pip_audit', '--require-hashes',
                                  '-r', str(ROOT/'requirements.txt'), '--format=json'],
                                 cwd=ROOT, capture_output=True, text=True, encoding='utf-8', timeout=300)
        dados = json.loads(processo.stdout)
        resultado['alertas'] = conferir_relatorio(dados, processo.returncode)
        politica = json.loads((ROOT/'scripts/excecao-pillow.json').read_text(encoding='utf-8'))
        resultado.update(avaliar(dados, processo.returncode, ROOT, politica,
                                lambda: datetime.now(timezone.utc), correcao_publicada))
        codigo = 0
    except (AuditoriaBloqueada, OSError, ValueError, SyntaxError, subprocess.TimeoutExpired) as erro:
        resultado['motivo'] = str(erro)
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    args.saida.write_text(json.dumps(resultado, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps(resultado, ensure_ascii=False))
    return codigo


if __name__ == '__main__':
    raise SystemExit(main())
