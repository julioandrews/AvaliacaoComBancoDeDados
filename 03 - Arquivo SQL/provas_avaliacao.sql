DROP DATABASE IF EXISTS sistema_escolar;
CREATE DATABASE sistema_escolar;
\c sistema_escolar;

CREATE TABLE professor (
    cpf VARCHAR(11) PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    data_nasc DATE,
    salario NUMERIC(10,2) NOT NULL CHECK (salario > 0),
    idade INTEGER NOT NULL CHECK (idade BETWEEN 0 AND 100)
);

CREATE TABLE aluno (
    cpf VARCHAR(11) PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    turma VARCHAR(100) NOT NULL,
    semestre INTEGER NOT NULL CHECK (semestre BETWEEN 1 AND 10)
);

CREATE TABLE disciplina (
    cod SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    descricao VARCHAR(300) NOT NULL,
    professor_cpf VARCHAR(11) NOT NULL,
    CONSTRAINT fk_disciplina_professor 
        FOREIGN KEY (professor_cpf) 
        REFERENCES professor(cpf) 
        ON DELETE CASCADE
);

CREATE TABLE questao (
    cod SERIAL PRIMARY KEY,
    tipo VARCHAR(10) NOT NULL CHECK (tipo IN ('OBJETIVA', 'DESCRITIVA')),
    pergunta VARCHAR(300) NOT NULL,
    resposta_certa VARCHAR(1),
    resposta_esperada TEXT,
    CONSTRAINT chk_respostas_questao CHECK (
        (tipo = 'OBJETIVA' AND resposta_certa IS NOT NULL AND resposta_esperada IS NULL) OR
        (tipo = 'DESCRITIVA' AND resposta_certa IS NULL AND resposta_esperada IS NOT NULL)
    )
);

CREATE TABLE opcao (
    id SERIAL PRIMARY KEY,
    questao_id INTEGER NOT NULL,
    letra CHAR(1) NOT NULL,
    opcao_texto VARCHAR(300) NOT NULL,
    CONSTRAINT fk_opcao_questao 
        FOREIGN KEY (questao_id) 
        REFERENCES questao(cod) 
        ON DELETE CASCADE,
    CONSTRAINT uk_opcao_questao_letra 
        UNIQUE (questao_id, letra),
    CONSTRAINT chk_opcao_letra 
        CHECK (letra IN ('A', 'B', 'C', 'D'))
);

CREATE TABLE avaliacao (
    cod SERIAL PRIMARY KEY,
    descricao VARCHAR(300) NOT NULL,
    data DATE NOT NULL,
    horario TIME NOT NULL,
    valor_total NUMERIC(5,2) NOT NULL CHECK (valor_total > 0),
    professor_cpf VARCHAR(11) NOT NULL,
    disciplina_id INTEGER NOT NULL,
    CONSTRAINT fk_avaliacao_professor 
        FOREIGN KEY (professor_cpf) 
        REFERENCES professor(cpf) 
        ON DELETE CASCADE,
    CONSTRAINT fk_avaliacao_disciplina 
        FOREIGN KEY (disciplina_id) 
        REFERENCES disciplina(cod) 
        ON DELETE CASCADE
);

CREATE TABLE prova_feita (
    id SERIAL PRIMARY KEY,
    aluno_cpf VARCHAR(11) NOT NULL,
    avaliacao_id INTEGER NOT NULL,
    nota_final NUMERIC(4,2) DEFAULT 0 CHECK (nota_final BETWEEN 0 AND 10),
    corrigida BOOLEAN DEFAULT FALSE,
    data_realizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_prova_feita_aluno 
        FOREIGN KEY (aluno_cpf) 
        REFERENCES aluno(cpf) 
        ON DELETE CASCADE,
    CONSTRAINT fk_prova_feita_avaliacao 
        FOREIGN KEY (avaliacao_id) 
        REFERENCES avaliacao(cod) 
        ON DELETE CASCADE,
    CONSTRAINT uk_prova_feita_aluno_avaliacao 
        UNIQUE (aluno_cpf, avaliacao_id)
);

CREATE TABLE questao_usada (
    id SERIAL PRIMARY KEY,
    avaliacao_id INTEGER NOT NULL,
    questao_id INTEGER NOT NULL,
    valor INTEGER NOT NULL CHECK (valor > 0),
    CONSTRAINT fk_questao_usada_avaliacao 
        FOREIGN KEY (avaliacao_id) 
        REFERENCES avaliacao(cod) 
        ON DELETE CASCADE,
    CONSTRAINT fk_questao_usada_questao 
        FOREIGN KEY (questao_id) 
        REFERENCES questao(cod) 
        ON DELETE CASCADE,
    CONSTRAINT uk_questao_usada_avaliacao_questao 
        UNIQUE (avaliacao_id, questao_id)
);

CREATE TABLE aluno_cursa_disciplina (
    id SERIAL PRIMARY KEY,
    aluno_cpf VARCHAR(11) NOT NULL,
    disciplina_id INTEGER NOT NULL,
    data_matricula DATE DEFAULT CURRENT_DATE,
    CONSTRAINT fk_aluno_cursa_disciplina_aluno 
        FOREIGN KEY (aluno_cpf) 
        REFERENCES aluno(cpf) 
        ON DELETE CASCADE,
    CONSTRAINT fk_aluno_cursa_disciplina_disciplina 
        FOREIGN KEY (disciplina_id) 
        REFERENCES disciplina(cod) 
        ON DELETE CASCADE,
    CONSTRAINT uk_aluno_cursa_disciplina_aluno_disciplina 
        UNIQUE (aluno_cpf, disciplina_id)
);

CREATE TABLE resposta_dada (
    id SERIAL PRIMARY KEY,
    aluno_cpf VARCHAR(11) NOT NULL,
    avaliacao_id INTEGER NOT NULL,
    questao_id INTEGER NOT NULL,
    resposta TEXT NOT NULL,
    nota_questao NUMERIC(4,2) DEFAULT 0 CHECK (nota_questao >= 0),
    CONSTRAINT fk_resposta_dada_aluno 
        FOREIGN KEY (aluno_cpf) 
        REFERENCES aluno(cpf) 
        ON DELETE CASCADE,
    CONSTRAINT fk_resposta_dada_avaliacao 
        FOREIGN KEY (avaliacao_id) 
        REFERENCES avaliacao(cod) 
        ON DELETE CASCADE,
    CONSTRAINT fk_resposta_dada_questao 
        FOREIGN KEY (questao_id) 
        REFERENCES questao(cod) 
        ON DELETE CASCADE,
    CONSTRAINT uk_resposta_dada_aluno_avaliacao_questao 
        UNIQUE (aluno_cpf, avaliacao_id, questao_id)
);