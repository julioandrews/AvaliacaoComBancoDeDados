from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.db.models import Avg, Count, Max, Min
from .models import *

from django.db.models import Count, Avg, Q, F, ExpressionWrapper, FloatField
from django.utils import timezone
from datetime import timedelta
import json
from django.http import JsonResponse

def home(request):
    # Estatísticas para a homepage
    total_alunos = Aluno.objects.count()
    total_professores = Professor.objects.count()
    total_disciplinas = Disciplina.objects.count()
    total_avaliacoes = Avaliacao.objects.count()

    return render(request, 'home.html', {
        'total_alunos': total_alunos,
        'total_professores': total_professores,
        'total_disciplinas': total_disciplinas,
        'total_avaliacoes': total_avaliacoes,
    })

# CADASTROS
def cadastrar_aluno(request):
    if request.method == 'POST':
        cpf = request.POST['cpf']
        nome = request.POST['nome']
        turma = request.POST['turma']
        semestre = request.POST['semestre']
        
        Aluno.objects.create(
            cpf=cpf, nome=nome, turma=turma, semestre=semestre
        )
        return redirect('lista_alunos')
    
    return render(request, 'cadastrar_aluno.html')

def cadastrar_professor(request):
    if request.method == 'POST':
        Professor.objects.create(
            cpf=request.POST['cpf'],
            nome=request.POST['nome'],
            data_nasc=request.POST['data_nasc'],
            salario=request.POST['salario'],
            idade=request.POST['idade']
        )
        return redirect('lista_professores')
    
    return render(request, 'cadastrar_professor.html')

def cadastrar_disciplina(request):
    if request.method == 'POST':
        Disciplina.objects.create(
            nome=request.POST['nome'],
            descricao=request.POST['descricao'],
            professor_id=request.POST['professor']
        )
        return redirect('lista_disciplinas')
    
    professores = Professor.objects.all()
    return render(request, 'cadastrar_disciplina.html', {'professores': professores})

def cadastrar_questao(request):
    if request.method == 'POST':
        tipo = request.POST['tipo']
        pergunta = request.POST['pergunta']

        # Criar a questão com TODOS os campos
        if tipo == 'OBJETIVA':
            questao = Questao.objects.create(
                tipo=tipo,
                pergunta=pergunta,
                resposta_certa=request.POST['resposta_certa'],  # SALVAR AQUI
                resposta_esperada=None  # Limpar campo não usado
            )
            
            # Cadastrar opções
            for letra in ['A', 'B', 'C', 'D']:
                opcao_texto = request.POST.get(f'opcao_{letra}')
                if opcao_texto:
                    Opcao.objects.create(
                        questao=questao,
                        letra=letra,
                        opcao_texto=opcao_texto
                    )
                    
        else:  # DESCRITIVA
            questao = Questao.objects.create(
                tipo=tipo,
                pergunta=pergunta,
                resposta_certa=None,  # Limpar campo não usado
                resposta_esperada=request.POST['resposta_esperada']  # SALVAR AQUI
            )

        return redirect('lista_questoes')

    return render(request, 'cadastrar_questao.html')

def cadastrar_avaliacao(request):
    if request.method == 'POST':
        avaliacao = Avaliacao.objects.create(
            descricao=request.POST['descricao'],
            data=request.POST['data'],
            horario=request.POST['horario'],
            valor_total=request.POST['valor_total'],
            professor_id=request.POST['professor'],
            disciplina_id=request.POST['disciplina']
        )
        
        # Adicionar questoes
        questao_ids = request.POST.getlist('questoes')
        for questao_id in questao_ids:
            valor = request.POST.get(f'valor_{questao_id}', 1)
            QuestaoUsada.objects.create(
                avaliacao=avaliacao,
                questao_id=questao_id,
                valor=valor
            )
        
        return redirect('lista_avaliacoes')
    
    professores = Professor.objects.all()
    disciplinas = Disciplina.objects.all()
    questoes = Questao.objects.all()
    return render(request, 'cadastrar_avaliacao.html', {
        'professores': professores,
        'disciplinas': disciplinas,
        'questoes': questoes
    })

# LISTAS
def lista_alunos(request):
    alunos = Aluno.objects.all()
    return render(request, 'lista_alunos.html', {'alunos': alunos})

def lista_professores(request):
    professores = Professor.objects.all()
    return render(request, 'lista_professores.html', {'professores': professores})

def lista_disciplinas(request):
    disciplinas = Disciplina.objects.all()
    return render(request, 'lista_disciplinas.html', {'disciplinas': disciplinas})

