from django.urls import path
from . import views

urlpatterns = [
    # URLs do sistema de roles
    path('', views.home_role_selection, name='home_role_selection'),
    path('aluno/dashboard/', views.aluno_dashboard, name='aluno_dashboard'),
    path('professor/dashboard/', views.professor_dashboard, name='professor_dashboard'),
    path('entrar/aluno/<str:aluno_cpf>/', views.entrar_como_aluno, name='entrar_como_aluno'),
    path('entrar/professor/<str:professor_cpf>/', views.entrar_como_professor, name='entrar_como_professor'),
    path('aluno/home/', views.aluno_home, name='aluno_home'),
    path('professor/home/', views.professor_home, name='professor_home'),
    path('logout/', views.logout_view, name='logout'),
    
    # Novas URLs do aluno
    path('aluno/matriculas/', views.gerenciar_matriculas, name='gerenciar_matriculas'),
    path('aluno/provas-disponiveis/', views.provas_disponiveis, name='provas_disponiveis'),
    path('aluno/historico/', views.historico_aluno, name='historico_aluno'),

    # Novas URLS professor
    path('professor/provas-corrigir/', views.provas_para_corrigir, name='provas_para_corrigir'),
    path('professor/avaliacao/<int:avaliacao_id>/', views.detalhes_avaliacao, name='detalhes_avaliacao'),
    path('professor/avaliacoes/', views.lista_avaliacoes_professor, name='lista_avaliacoes_professor'),
    
    # URLs existentes (mantenha as que já tem)
    path('alunos/', views.lista_alunos, name='lista_alunos'),
    path('aluno/cadastrar/', views.cadastrar_aluno, name='cadastrar_aluno'),
    path('professores/', views.lista_professores, name='lista_professores'),
    path('professor/cadastrar/', views.cadastrar_professor, name='cadastrar_professor'),
    path('disciplinas/', views.lista_disciplinas, name='lista_disciplinas'),
    path('disciplina/cadastrar/', views.cadastrar_disciplina, name='cadastrar_disciplina'),
    path('questoes/', views.lista_questoes, name='lista_questoes'),
    path('questao/cadastrar/', views.cadastrar_questao, name='cadastrar_questao'),
    path('avaliacoes/', views.lista_avaliacoes, name='lista_avaliacoes'),
    path('avaliacao/cadastrar/', views.cadastrar_avaliacao, name='cadastrar_avaliacao'),
    path('avaliacao/realizar/<int:avaliacao_id>/', views.realizar_avaliacao, name='realizar_avaliacao'),
    path('prova/corrigir/<int:prova_id>/', views.corrigir_prova, name='corrigir_prova'),
    path('prova/resultado/<int:prova_id>/', views.resultado_avaliacao, name='resultado_avaliacao'),
    path('relatorio/geral/', views.relatorio_geral, name='relatorio_geral'),
    path('relatorio/aluno/<str:aluno_cpf>/', views.relatorio_aluno, name='relatorio_aluno'),
    path('relatorio/disciplina/<int:disciplina_id>/', views.relatorio_disciplina, name='relatorio_disciplina'),
]