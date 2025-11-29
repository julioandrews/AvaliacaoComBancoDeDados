import random
from django.core.management.base import BaseCommand
from django.utils import timezone
from myapp.models import *

class Command(BaseCommand):
    help = 'Popula o banco de dados com dados de teste'

    def handle(self, *args, **options):
        self.stdout.write('🎯 Iniciando população do banco de dados...')
        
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

    def limpar_dados(self):
        self.stdout.write('🧹 Limpando dados existentes...')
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

    def criar_professores(self):
        self.stdout.write('👨‍🏫 Criando professores...')
        professores_data = [
            {'cpf': '11111111111', 'nome': 'Carlos Silva', 'data_nasc': '1980-05-15', 'salario': 5000, 'idade': 43},
            {'cpf': '22222222222', 'nome': 'Ana Santos', 'data_nasc': '1975-08-22', 'salario': 5500, 'idade': 48},
            {'cpf': '33333333333', 'nome': 'Pedro Oliveira', 'data_nasc': '1982-12-10', 'salario': 4800, 'idade': 41},
        ]
        
        self.professores = []
        for prof_data in professores_data:
            professor = Professor.objects.create(**prof_data)
            self.professores.append(professor)
            self.stdout.write(f'   ✅ Professor: {professor.nome}')

    def criar_alunos(self):
        self.stdout.write('👨‍🎓 Criando alunos...')
        alunos_data = [
            {'cpf': '44444444444', 'nome': 'João Pereira', 'turma': 'A101', 'semestre': 3},
            {'cpf': '55555555555', 'nome': 'Maria Costa', 'turma': 'A102', 'semestre': 4},
            {'cpf': '66666666666', 'nome': 'Lucas Rodrigues', 'turma': 'A103', 'semestre': 2},
        ]
        
        self.alunos = []
        for aluno_data in alunos_data:
            aluno = Aluno.objects.create(**aluno_data)
            self.alunos.append(aluno)
            self.stdout.write(f'   ✅ Aluno: {aluno.nome}')

    def criar_disciplinas(self):
        self.stdout.write('📚 Criando disciplinas...')
        disciplinas_data = [
            {'nome': 'Programação Python', 'descricao': 'Introdução à programação com Python'},
            {'nome': 'Banco de Dados', 'descricao': 'Fundamentos de bancos de dados relacionais'},
            {'nome': 'Desenvolvimento Web', 'descricao': 'Desenvolvimento de aplicações web modernas'},
        ]
        
        self.disciplinas = []
        for i, disc_data in enumerate(disciplinas_data):
            disciplina = Disciplina.objects.create(
                nome=disc_data['nome'],
                descricao=disc_data['descricao'],
                professor=self.professores[i]
            )
            self.disciplinas.append(disciplina)
            self.stdout.write(f'   ✅ Disciplina: {disciplina.nome} - Prof: {disciplina.professor.nome}')

    def criar_matriculas(self):
        self.stdout.write('🎯 Criando matrículas...')
        # Matrículas únicas: A1: D1,D2 | A2: D1,D3 | A3: D2,D3
        matriculas = [
            (self.alunos[0], [self.disciplinas[0], self.disciplinas[1]]),  # João: ProgPython, BancoDados
            (self.alunos[1], [self.disciplinas[0], self.disciplinas[2]]),  # Maria: ProgPython, DevWeb
            (self.alunos[2], [self.disciplinas[1], self.disciplinas[2]]),  # Lucas: BancoDados, DevWeb
        ]
        
        for aluno, disciplinas in matriculas:
            for disciplina in disciplinas:
                AlunoCursaDisciplina.objects.create(aluno=aluno, disciplina=disciplina)
                self.stdout.write(f'   ✅ {aluno.nome} matriculado em {disciplina.nome}')

    def criar_questoes(self):
        self.stdout.write('❓ Criando questões...')
        
        # Questões objetivas
        questoes_objetivas = [
            {
                'pergunta': 'Qual é o resultado de 2 + 2 * 3?',
                'resposta_certa': 'C',
                'opcoes': {
                    'A': '8',
                    'B': '10', 
                    'C': '12',
                    'D': '6'
                }
            },
            {
                'pergunta': 'Qual função em Python é usada para imprimir na tela?',
                'resposta_certa': 'A',
                'opcoes': {
                    'A': 'print()',
                    'B': 'echo()',
                    'C': 'printf()',
                    'D': 'output()'
                }
            },
            {
                'pergunta': 'O que significa SQL?',
                'resposta_certa': 'B',
                'opcoes': {
                    'A': 'Simple Question Language',
                    'B': 'Structured Query Language',
                    'C': 'System Query Logic',
                    'D': 'Standard Question Line'
                }
            },
            {
                'pergunta': 'Qual tag HTML é usada para criar um link?',
                'resposta_certa': 'C',
                'opcoes': {
                    'A': '<link>',
                    'B': '<a-link>',
                    'C': '<a>',
                    'D': '<href>'
                }
            },
            {
                'pergunta': 'Em Python, como se declara uma lista?',
                'resposta_certa': 'A',
                'opcoes': {
                    'A': 'colchetes []',
                    'B': 'parênteses ()',
                    'C': 'chaves {}',
                    'D': 'aspas ""'
                }
            },
            {
                'pergunta': 'Qual comando SQL é usado para selecionar dados?',
                'resposta_certa': 'B',
                'opcoes': {
                    'A': 'GET',
                    'B': 'SELECT',
                    'C': 'FIND',
                    'D': 'QUERY'
                }
            }
        ]
        
        # Questões descritivas
        questoes_descritivas = [
            'Explique o conceito de orientação a objetos e dê um exemplo em Python.',
            'Descreva as diferenças entre chaves primárias e estrangeiras em bancos de dados.',
            'Explique como o protocolo HTTP funciona no desenvolvimento web.',
            'Descreva as vantagens de usar funções em programação.',
            'Explique o que são migrations em Django e por que são importantes.',
            'Descreva as diferenças entre GET e POST em requisições HTTP.'
        ]
        
        self.questoes = []
        
        # Criar questões objetivas
        for i, questao_data in enumerate(questoes_objetivas):
            questao = Questao.objects.create(
                tipo='OBJETIVA',
                pergunta=questao_data['pergunta'],
                resposta_certa=questao_data['resposta_certa']
            )
            
            # Criar opções
            for letra, texto in questao_data['opcoes'].items():
                Opcao.objects.create(
                    questao=questao,
                    letra=letra,
                    opcao_texto=texto
                )
            
            self.questoes.append(questao)
            self.stdout.write(f'   ✅ Questão Objetiva: {questao.pergunta[:50]}...')
        
        # Criar questões descritivas
        for i, pergunta in enumerate(questoes_descritivas):
            questao = Questao.objects.create(
                tipo='DESCRITIVA',
                pergunta=pergunta,
                resposta_esperada=f'Resposta esperada para: {pergunta[:50]}...'
            )
            self.questoes.append(questao)
            self.stdout.write(f'   ✅ Questão Descritiva: {pergunta[:50]}...')

    def criar_avaliacoes(self):
        self.stdout.write('📋 Criando avaliações...')
        
        # 3 avaliações por disciplina
        avaliacoes_data = []
        for disciplina in self.disciplinas:
            for i in range(3):
                avaliacoes_data.append({
                    'descricao': f'{disciplina.nome} - Avaliação {i+1}',
                    'disciplina': disciplina,
                    'professor': disciplina.professor,
                    'data': timezone.now().date(),
                    'horario': '14:00:00',
                    'valor_total': 100
                })
        
        self.avaliacoes = []
        for aval_data in avaliacoes_data:
            avaliacao = Avaliacao.objects.create(**aval_data)
            self.avaliacoes.append(avaliacao)
            
            # Adicionar 2 questões por avaliação (1 objetiva + 1 descritiva)
            questoes_para_avaliacao = random.sample(self.questoes, 2)
            for i, questao in enumerate(questoes_para_avaliacao):
                QuestaoUsada.objects.create(
                    avaliacao=avaliacao,
                    questao=questao,
                    valor=50  # 50 pontos cada questão (total 100)
                )
            
            self.stdout.write(f'   ✅ Avaliação: {avaliacao.descricao}')

    def criar_provas_e_respostas(self):
        self.stdout.write('📝 Criando provas e respostas...')
        
        for aluno in self.alunos:
            # Pegar disciplinas do aluno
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
                        corrigida=False
                    )
                    
                    # Gerar desempenho aleatório: gabarita, média, abaixo
                    desempenho = random.choice(['gabarita', 'media', 'abaixo'])
                    
                    # Criar respostas para cada questão da avaliação
                    questoes_avaliacao = QuestaoUsada.objects.filter(avaliacao=avaliacao)
                    nota_total = 0
                    
                    for questao_usada in questoes_avaliacao:
                        questao = questao_usada.questao
                        nota_questao = 0
                        resposta_texto = ""
                        
                        if questao.tipo == 'OBJETIVA':
                            # Gerar resposta baseada no desempenho
                            if desempenho == 'gabarita':
                                resposta_texto = questao.resposta_certa
                                nota_questao = questao_usada.valor
                            elif desempenho == 'media':
                                # 50% de chance de acertar
                                if random.choice([True, False]):
                                    resposta_texto = questao.resposta_certa
                                    nota_questao = questao_usada.valor
                                else:
                                    opcoes_erradas = [letra for letra in ['A','B','C','D'] if letra != questao.resposta_certa]
                                    resposta_texto = random.choice(opcoes_erradas)
                                    nota_questao = 0
                            else:  # abaixo
                                opcoes_erradas = [letra for letra in ['A','B','C','D'] if letra != questao.resposta_certa]
                                resposta_texto = random.choice(opcoes_erradas)
                                nota_questao = 0
                        
                        else:  # DESCRITIVA
                            resposta_texto = f"Resposta do {aluno.nome} para: {questao.pergunta[:50]}..."
                            
                            if desempenho == 'gabarita':
                                nota_questao = questao_usada.valor * 0.9  # 90% da nota
                            elif desempenho == 'media':
                                nota_questao = questao_usada.valor * 0.6  # 60% da nota
                            else:  # abaixo
                                nota_questao = questao_usada.valor * 0.3  # 30% da nota
                        
                        # Criar resposta
                        RespostaDada.objects.create(
                            aluno=aluno,
                            avaliacao=avaliacao,
                            questao=questao,
                            resposta=resposta_texto,
                            nota_questao=nota_questao
                        )
                        
                        nota_total += nota_questao
                    
                    # Atualizar nota final da prova
                    prova.nota_final = round(nota_total, 2)
                    prova.corrigida = True  # Já criamos com notas, então está corrigida
                    prova.save()
                    
                    self.stdout.write(f'   ✅ Prova: {aluno.nome} - {avaliacao.descricao} - Nota: {prova.nota_final} ({desempenho})')