def lista_questoes(request):
    questoes = Questao.objects.all().prefetch_related('opcao_set')
    
    questoes_objetivas = [q for q in questoes if q.tipo == 'OBJETIVA']
    questoes_descritivas = [q for q in questoes if q.tipo == 'DESCRITIVA']
    
    return render(request, 'lista_questoes.html', {
        'questoes': questoes,
        'questoes_objetivas': questoes_objetivas,
        'questoes_descritivas': questoes_descritivas
    })

def lista_avaliacoes(request):
    avaliacoes = Avaliacao.objects.all()
    return render(request, 'lista_avaliacoes.html', {'avaliacoes': avaliacoes})

# REALIZAR AVALIAÇÃO - MELHORADA
def realizar_avaliacao(request, avaliacao_id):
    avaliacao = get_object_or_404(Avaliacao, pk=avaliacao_id)
    questoes_usadas = QuestaoUsada.objects.filter(avaliacao=avaliacao)
    
    if request.method == 'POST':
        aluno_cpf = request.POST['aluno_cpf']
        
        # Verificar se aluno existe
        try:
            aluno = Aluno.objects.get(cpf=aluno_cpf)
        except Aluno.DoesNotExist:
            return render(request, 'realizar_avaliacao.html', {
                'avaliacao': avaliacao,
                'questoes': questoes_usadas,
                'alunos': Aluno.objects.all(),
                'erro': 'Aluno não encontrado! Verifique o CPF.'
            })
        
        # Verificar se aluno já fez esta prova
        if ProvaFeita.objects.filter(aluno=aluno, avaliacao=avaliacao).exists():
            return render(request, 'realizar_avaliacao.html', {
                'avaliacao': avaliacao,
                'questoes': questoes_usadas,
                'alunos': Aluno.objects.all(),
                'erro': 'Aluno já realizou esta avaliação'
            })
        
        # Criar prova com nota 0 inicialmente (será calculada depois)
        prova_feita = ProvaFeita.objects.create(
            aluno=aluno, avaliacao=avaliacao, nota_final=0
        )
        
        # Processar respostas
        for questao_usada in questoes_usadas:
            resposta = request.POST.get(f'resposta_{questao_usada.questao.cod}')
            if resposta:
                # Para questoes objetivas, a nota será calculada depois
                # Para questoes descritivas, nota inicial é 0 (professor corrige depois)
                nota = 0
                if questao_usada.questao.tipo == 'OBJETIVA':
                    # Apenas armazenamos a resposta, a correção será automática
                    nota = 0  # Será calculada na correção
                
                RespostaDada.objects.create(
                    aluno=aluno,
                    avaliacao=avaliacao,
                    questao=questao_usada.questao,
                    resposta=resposta,
                    nota_questao=nota
                )
        
        return redirect('corrigir_prova', prova_id=prova_feita.pk)
    
    return render(request, 'realizar_avaliacao.html', {
        'avaliacao': avaliacao,
        'questoes': questoes_usadas,
        'alunos': Aluno.objects.all()
    })

# NOVA FUNCIONALIDADE: CORRIGIR PROVA
def corrigir_prova(request, prova_id):
    prova = get_object_or_404(ProvaFeita, pk=prova_id)
    respostas = RespostaDada.objects.filter(aluno=prova.aluno, avaliacao=prova.avaliacao)
    questões_usadas = QuestaoUsada.objects.filter(avaliacao=prova.avaliacao)

    if request.method == 'POST':
        nota_total = 0
        valor_total_avaliacao = prova.avaliacao.valor_total

        for questao_usada in questões_usadas:
            resposta = respostas.filter(questao=questao_usada.questao).first()
            if resposta:
                if questao_usada.questao.tipo == 'OBJETIVA':
                    if resposta.resposta and questao_usada.questao.resposta_certa:
                        if resposta.resposta.upper() == questao_usada.questao.resposta_certa.upper():
                            nota_questao = questao_usada.valor
                        else:
                            nota_questao = 0
                    else:
                        nota_questao = 0
                else:
                    nota_input = float(request.POST.get(f'nota_{questao_usada.questao.cod}', 0))
                    nota_questao = min(nota_input, questao_usada.valor)

                resposta.nota_questao = nota_questao
                resposta.save()
                nota_total += nota_questao

        soma_valores_questoes = sum(questao_usada.valor for questao_usada in questões_usadas)
        
        if soma_valores_questoes > 0:
            if soma_valores_questoes != valor_total_avaliacao:
                nota_final = (nota_total / soma_valores_questoes) * valor_total_avaliacao
            else:
                nota_final = nota_total
        else:
            nota_final = 0

        # marcar explicitamete como corrigida
        prova.nota_final = round(nota_final, 2)
        prova.corrigida = True
        prova.save()

        return redirect('resultado_avaliacao', prova_id=prova.pk)

    return render(request, 'corrigir_prova.html', {
        'prova': prova,
        'respostas': respostas,
        'questoes_usadas': questões_usadas
    })

