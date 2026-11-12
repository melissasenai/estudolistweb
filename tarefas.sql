Script para inserir tarefas no seu banco de dados:
INSERT INTO tarefa (nomeTarefa, descricao, categoria,
                   dataPrazo, prioridade, status)
VALUES
('Trabalho de História',
'Capítulo 4 e resumo de 2 páginas',
'Escola', '2026-12-10', 'ALTA', 'Pendente'),
('Trabalho de Inglês', 'Podcast', 'Escola', '2026-11-16', 'ALTA', 'Pendente'),
('Prova PSS', 'Ir para Ponta Grossa', 'Vestibular', '2026-11-29', 'MEDIA', 'Pendente'),
('Apresentação de canto', 'Apresentação das músicas de coral', 'Música', '2026-11-13', 'BAIXA', 'Pendente');
 
SELECT * FROM tarefa;