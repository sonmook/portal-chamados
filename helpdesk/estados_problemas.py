"""Estados próprios de investigação; não participam do SLA de chamados."""
ABERTO = 'aberto'
INVESTIGACAO = 'investigacao'
TRATAMENTO = 'tratamento'
RESOLVIDO = 'resolvido'
ENCERRADO = 'encerrado'
CANCELADO = 'cancelado'
ESTADOS = [(ABERTO, 'Aberto'), (INVESTIGACAO, 'Em investigação'),
    (TRATAMENTO, 'Em tratamento'), (RESOLVIDO, 'Resolvido'),
    (ENCERRADO, 'Encerrado'), (CANCELADO, 'Cancelado')]
TERMINAIS = (ENCERRADO, CANCELADO)
PENDENTES = (ABERTO, INVESTIGACAO, TRATAMENTO, RESOLVIDO)
EM_TRABALHO = (ABERTO, INVESTIGACAO, TRATAMENTO)