def resultado_avaliacao(request, prova_id):
    prova = get_object_or_404(ProvaFeita, pk=prova_id)
    respostas = RespostaDada.objects.filter(aluno=prova.aluno, avaliacao=prova.avaliacao)
    
    return render(request, 'resultado_avaliacao.html', {
        'prova': prova,
        'respostas': respostas
    })

# RELATÓRIOS MELHORADOS
def relatorio_aluno(request, aluno_cpf):
    aluno = get_object_or_404(Aluno, cpf=aluno_cpf)
    provas = ProvaFeita.objects.filter(aluno=aluno)
    
    # Estatísticas
    if provas.exists():
        media = provas.aggregate(Avg('nota_final'))['nota_final__avg']
        melhor_nota = provas.aggregate(Max('nota_final'))['nota_final__max']
        pior_nota = provas.aggregate(Min('nota_final'))['nota_final__min']
        total_provas = provas.count()
    else:
        media = melhor_nota = pior_nota = total_provas = 0
    
    return render(request, 'relatorio_aluno.html', {
        'aluno': aluno,
        'provas': provas,
        'media': media,
        'melhor_nota': melhor_nota,
        'pior_nota': pior_nota,
        'total_provas': total_provas
    })

def relatorio_disciplina(request, disciplina_id):
    disciplina = get_object_or_404(Disciplina, pk=disciplina_id)
    avaliacoes = Avaliacao.objects.filter(disciplina=disciplina)
    
    dados_avaliacoes = []
    for avaliacao in avaliacoes:
        provas = ProvaFeita.objects.filter(avaliacao=avaliacao)
        if provas.exists():
            stats = provas.aggregate(
                media=Avg('nota_final'),
                max=Max('nota_final'),
                min=Min('nota_final'),
                count=Count('pk')
            )
            dados_avaliacoes.append({
                'avaliacao': avaliacao,
                'media': stats['media'],
                'max': stats['max'],
                'min': stats['min'],
                'count': stats['count']
            })
    
    return render(request, 'relatorio_disciplina.html', {
        'disciplina': disciplina,
        'dados_avaliacoes': dados_avaliacoes
    })

# NOVO: RELATÓRIO GERAL COM ESTATÍSTICAS
def relatorio_geral(request):
    # Estatísticas gerais
    total_alunos = Aluno.objects.count()
    total_professores = Professor.objects.count()
    total_disciplinas = Disciplina.objects.count()
    total_avaliacoes = Avaliacao.objects.count()
    
    # Top alunos - CORRIGIDO: usando 'pk' em vez de 'id'
    top_alunos = ProvaFeita.objects.values(
        'aluno__nome', 'aluno__cpf'
    ).annotate(
        media=Avg('nota_final'),
        total_provas=Count('pk')
    ).order_by('-media')[:5]
    
    # Disciplinas com melhor desempenho - CORRIGIDO: usando o campo correto
    disciplinas_desempenho = Avaliacao.objects.values(
        'disciplina__nome'
    ).annotate(
        media_geral=Avg('provafeita__nota_final'),
        total_avaliacoes=Count('pk')
    ).filter(media_geral__isnull=False).order_by('-media_geral')
    
    return render(request, 'relatorio_geral.html', {
        'total_alunos': total_alunos,
        'total_professores': total_professores,
        'total_disciplinas': total_disciplinas,
        'total_avaliacoes': total_avaliacoes,
        'top_alunos': top_alunos,
        'disciplinas_desempenho': disciplinas_desempenho
    })

    # NOVA: Página inicial com seleção de role
def home_role_selection(request):
    return render(request, 'home_role_selection.html')

# NOVA: Visão do Aluno
def aluno_dashboard(request):
    alunos = Aluno.objects.all()
    return render(request, 'aluno_dashboard.html', {'alunos': alunos})

# NOVA: Visão do Professor  
def professor_dashboard(request):
    professores = Professor.objects.all()
    return render(request, 'professor_dashboard.html', {'professores': professores})

# NOVA: Entrar como aluno específico
def entrar_como_aluno(request, aluno_cpf):
    request.session['aluno_cpf'] = aluno_cpf
    request.session['role'] = 'aluno'
    return redirect('aluno_home')

