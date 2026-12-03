PLANEJAMENTO = 'planejamento'
APROVACAO = 'aprovacao'
APROVADA = 'aprovada'
REPROVADA = 'reprovada'
EXECUCAO = 'execucao'
VALIDACAO = 'validacao'
REVERSAO = 'reversao'
CONCLUIDA = 'concluida'
REVERTIDA = 'revertida'
FALHOU = 'falhou'
CANCELADA = 'cancelada'
ESTADOS = [(PLANEJAMENTO, 'Em planejamento'), (APROVACAO, 'Em aprovação'),
    (APROVADA, 'Aprovada'), (REPROVADA, 'Reprovada'), (EXECUCAO, 'Em execução'),
    (VALIDACAO, 'Em validação'), (REVERSAO, 'Em reversão'), (CONCLUIDA, 'Concluída'),
    (REVERTIDA, 'Revertida'), (FALHOU, 'Falhou'), (CANCELADA, 'Cancelada')]
FINAIS = (CONCLUIDA, REVERTIDA, FALHOU, CANCELADA)
PENDENTES = tuple(e for e, _ in ESTADOS if e not in FINAIS)
EM_EXECUCAO = (EXECUCAO, VALIDACAO, REVERSAO)
ANTES_EXECUCAO = (PLANEJAMENTO, APROVACAO, APROVADA, REPROVADA)
RISCOS = [('baixo', 'Baixo'), ('medio', 'Médio'), ('alto', 'Alto'), ('critico', 'Crítico')]
