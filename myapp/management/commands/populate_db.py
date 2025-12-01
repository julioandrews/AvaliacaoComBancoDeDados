import random
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from django.db.models import Avg
from myapp.models import *

class Command(BaseCommand):
    help = 'Popula o banco de dados com dados de teste completos'

    def handle(self, *args, **options):
        self.stdout.write('🎯 Iniciando população do banco de dados completo...')
        
        # Limpar dados existentes
        self.limpar_dados()
        
        # Criar dados
        self.criar_professores()
        self.criar_alunos()
        self.criar_disciplinas()
        self.criar_matriculas()
        self.criar_questoes()
        self.criar_avaliacoes()
        self.criar_provas_e_respostas()
        
        self.stdout.write('✅ Banco de dados populado com sucesso!')
        self.mostrar_resumo()

    def limpar_dados(self):
        self.stdout.write('🧹 Limpando dados existentes...')
        # Ordem reversa para evitar problemas de FK
        ProvaFeita.objects.all().delete()
        RespostaDada.objects.all().delete()
        QuestaoUsada.objects.all().delete()
        Avaliacao.objects.all().delete()
        Questao.objects.all().delete()
        Opcao.objects.all().delete()
        AlunoCursaDisciplina.objects.all().delete()
        Disciplina.objects.all().delete()
        Aluno.objects.all().delete()
        Professor.objects.all().delete()
        self.stdout.write('   ✅ Dados limpos')

    def criar_professores(self):
        self.stdout.write('👨‍🏫 Criando 5 professores...')
        professores_data = [
            {'cpf': '11111111111', 'nome': 'Carlos Silva', 'data_nasc': '1980-05-15', 'salario': 7000, 'idade': 43},
            {'cpf': '22222222222', 'nome': 'Ana Santos', 'data_nasc': '1975-08-22', 'salario': 7500, 'idade': 48},
            {'cpf': '33333333333', 'nome': 'Pedro Oliveira', 'data_nasc': '1982-12-10', 'salario': 6800, 'idade': 41},
            {'cpf': '44444444444', 'nome': 'Mariana Costa', 'data_nasc': '1978-03-30', 'salario': 7200, 'idade': 46},
            {'cpf': '55555555555', 'nome': 'Ricardo Almeida', 'data_nasc': '1985-07-18', 'salario': 6500, 'idade': 39},
        ]
        
        self.professores = []
        for prof_data in professores_data:
            professor = Professor.objects.create(**prof_data)
            self.professores.append(professor)
            self.stdout.write(f'   ✅ Professor: {professor.nome}')
    
    def criar_alunos(self):
        self.stdout.write('👨‍🎓 Criando 10 alunos...')
        alunos_data = [
            {'cpf': '66666666666', 'nome': 'João Pereira', 'turma': 'A101', 'semestre': 3},
            {'cpf': '77777777777', 'nome': 'Maria Rodrigues', 'turma': 'A101', 'semestre': 4},
            {'cpf': '88888888888', 'nome': 'Lucas Fernandes', 'turma': 'A102', 'semestre': 2},
            {'cpf': '99999999999', 'nome': 'Ana Clara Lima', 'turma': 'A102', 'semestre': 5},
            {'cpf': '10101010101', 'nome': 'Bruno Santos', 'turma': 'B201', 'semestre': 3},
            {'cpf': '20202020202', 'nome': 'Carla Oliveira', 'turma': 'B201', 'semestre': 4},
            {'cpf': '30303030303', 'nome': 'Daniel Souza', 'turma': 'B202', 'semestre': 2},
            {'cpf': '40404040404', 'nome': 'Eduarda Martins', 'turma': 'B202', 'semestre': 5},
            {'cpf': '50505050505', 'nome': 'Felipe Costa', 'turma': 'C301', 'semestre': 3},
            {'cpf': '60606060606', 'nome': 'Gabriela Silva', 'turma': 'C301', 'semestre': 4},
        ]
        
        self.alunos = []
        for aluno_data in alunos_data:
            aluno = Aluno.objects.create(**aluno_data)
            self.alunos.append(aluno)
            self.stdout.write(f'   ✅ Aluno: {aluno.nome} ({aluno.turma})')
    
    def criar_disciplinas(self):
        self.stdout.write('📚 Criando 10 disciplinas...')
        disciplinas_data = [
            {'nome': 'Programação Python', 'descricao': 'Introdução à programação com Python'},
            {'nome': 'Banco de Dados', 'descricao': 'Fundamentos de bancos de dados relacionais'},
            {'nome': 'Desenvolvimento Web', 'descricao': 'Desenvolvimento de aplicações web modernas'},
            {'nome': 'Estruturas de Dados', 'descricao': 'Algoritmos e estruturas de dados fundamentais'},
            {'nome': 'Inteligência Artificial', 'descricao': 'Introdução à IA e machine learning'},
            {'nome': 'Redes de Computadores', 'descricao': 'Fundamentos de redes e protocolos'},
            {'nome': 'Engenharia de Software', 'descricao': 'Metodologias e práticas de desenvolvimento'},
            {'nome': 'Sistemas Operacionais', 'descricao': 'Funcionamento de sistemas operacionais'},
            {'nome': 'Segurança da Informação', 'descricao': 'Princípios de segurança digital'},
            {'nome': 'Computação em Nuvem', 'descricao': 'Conceitos e aplicações de cloud computing'},
        ]
        
        # Distribuir 2 disciplinas por professor
        self.disciplinas = []
        for i, disc_data in enumerate(disciplinas_data):
            professor_idx = i // 2  # 0,0,1,1,2,2,3,3,4,4
            disciplina = Disciplina.objects.create(
                nome=disc_data['nome'],
                descricao=disc_data['descricao'],
                professor=self.professores[professor_idx]
            )
            self.disciplinas.append(disciplina)
            self.stdout.write(f'   ✅ Disciplina: {disciplina.nome} - Prof: {disciplina.professor.nome}')
    
    def criar_matriculas(self):
        self.stdout.write('🎯 Criando matrículas (5 disciplinas por aluno)...')
        
        total_matriculas = 0
        for aluno in self.alunos:
            # Selecionar 5 disciplinas aleatórias
            disciplinas_aleatorias = random.sample(self.disciplinas, 5)
            
            for disciplina in disciplinas_aleatorias:
                AlunoCursaDisciplina.objects.create(aluno=aluno, disciplina=disciplina)
                total_matriculas += 1
            
            self.stdout.write(f'   ✅ {aluno.nome} matriculado em {len(disciplinas_aleatorias)} disciplinas')
        
        self.stdout.write(f'   📊 Total de matrículas: {total_matriculas}')
    
    def criar_questoes(self):
        self.stdout.write('❓ Criando 30 questões (20 objetivas + 10 descritivas)...')
        
        # Questões objetivas
        questoes_objetivas = [
            {'pergunta': 'Qual é o resultado de 2 + 2 * 3?', 'certa': 'C', 'opcoes': {'A': '8', 'B': '10', 'C': '12', 'D': '6'}},
            {'pergunta': 'Qual função em Python é usada para imprimir?', 'certa': 'A', 'opcoes': {'A': 'print()', 'B': 'echo()', 'C': 'printf()', 'D': 'output()'}},
            {'pergunta': 'O que significa SQL?', 'certa': 'B', 'opcoes': {'A': 'Simple Question', 'B': 'Structured Query', 'C': 'System Query', 'D': 'Standard Question'}},
            {'pergunta': 'Qual tag HTML cria um link?', 'certa': 'C', 'opcoes': {'A': '<link>', 'B': '<a-link>', 'C': '<a>', 'D': '<href>'}},
            {'pergunta': 'Em Python, como declara lista?', 'certa': 'A', 'opcoes': {'A': 'colchetes []', 'B': 'parênteses ()', 'C': 'chaves {}', 'D': 'aspas ""'}},
            {'pergunta': 'Comando SQL para selecionar?', 'certa': 'B', 'opcoes': {'A': 'GET', 'B': 'SELECT', 'C': 'FIND', 'D': 'QUERY'}},
            {'pergunta': 'Protocolo padrão web?', 'certa': 'C', 'opcoes': {'A': 'FTP', 'B': 'SMTP', 'C': 'HTTP', 'D': 'TCP'}},
            {'pergunta': 'O que é uma variável?', 'certa': 'D', 'opcoes': {'A': 'Função', 'B': 'Classe', 'C': 'Método', 'D': 'Container dados'}},
            {'pergunta': 'Linguagem de estilização?', 'certa': 'B', 'opcoes': {'A': 'HTML', 'B': 'CSS', 'C': 'JavaScript', 'D': 'Python'}},
            {'pergunta': 'Estrutura FIFO?', 'certa': 'A', 'opcoes': {'A': 'Fila', 'B': 'Pilha', 'C': 'Lista', 'D': 'Árvore'}},
            {'pergunta': 'Melhor caso busca binária?', 'certa': 'A', 'opcoes': {'A': 'O(1)', 'B': 'O(log n)', 'C': 'O(n)', 'D': 'O(n²)'}},
            {'pergunta': 'O que é TCP/IP?', 'certa': 'C', 'opcoes': {'A': 'Linguagem', 'B': 'Sistema', 'C': 'Protocolo', 'D': 'Algoritmo'}},
            {'pergunta': 'Função ordenar Python?', 'certa': 'B', 'opcoes': {'A': 'order()', 'B': 'sorted()', 'C': 'sort()', 'D': 'arrange()'}},
            {'pergunta': 'Banco de dados não relacional?', 'certa': 'D', 'opcoes': {'A': 'MySQL', 'B': 'PostgreSQL', 'C': 'Oracle', 'D': 'MongoDB'}},
            {'pergunta': 'HTTP seguro?', 'certa': 'B', 'opcoes': {'A': 'HTTP', 'B': 'HTTPS', 'C': 'HTTP2', 'D': 'HTTP3'}},
            {'pergunta': 'Pilha em Python?', 'certa': 'C', 'opcoes': {'A': 'queue.Queue', 'B': 'collections.deque', 'C': 'list', 'D': 'tuple'}},
            {'pergunta': 'GET vs POST?', 'certa': 'A', 'opcoes': {'A': 'GET visível, POST não', 'B': 'POST rápido, GET lento', 'C': 'GET seguro, POST não', 'D': 'igual'}},
            {'pergunta': 'O que é DNS?', 'certa': 'B', 'opcoes': {'A': 'Protocolo', 'B': 'Sistema nomes', 'C': 'Linguagem', 'D': 'Banco dados'}},
            {'pergunta': 'Python é...?', 'certa': 'C', 'opcoes': {'A': 'Compilada', 'B': 'Binária', 'C': 'Interpretada', 'D': 'Assembly'}},
            {'pergunta': 'Chave primária?', 'certa': 'D', 'opcoes': {'A': 'FK', 'B': 'Índice', 'C': 'Restrição', 'D': 'Identificador único'}},
        ]
        
        # Questões descritivas
        questoes_descritivas = [
            'Explique o conceito de orientação a objetos e dê um exemplo em Python.',
            'Descreva as diferenças entre chaves primárias e estrangeiras em bancos de dados.',
            'Explique como o protocolo HTTP funciona no desenvolvimento web.',
            'Descreva as vantagens de usar funções em programação.',
            'Explique o que são migrations em Django e por que são importantes.',
            'Descreva as diferenças entre GET e POST em requisições HTTP.',
            'Explique o conceito de herança em programação orientada a objetos.',
            'Descreva como funcionam as transações em bancos de dados.',
            'Explique a diferença entre lista e tupla em Python.',
            'Descreva os princípios SOLID da programação orientada a objetos.',
        ]
        
        self.questoes = []
        
        # Criar questões objetivas
        for i, questao_data in enumerate(questoes_objetivas):
            questao = Questao.objects.create(
                tipo='OBJETIVA',
                pergunta=questao_data['pergunta'],
                resposta_certa=questao_data['certa']
            )
            
            # Criar opções
            for letra, texto in questao_data['opcoes'].items():
                Opcao.objects.create(
                    questao=questao,
                    letra=letra,
                    opcao_texto=texto
                )
            
            self.questoes.append(questao)
        
        # Criar questões descritivas
        for i, pergunta in enumerate(questoes_descritivas):
            questao = Questao.objects.create(
                tipo='DESCRITIVA',
                pergunta=pergunta,
                resposta_esperada=f'Resposta modelo para: {pergunta[:50]}...'
            )
            self.questoes.append(questao)
        
        self.stdout.write(f'   ✅ {len(self.questoes)} questões criadas ({len(questoes_objetivas)} objetivas, {len(questoes_descritivas)} descritivas)')
    
    def criar_avaliacoes(self):
        self.stdout.write('📋 Criando avaliações (4 por disciplina)...')
        
        self.avaliacoes = []
        
        for disciplina in self.disciplinas:
            for i in range(4):  # 4 avaliações por disciplina
                data_avaliacao = timezone.now().date() - timedelta(days=random.randint(0, 90))
                
                avaliacao = Avaliacao.objects.create(
                    descricao=f'{disciplina.nome} - Avaliação {i+1} ({data_avaliacao})',
                    disciplina=disciplina,
                    professor=disciplina.professor,
                    data=data_avaliacao,
                    horario='14:00:00',
                    valor_total=100
                )
                
                # Adicionar 5 questões por avaliação (3 objetivas + 2 descritivas)
                questoes_objetivas = [q for q in self.questoes if q.tipo == 'OBJETIVA']
                questoes_descritivas = [q for q in self.questoes if q.tipo == 'DESCRITIVA']
                
                questoes_selecionadas = random.sample(questoes_objetivas, 3) + random.sample(questoes_descritivas, 2)
                
                valores = [20, 20, 20, 20, 20]  # 5 questões de 20 pontos cada
                
                for questao, valor in zip(questoes_selecionadas, valores):
                    QuestaoUsada.objects.create(
                        avaliacao=avaliacao,
                        questao=questao,
                        valor=valor
                    )
                
                self.avaliacoes.append(avaliacao)
                self.stdout.write(f'   ✅ {avaliacao.descricao}')
        
        self.stdout.write(f'   📊 Total de avaliações: {len(self.avaliacoes)}')
    
    def criar_provas_e_respostas(self):
        self.stdout.write('📝 Criando provas e respostas...')
        
        total_provas = 0
        total_respostas = 0
        
        for aluno in self.alunos:
            # Disciplinas do aluno
            disciplinas_aluno = AlunoCursaDisciplina.objects.filter(aluno=aluno)
            
            for matricula in disciplinas_aluno:
                disciplina = matricula.disciplina
                avaliacoes_disciplina = Avaliacao.objects.filter(disciplina=disciplina)
                
                for avaliacao in avaliacoes_disciplina:
                    # Criar prova
                    prova = ProvaFeita.objects.create(
                        aluno=aluno,
                        avaliacao=avaliacao,
                        nota_final=0,
                        corrigida=True  # Já cria corrigida
                    )
                    
                    # Determinar perfil de desempenho do aluno
                    # 20% excelente, 40% bom, 30% médio, 10% ruim
                    perfil = random.choices(
                        ['excelente', 'bom', 'medio', 'ruim'],
                        weights=[0.2, 0.4, 0.3, 0.1]
                    )[0]
                    
                    # Criar respostas
                    questoes_avaliacao = QuestaoUsada.objects.filter(avaliacao=avaliacao)
                    nota_total = 0
                    
                    for questao_usada in questoes_avaliacao:
                        questao = questao_usada.questao
                        resposta_texto = ""
                        nota_questao = 0
                        
                        if questao.tipo == 'OBJETIVA':
                            # Baseado no perfil
                            if perfil == 'excelente':
                                # 90% chance de acertar
                                if random.random() < 0.9:
                                    resposta_texto = questao.resposta_certa
                                    nota_questao = questao_usada.valor
                                else:
                                    opcoes_erradas = [l for l in ['A','B','C','D'] if l != questao.resposta_certa]
                                    resposta_texto = random.choice(opcoes_erradas)
                                    nota_questao = 0
                            
                            elif perfil == 'bom':
                                # 75% chance de acertar
                                if random.random() < 0.75:
                                    resposta_texto = questao.resposta_certa
                                    nota_questao = questao_usada.valor
                                else:
                                    opcoes_erradas = [l for l in ['A','B','C','D'] if l != questao.resposta_certa]
                                    resposta_texto = random.choice(opcoes_erradas)
                                    nota_questao = 0
                            
                            elif perfil == 'medio':
                                # 50% chance de acertar
                                if random.random() < 0.5:
                                    resposta_texto = questao.resposta_certa
                                    nota_questao = questao_usada.valor
                                else:
                                    opcoes_erradas = [l for l in ['A','B','C','D'] if l != questao.resposta_certa]
                                    resposta_texto = random.choice(opcoes_erradas)
                                    nota_questao = 0
                            
                            else:  # ruim
                                # 25% chance de acertar
                                if random.random() < 0.25:
                                    resposta_texto = questao.resposta_certa
                                    nota_questao = questao_usada.valor
                                else:
                                    opcoes_erradas = [l for l in ['A','B','C','D'] if l != questao.resposta_certa]
                                    resposta_texto = random.choice(opcoes_erradas)
                                    nota_questao = 0
                        
                        else:  # DESCRITIVA
                            resposta_texto = f"Resposta do aluno {aluno.nome} para questão sobre: {questao.pergunta[:50]}..."
                            
                            # Nota baseada no perfil com variação
                            if perfil == 'excelente':
                                nota_questao = questao_usada.valor * random.uniform(0.8, 1.0)  # 80-100%
                            elif perfil == 'bom':
                                nota_questao = questao_usada.valor * random.uniform(0.6, 0.8)  # 60-80%
                            elif perfil == 'medio':
                                nota_questao = questao_usada.valor * random.uniform(0.4, 0.6)  # 40-60%
                            else:  # ruim
                                nota_questao = questao_usada.valor * random.uniform(0.2, 0.4)  # 20-40%
                        
                        # Criar resposta
                        RespostaDada.objects.create(
                            aluno=aluno,
                            avaliacao=avaliacao,
                            questao=questao,
                            resposta=resposta_texto,
                            nota_questao=round(nota_questao, 2)
                        )
                        
                        nota_total += nota_questao
                        total_respostas += 1
                    
                    # Atualizar nota final (em escala 0-100)
                    prova.nota_final = round(nota_total, 2)
                    prova.save()
                    
                    total_provas += 1
        
        self.stdout.write(f'   📊 Total de provas criadas: {total_provas}')
        self.stdout.write(f'   📊 Total de respostas criadas: {total_respostas}')
    
    def mostrar_resumo(self):
        self.stdout.write('\n📊 RESUMO DO BANCO DE DADOS:')
        self.stdout.write('=' * 50)
        self.stdout.write(f'Professores: {Professor.objects.count()}')
        self.stdout.write(f'Alunos: {Aluno.objects.count()}')
        self.stdout.write(f'Disciplinas: {Disciplina.objects.count()}')
        self.stdout.write(f'Matrículas: {AlunoCursaDisciplina.objects.count()}')
        self.stdout.write(f'Questões: {Questao.objects.count()}')
        self.stdout.write(f'Avaliações: {Avaliacao.objects.count()}')
        self.stdout.write(f'Provas realizadas: {ProvaFeita.objects.count()}')
        self.stdout.write(f'Respostas dadas: {RespostaDada.objects.count()}')
        
        # Estatísticas de desempenho
        provas = ProvaFeita.objects.all()
        if provas.exists():
            media = provas.aggregate(Avg('nota_final'))['nota_final__avg']
            self.stdout.write(f'Média geral: {round(media, 1)}/100')
            
            distribuicao = [
                provas.filter(nota_final__range=[0, 20]).count(),
                provas.filter(nota_final__range=[20, 40]).count(),
                provas.filter(nota_final__range=[40, 60]).count(),
                provas.filter(nota_final__range=[60, 80]).count(),
                provas.filter(nota_final__range=[80, 100]).count(),
            ]
            self.stdout.write(f'Distribuição: 0-20:{distribuicao[0]}, 20-40:{distribuicao[1]}, 40-60:{distribuicao[2]}, 60-80:{distribuicao[3]}, 80-100:{distribuicao[4]}')
        
        self.stdout.write('=' * 50)