# NOVA: Entrar como professor específico
def entrar_como_professor(request, professor_cpf):
    request.session['professor_cpf'] = professor_cpf
    request.session['role'] = 'professor'
    return redirect('professor_home')

# NOVA: Home do aluno (após login)
def aluno_home(request):
    if request.session.get('role') != 'aluno':
        return redirect('home_role_selection')
    
    try:
        aluno = Aluno.objects.get(cpf=request.session['aluno_cpf'])
    except Aluno.DoesNotExist:
        return redirect('home_role_selection')
    
    # Provas feitas pelo aluno
    provas_feitas = ProvaFeita.objects.filter(aluno=aluno).select_related(
        'avaliacao', 'avaliacao__disciplina'
    )
    
    # Disciplinas que o aluno cursa
    disciplinas_cursando = AlunoCursaDisciplina.objects.filter(aluno=aluno).select_related('disciplina')
    
    # Avaliações disponíveis (das disciplinas que cursa)
    disciplinas_ids = disciplinas_cursando.values_list('disciplina_id', flat=True)
    avaliacoes_disponiveis = Avaliacao.objects.filter(
        disciplina_id__in=disciplinas_ids
    ).exclude(
        provafeita__aluno=aluno  # Exclui avaliações já realizadas
    )
    
    return render(request, 'aluno_home.html', {
        'aluno': aluno,
        'provas_feitas': provas_feitas,
        'disciplinas_cursando': disciplinas_cursando,
        'avaliacoes_disponiveis': avaliacoes_disponiveis
    })

# NOVA: Home do professor (após login)
def professor_home(request):
    if request.session.get('role') != 'professor':
        return redirect('home_role_selection')
    
    try:
        professor = Professor.objects.get(cpf=request.session['professor_cpf'])
    except Professor.DoesNotExist:
        return redirect('home_role_selection')
    
    disciplinas = Disciplina.objects.filter(professor=professor)
    avaliacoes = Avaliacao.objects.filter(professor=professor)
    
    # USANDO O NOVO CAMPO: provas não corrigidas
    provas_para_corrigir = ProvaFeita.objects.filter(
        avaliacao__professor=professor,
        corrigida=False  # ← FILTRO SIMPLES
    ).select_related('aluno', 'avaliacao', 'avaliacao__disciplina')
    
    return render(request, 'professor_home.html', {
        'professor': professor,
        'disciplinas': disciplinas,
        'avaliacoes': avaliacoes,
        'provas_feitas_sem_correcao': provas_para_corrigir
    })

# NOVA: Logout
def logout_view(request):
    request.session.flush()
    return redirect('home_role_selection')

# NOVA: Gerenciar matrículas do aluno
def gerenciar_matriculas(request):
    if request.session.get('role') != 'aluno':
        return redirect('home_role_selection')
    
    try:
        aluno = Aluno.objects.get(cpf=request.session['aluno_cpf'])
    except Aluno.DoesNotExist:
        return redirect('home_role_selection')
    
    # Disciplinas já matriculadas
    matriculas = AlunoCursaDisciplina.objects.filter(aluno=aluno).select_related('disciplina')
    
    # Todas as disciplinas disponíveis
    todas_disciplinas = Disciplina.objects.all()
    
    # Disciplinas não matriculadas
    disciplinas_matriculadas_ids = matriculas.values_list('disciplina_id', flat=True)
    disciplinas_disponiveis = todas_disciplinas.exclude(cod__in=disciplinas_matriculadas_ids)
    
    if request.method == 'POST':
        # Adicionar matrícula
        if 'adicionar_disciplina' in request.POST:
            disciplina_id = request.POST['disciplina_id']
            try:
                disciplina = Disciplina.objects.get(cod=disciplina_id)
                AlunoCursaDisciplina.objects.create(aluno=aluno, disciplina=disciplina)
                return redirect('gerenciar_matriculas')
            except Disciplina.DoesNotExist:
                pass
        
        # Remover matrícula
        elif 'remover_matricula' in request.POST:
            matricula_id = request.POST['matricula_id']
            try:
                matricula = AlunoCursaDisciplina.objects.get(pk=matricula_id, aluno=aluno)
                matricula.delete()
                return redirect('gerenciar_matriculas')
            except AlunoCursaDisciplina.DoesNotExist:
                pass
    
    return render(request, 'gerenciar_matriculas.html', {
        'aluno': aluno,
        'matriculas': matriculas,
        'disciplinas_disponiveis': disciplinas_disponiveis
    })

