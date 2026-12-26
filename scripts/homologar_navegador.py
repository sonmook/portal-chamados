"""Executa atendimento/inventário, PRBs e mudanças em três processos independentes."""
import argparse
from datetime import datetime
import json
import os
import re
from pathlib import Path
import subprocess
import sys
import time
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
ROTEIROS = [('atendimento', 'validar_fluxo_atendimento.py', 'resultados.json',
    {f'HF-{n:02}' for n in range(1, 16)} | {f'IN-{n:02}' for n in range(1, 7)}),
    ('problemas', 'validar_fluxo_problemas.py', 'prbs/resultados.json', {f'PRB-{n:02}' for n in range(1, 9)}),
    ('mudancas', 'validar_fluxo_mudancas.py', 'mudancas/resultados.json', {f'MUD-{n:02}' for n in range(1, 31)})]


def conferir_relatorio(caminho, codigos, backend, inicio, versao, commit_esperado=None):
    if not caminho.is_file() or caminho.stat().st_mtime < inicio-1:
        raise ValueError('Relatório novo da execução ausente.')
    r = json.loads(caminho.read_text(encoding='utf-8'))
    if not isinstance(r.get('commit'), str) or not re.fullmatch('[0-9a-f]{40}', r['commit']):
        raise ValueError('Revisão Git válida ausente no relatório.')
    if commit_esperado is not None and r['commit'] != commit_esperado:
        raise ValueError('Revisão Git diferente da execução atual.')
    resultados = r.get('resultados', [])
    if (r.get('status') != 'aprovado' or r.get('versao') != versao or
            len(resultados) != len(codigos) or {x.get('codigo') for x in resultados} != codigos or
            any(x.get('resultado') != 'aprovado' for x in resultados)):
        raise ValueError('O relatório não confirma todos os cenários da revisão atual.')
    ambiente = r.get('ambiente', {})
    if ambiente.get('backend') != backend or not ambiente.get('recuperacao_verificada'):
        raise ValueError('Backend ou recuperação não comprovados.')
    if backend == 'postgresql' and (ambiente.get('bancos_temporarios_criados') != 2 or
            ambiente.get('bancos_temporarios_removidos') != 2):
        raise ValueError('A limpeza dos bancos temporários não foi confirmada.')
    if 'MUD-18' in codigos and r.get('execucao_revisoes') != dict(
            inicio=True, acoes=True, encerramento=True, comparacao=True):
        raise ValueError('As quatro melhorias de execução e revisões não foram confirmadas.')
    if 'MUD-22' in codigos and r.get('consulta_relatos') != dict(
            relatos=True, retomada=True, contexto=True, janela=True):
        raise ValueError('As quatro melhorias de relatos e consulta não foram confirmadas.')
    if 'MUD-26' in codigos:
        flags = r.get('orientacao_consulta')
        if (not isinstance(flags, dict) or set(flags) != {'conflito','diagnostico','diferencas','aceite'}
                or not all(type(v) is bool and v for v in flags.values())):
            raise ValueError('As quatro melhorias de orientação e consulta não foram confirmadas.')
    if 'MUD-30' in codigos:
        flags = r.get('navegacao_planejamento')
        if (not isinstance(flags, dict) or set(flags) != {'transferencia','retomada','janela','rascunho'}
                or not all(type(v) is bool and v for v in flags.values())):
            raise ValueError('As quatro melhorias de navegação e planejamento não foram confirmadas.')
    return r


def revisao_execucao():
    commit = os.environ.get('NEXALTRI_VALIDACAO_COMMIT')
    if not commit:
        try:
            commit = subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True,
                stderr=subprocess.DEVNULL).strip()
        except (OSError, subprocess.CalledProcessError) as erro:
            raise ValueError('Revisão Git da execução indisponível.') from erro
    if not re.fullmatch('[0-9a-f]{40}', commit):
        raise ValueError('Revisão Git da execução inválida.')
    return commit


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--postgresql', action='store_true')
    args = parser.parse_args()
    backend = 'postgresql' if args.postgresql else 'sqlite'
    saida = ROOT/'artifacts'/('homologacao-postgresql' if args.postgresql else 'homologacao-funcional')
    saida.mkdir(parents=True, exist_ok=True)
    versao = (ROOT/'VERSION').read_text().strip()
    resumo = {'status': 'falhou', 'backend': backend, 'versao': versao, 'roteiros': [], 'total_cenarios': 0,
        'executado_em': datetime.now(ZoneInfo('America/Sao_Paulo')).isoformat()}
    try:
        commit_esperado = revisao_execucao()
        commits = set()
        for nome, script, arquivo, codigos in ROTEIROS:
            inicio = time.time()
            r = subprocess.run([sys.executable, str(ROOT/'scripts'/script), *(['--postgresql'] if args.postgresql else [])], cwd=ROOT)
            if r.returncode:
                raise RuntimeError(f'O roteiro {nome} falhou (código {r.returncode}).')
            relatorio = conferir_relatorio(saida/arquivo, codigos, backend, inicio, versao, commit_esperado)
            commits.add(relatorio.get('commit'))
            resumo['roteiros'].append({'nome': nome, 'relatorio': arquivo, 'status': 'aprovado', 'cenarios': len(codigos)})
            resumo['total_cenarios'] += len(codigos)
        if len(commits) != 1:
            raise ValueError('Os roteiros registraram revisões diferentes.')
        resumo['commit'] = commits.pop()
        resumo['status'] = 'aprovado'
    finally:
        (saida/'resumo.json').write_text(json.dumps(resumo, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print('PASS: 59 cenários no Chromium: 21 de atendimento/inventário, 8 de PRBs e 30 de mudanças; origens e cópias temporárias independentes.', flush=True)


if __name__ == '__main__':
    main()