# NOVA: Ver provas disponíveis para o aluno
def provas_disponiveis(request):
    if request.session.get('role') != 'aluno':
        return redirect('home_role_selection')
    
    try:
        aluno = Aluno.objects.get(cpf=request.session['aluno_cpf'])
    except Aluno.DoesNotExist:
        return redirect('home_role_selection')
    
    # Disciplinas que o aluno cursa
    disciplinas_cursando = AlunoCursaDisciplina.objects.filter(aluno=aluno)
    disciplinas_ids = disciplinas_cursando.values_list('disciplina_id', flat=True)
    
    # Avaliações disponíveis (das disciplinas que cursa e ainda não fez)
    avaliacoes_disponiveis = Avaliacao.objects.filter(
        disciplina_id__in=disciplinas_ids
    ).exclude(
        provafeita__aluno=aluno  # Exclui avaliações já realizadas
    ).select_related('disciplina', 'professor')
    
    return render(request, 'provas_disponiveis.html', {
        'aluno': aluno,
        'avaliacoes_disponiveis': avaliacoes_disponiveis
    })

# NOVA: Histórico do aluno
def historico_aluno(request):
    if request.session.get('role') != 'aluno':
        return redirect('home_role_selection')
    
    try:
        aluno = Aluno.objects.get(cpf=request.session['aluno_cpf'])
    except Aluno.DoesNotExist:
        return redirect('home_role_selection')
    
    # Todas as provas feitas pelo aluno
    provas_feitas = ProvaFeita.objects.filter(aluno=aluno).select_related(
        'avaliacao', 'avaliacao__disciplina'
    ).order_by('-avaliacao__data')
    
    # Calcular estatísticas
    total_provas = provas_feitas.count()
    if total_provas > 0:
        media_geral = provas_feitas.aggregate(Avg('nota_final'))['nota_final__avg']
        melhor_nota = provas_feitas.aggregate(Max('nota_final'))['nota_final__max']
    else:
        media_geral = melhor_nota = 0
    
    return render(request, 'historico_aluno.html', {
        'aluno': aluno,
        'provas_feitas': provas_feitas,
        'total_provas': total_provas,
        'media_geral': media_geral,
        'melhor_nota': melhor_nota
    })

# NOVA: Listar todas as provas para corrigir
def provas_para_corrigir(request):
    if request.session.get('role') != 'professor':
        return redirect('home_role_selection')
    
    try:
        professor = Professor.objects.get(cpf=request.session['professor_cpf'])
    except Professor.DoesNotExist:
        return redirect('home_role_selection')
    
    # USANDO O NOVO CAMPO
    provas_para_corrigir = ProvaFeita.objects.filter(
        avaliacao__professor=professor,
        corrigida=False
    ).select_related('aluno', 'avaliacao', 'avaliacao__disciplina').order_by('avaliacao__data')
    
    provas_corrigidas = ProvaFeita.objects.filter(
        avaliacao__professor=professor,
        corrigida=True
    ).select_related('aluno', 'avaliacao', 'avaliacao__disciplina').order_by('-avaliacao__data')
    
    return render(request, 'provas_para_corrigir.html', {
        'professor': professor,
        'provas_para_corrigir': provas_para_corrigir,
        'provas_corrigidas': provas_corrigidas
    })

# NOVA: Detalhes de uma avaliação específica
def detalhes_avaliacao(request, avaliacao_id):
    if request.session.get('role') != 'professor':
        return redirect('home_role_selection')
    
    try:
        professor = Professor.objects.get(cpf=request.session['professor_cpf'])
        avaliacao = Avaliacao.objects.get(cod=avaliacao_id, professor=professor)
    except (Professor.DoesNotExist, Avaliacao.DoesNotExist):
        return redirect('professor_home')
    
    # Questões usadas na avaliação
    questões_usadas = QuestaoUsada.objects.filter(avaliacao=avaliacao).select_related('questao')
    
    # Provas realizadas desta avaliação
    provas_realizadas = ProvaFeita.objects.filter(avaliacao=avaliacao).select_related('aluno')
    
    # Estatísticas
    total_provas = provas_realizadas.count()
    provas_corrigidas = provas_realizadas.exclude(nota_final=0).count()
    
    if provas_corrigidas > 0:
        media_avaliacao = provas_realizadas.exclude(nota_final=0).aggregate(Avg('nota_final'))['nota_final__avg']
    else:
        media_avaliacao = 0
    
    return render(request, 'detalhes_avaliacao.html', {
        'professor': professor,
        'avaliacao': avaliacao,
        'questoes_usadas': questões_usadas,
        'provas_realizadas': provas_realizadas,
        'total_provas': total_provas,
        'provas_corrigidas': provas_corrigidas,
        'media_avaliacao': media_avaliacao
    })

    # NOVA: Lista de avaliações para professor
    # NOVA: Lista de avaliações para professor
def lista_avaliacoes_professor(request):
    if request.session.get('role') != 'professor':
        return redirect('home_role_selection')
    
    try:
        professor = Professor.objects.get(cpf=request.session['professor_cpf'])
    except Professor.DoesNotExist:
        return redirect('home_role_selection')
    
    # Apenas avaliações do professor logado
    avaliacoes = Avaliacao.objects.filter(professor=professor).select_related('disciplina')
    
    # Calcular estatísticas para cada avaliação
    avaliacoes_com_stats = []
    for avaliacao in avaliacoes:
        provas = ProvaFeita.objects.filter(avaliacao=avaliacao)
        total_provas = provas.count()
        provas_corrigidas = provas.filter(corrigida=True).count()
        
        if provas_corrigidas > 0:
            media = provas.filter(corrigida=True).aggregate(Avg('nota_final'))['nota_final__avg'] or 0
        else:
            media = 0
            
        avaliacoes_com_stats.append({
            'avaliacao': avaliacao,
            'total_provas': total_provas,
            'provas_corrigidas': provas_corrigidas,
            'media': round(media, 1)
        })
    
    return render(request, 'lista_avaliacoes_professor.html', {
        'avaliacoes_com_stats': avaliacoes_com_stats,
        'professor': professor
    })

    from django.db.models import Count, Avg, Q, F, ExpressionWrapper, FloatField
from django.utils import timezone
from datetime import timedelta
import json
from django.http import JsonResponse

# RELATÓRIO GERAL DO SISTEMA
def relatorio_geral_completo(request):
    # Estatísticas básicas
    total_alunos = Aluno.objects.count()
    total_professores = Professor.objects.count()
    total_disciplinas = Disciplina.objects.count()
    total_avaliacoes = Avaliacao.objects.count()
    total_provas = ProvaFeita.objects.count()
    
    # Estatísticas de desempenho
    provas_corrigidas = ProvaFeita.objects.filter(corrigida=True)
    if provas_corrigidas.exists():
        media_geral = provas_corrigidas.aggregate(Avg('nota_final'))['nota_final__avg']
        aprovados = provas_corrigidas.filter(nota_final__gte=6).count()
        total_corrigidas = provas_corrigidas.count()
        taxa_aprovacao = (aprovados / total_corrigidas * 100) if total_corrigidas > 0 else 0
    else:
        media_geral = taxa_aprovacao = 0
    
    # Distribuição de notas para gráfico
    distribuicao_notas = [
        provas_corrigidas.filter(nota_final__range=[0, 2]).count(),
        provas_corrigidas.filter(nota_final__range=[2, 4]).count(),
        provas_corrigidas.filter(nota_final__range=[4, 6]).count(),
        provas_corrigidas.filter(nota_final__range=[6, 8]).count(),
        provas_corrigidas.filter(nota_final__range=[8, 10]).count(),
    ]
    
    # Disciplinas com melhor desempenho
    disciplinas_desempenho = Disciplina.objects.annotate(
        media=Avg('avaliacao__provafeita__nota_final', filter=Q(avaliacao__provafeita__corrigida=True)),
        total_provas=Count('avaliacao__provafeita')
    ).filter(media__isnull=False).order_by('-media')[:5]
    
    # Professores com maior média
    professores_desempenho = Professor.objects.annotate(
        media=Avg('avaliacao__provafeita__nota_final', filter=Q(avaliacao__provafeita__corrigida=True)),
        total_avaliacoes=Count('avaliacao')
    ).filter(media__isnull=False).order_by('-media')[:5]
    
    # Top alunos
    top_alunos = ProvaFeita.objects.filter(corrigida=True).values(
        'aluno__nome', 'aluno__turma'
    ).annotate(
        media=Avg('nota_final'),
        total_provas=Count('id')
    ).order_by('-media')[:5]
    
    # Provas pendentes de correção
    provas_pendentes = ProvaFeita.objects.filter(corrigida=False).count()
    
    # Estatísticas por disciplina
    estatisticas_disciplinas = []
    for disciplina in Disciplina.objects.all():
        provas_disciplina = ProvaFeita.objects.filter(
            avaliacao__disciplina=disciplina, 
            corrigida=True
        )
        if provas_disciplina.exists():
            estatisticas_disciplinas.append({
                'nome': disciplina.nome,
                'media': provas_disciplina.aggregate(Avg('nota_final'))['nota_final__avg'],
                'total_provas': provas_disciplina.count(),
                'aprovados': provas_disciplina.filter(nota_final__gte=6).count(),
                'taxa_aprovacao': (provas_disciplina.filter(nota_final__gte=6).count() / provas_disciplina.count() * 100)
            })
    
    context = {
        'total_alunos': total_alunos,
        'total_professores': total_professores,
        'total_disciplinas': total_disciplinas,
        'total_avaliacoes': total_avaliacoes,
        'total_provas': total_provas,
        'media_geral': round(media_geral, 2) if media_geral else 0,
        'taxa_aprovacao': round(taxa_aprovacao, 1),
        'distribuicao_notas': distribuicao_notas,
        'disciplinas_desempenho': disciplinas_desempenho,
        'professores_desempenho': professores_desempenho,
        'top_alunos': top_alunos,
        'provas_pendentes': provas_pendentes,
        'estatisticas_disciplinas': estatisticas_disciplinas,
    }
    
    return render(request, 'relatorios/relatorio_geral.html', context)

# RELATÓRIO DETALHADO POR ALUNO
def relatorio_aluno_detalhado(request, aluno_cpf):
    aluno = get_object_or_404(Aluno, cpf=aluno_cpf)
    
    # Todas as provas do aluno
    provas_aluno = ProvaFeita.objects.filter(aluno=aluno, corrigida=True).select_related(
        'avaliacao', 'avaliacao__disciplina'
    ).order_by('avaliacao__data')
    
    # Estatísticas gerais
    if provas_aluno.exists():
        media_geral = provas_aluno.aggregate(Avg('nota_final'))['nota_final__avg']
        melhor_nota = provas_aluno.aggregate(Max('nota_final'))['nota_final__max']
        pior_nota = provas_aluno.aggregate(Min('nota_final'))['nota_final__min']
        total_provas = provas_aluno.count()
        aprovados = provas_aluno.filter(nota_final__gte=6).count()
        taxa_aprovacao = (aprovados / total_provas * 100) if total_provas > 0 else 0
    else:
        media_geral = melhor_nota = pior_nota = total_provas = taxa_aprovacao = 0
    
    # Desempenho por disciplina
    desempenho_disciplinas = []
    disciplinas_aluno = AlunoCursaDisciplina.objects.filter(aluno=aluno).select_related('disciplina')
    
    for matricula in disciplinas_aluno:
        provas_disciplina = provas_aluno.filter(avaliacao__disciplina=matricula.disciplina)
        if provas_disciplina.exists():
            desempenho_disciplinas.append({
                'disciplina': matricula.disciplina,
                'media': provas_disciplina.aggregate(Avg('nota_final'))['nota_final__avg'],
                'total_provas': provas_disciplina.count(),
                'melhor_nota': provas_disciplina.aggregate(Max('nota_final'))['nota_final__max'],
                'pior_nota': provas_disciplina.aggregate(Min('nota_final'))['nota_final__min'],
            })
    
    # Evolução temporal (últimas 10 provas)
    evolucao_temporal = list(provas_aluno.values(
        'avaliacao__descricao', 'nota_final', 'avaliacao__data'
    ).order_by('avaliacao__data')[:10])
    
    # Comparação com média da turma (simplificado)
    comparacao_turma = []
    for matricula in disciplinas_aluno:
        provas_turma = ProvaFeita.objects.filter(
            avaliacao__disciplina=matricula.disciplina,
            corrigida=True
        )
        if provas_turma.exists():
            media_turma = provas_turma.aggregate(Avg('nota_final'))['nota_final__avg']
            provas_aluno_disciplina = provas_aluno.filter(avaliacao__disciplina=matricula.disciplina)
            if provas_aluno_disciplina.exists():
                media_aluno = provas_aluno_disciplina.aggregate(Avg('nota_final'))['nota_final__avg']
                comparacao_turma.append({
                    'disciplina': matricula.disciplina.nome,
                    'media_aluno': round(media_aluno, 2),
                    'media_turma': round(media_turma, 2),
                    'diferenca': round(media_aluno - media_turma, 2)
                })
    
    context = {
        'aluno': aluno,
        'provas_aluno': provas_aluno,
        'media_geral': round(media_geral, 2) if media_geral else 0,
        'melhor_nota': melhor_nota,
        'pior_nota': pior_nota,
        'total_provas': total_provas,
        'taxa_aprovacao': round(taxa_aprovacao, 1),
        'desempenho_disciplinas': desempenho_disciplinas,
        'evolucao_temporal': evolucao_temporal,
        'comparacao_turma': comparacao_turma,
    }
    
    return render(request, 'relatorios/relatorio_aluno_detalhado.html', context)

# RELATÓRIO POR DISCIPLINA
def relatorio_disciplina_detalhado(request, disciplina_id):
    disciplina = get_object_or_404(Disciplina, cod=disciplina_id)
    
    # Todas as provas da disciplina
    provas_disciplina = ProvaFeita.objects.filter(
        avaliacao__disciplina=disciplina,
        corrigida=True
    ).select_related('aluno', 'avaliacao')
    
    # Estatísticas da disciplina
    if provas_disciplina.exists():
        media_disciplina = provas_disciplina.aggregate(Avg('nota_final'))['nota_final__avg']
        total_provas = provas_disciplina.count()
        aprovados = provas_disciplina.filter(nota_final__gte=6).count()
        taxa_aprovacao = (aprovados / total_provas * 100) if total_provas > 0 else 0
        melhor_nota = provas_disciplina.aggregate(Max('nota_final'))['nota_final__max']
        pior_nota = provas_disciplina.aggregate(Min('nota_final'))['nota_final__min']
    else:
        media_disciplina = total_provas = taxa_aprovacao = melhor_nota = pior_nota = 0
    
    # Distribuição de notas
    distribuicao_notas = [
        provas_disciplina.filter(nota_final__range=[0, 2]).count(),
        provas_disciplina.filter(nota_final__range=[2, 4]).count(),
        provas_disciplina.filter(nota_final__range=[4, 6]).count(),
        provas_disciplina.filter(nota_final__range=[6, 8]).count(),
        provas_disciplina.filter(nota_final__range=[8, 10]).count(),
    ]
    
    # Top alunos na disciplina
    top_alunos = provas_disciplina.values(
        'aluno__nome', 'aluno__turma'
    ).annotate(
        media=Avg('nota_final'),
        total_provas=Count('id')
    ).order_by('-media')[:10]
    
    # Desempenho por avaliação
    desempenho_avaliacoes = []
    avaliacoes_disciplina = Avaliacao.objects.filter(disciplina=disciplina)
    
    for avaliacao in avaliacoes_disciplina:
        provas_avaliacao = provas_disciplina.filter(avaliacao=avaliacao)
        if provas_avaliacao.exists():
            desempenho_avaliacoes.append({
                'avaliacao': avaliacao,
                'media': provas_avaliacao.aggregate(Avg('nota_final'))['nota_final__avg'],
                'total_provas': provas_avaliacao.count(),
                'taxa_aprovacao': (provas_avaliacao.filter(nota_final__gte=6).count() / provas_avaliacao.count() * 100)
            })
    
    # Questões mais difíceis (simplificado)
    # Aqui precisaríamos de mais dados sobre respostas específicas
    
    context = {
        'disciplina': disciplina,
        'media_disciplina': round(media_disciplina, 2) if media_disciplina else 0,
        'total_provas': total_provas,
        'taxa_aprovacao': round(taxa_aprovacao, 1),
        'melhor_nota': melhor_nota,
        'pior_nota': pior_nota,
        'distribuicao_notas': distribuicao_notas,
        'top_alunos': top_alunos,
        'desempenho_avaliacoes': desempenho_avaliacoes,
    }
    
    return render(request, 'relatorios/relatorio_disciplina.html', context)

# PÁGINA PRINCIPAL DE RELATÓRIOS
def relatorios_dashboard(request):
    # Lista de alunos para relatórios individuais
    alunos = Aluno.objects.all()
    disciplinas = Disciplina.objects.all()
    
    # Estatísticas rápidas para o dashboard
    total_provas_corrigidas = ProvaFeita.objects.filter(corrigida=True).count()
    media_geral = ProvaFeita.objects.filter(corrigida=True).aggregate(Avg('nota_final'))['nota_final__avg'] or 0
    taxa_aprovacao_geral = (ProvaFeita.objects.filter(corrigida=True, nota_final__gte=6).count() / total_provas_corrigidas * 100) if total_provas_corrigidas > 0 else 0
    
    context = {
        'alunos': alunos,
        'disciplinas': disciplinas,
        'total_provas_corrigidas': total_provas_corrigidas,
        'media_geral': round(media_geral, 2),
        'taxa_aprovacao_geral': round(taxa_aprovacao_geral, 1),
    }
    
    return render(request, 'relatorios/dashboard.html', context)