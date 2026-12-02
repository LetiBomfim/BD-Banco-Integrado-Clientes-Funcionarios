CREATE TABLE Cargo (
    id_cargo INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome VARCHAR(30) NOT NULL UNIQUE
        CONSTRAINT ck_cargo_nome CHECK (trim(nome) <> ''),
    nivel INT NOT NULL
        CHECK (nivel BETWEEN 1 AND 5),
    descricao VARCHAR(200)
);


CREATE TABLE Funcionario (
    id_funcionario INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_gerente INT,
    id_cargo INT NOT NULL,
    nome VARCHAR(100) NOT NULL
        CONSTRAINT ck_funcionario_nome CHECK (trim(nome) <> ''),
    cpf CHAR(11) NOT NULL UNIQUE
        CONSTRAINT ck_funcionario_cpf CHECK (cpf ~ '^[0-9]{11}$'),
    email VARCHAR(50)
        CONSTRAINT ck_funcionario_email CHECK (email IS NULL OR email ~ '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'),
    login VARCHAR(30) NOT NULL UNIQUE
        CONSTRAINT ck_funcionario_login CHECK (login ~ '^[^[:space:]]+$'),
    data_admissao DATE
        CONSTRAINT ck_funcionario_admissao CHECK (data_admissao IS NULL OR data_admissao <= CURRENT_DATE),
    -- derivada: mantida por trigger
    situacao_conformidade VARCHAR(10) DEFAULT 'Regular'
        CHECK (situacao_conformidade IN ('Regular', 'Pendente', 'Irregular')),
    status_vinculo VARCHAR(20) DEFAULT 'Ativo'
        CHECK (status_vinculo IN ('Ativo', 'Desligado')),
    senha_hash VARCHAR(250) NOT NULL,
    CONSTRAINT ck_gerente_diferente CHECK (id_gerente IS NULL OR id_gerente <> id_funcionario),


    FOREIGN KEY (id_gerente)
        REFERENCES Funcionario(id_funcionario),


    FOREIGN KEY (id_cargo)
        REFERENCES Cargo(id_cargo)
);


CREATE TABLE Cliente (
    id_cliente INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_funcionario INT NOT NULL,
    nome VARCHAR(100) NOT NULL
        CONSTRAINT ck_cliente_nome CHECK (trim(nome) <> ''),
    cpf CHAR(11) NOT NULL UNIQUE
        CONSTRAINT ck_cliente_cpf CHECK (cpf ~ '^[0-9]{11}$'),
    data_nascimento DATE
        CONSTRAINT ck_cliente_nascimento CHECK (data_nascimento IS NULL OR data_nascimento BETWEEN DATE '1900-01-01' AND CURRENT_DATE),
    telefone VARCHAR(20),
    email VARCHAR(50)
        CONSTRAINT ck_cliente_email CHECK (email IS NULL OR email ~ '^[^@[:space:]]+@[^@[:space:]]+\.[^@[:space:]]+$'),
    endereco VARCHAR(200),


    FOREIGN KEY (id_funcionario)
        REFERENCES Funcionario(id_funcionario)
);


CREATE TABLE Documento (
    id_documento INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_cliente INT NOT NULL,
    nome_arquivo VARCHAR(100) NOT NULL,
    tipo VARCHAR(40) NOT NULL
        CHECK (tipo IN ('RG', 'CNH', 'Comprovante de residência', 'Comprovante de renda', 'Outro')),
    arquivo BYTEA NOT NULL
        CONSTRAINT ck_documento_arquivo CHECK (octet_length(arquivo) > 0),


    FOREIGN KEY (id_cliente)
        REFERENCES Cliente(id_cliente)
);


CREATE TABLE Tipo_De_Conta (
    id_tipo INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    descricao VARCHAR(40) NOT NULL UNIQUE
        CONSTRAINT ck_tipo_descricao CHECK (trim(descricao) <> ''),
    taxa_manutencao DECIMAL(8,2) NOT NULL DEFAULT 0
        CONSTRAINT ck_tipo_taxa CHECK (taxa_manutencao >= 0)
);


CREATE TABLE Conta (
    id_conta INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_cliente INT NOT NULL,
    id_tipo INT NOT NULL,
    numero INT NOT NULL UNIQUE
        CONSTRAINT ck_conta_numero CHECK (numero > 0),
    saldo DECIMAL(15,2) NOT NULL DEFAULT 0
        CHECK (saldo >= 0),
    data_abertura DATE,
    status VARCHAR(20) NOT NULL DEFAULT 'Ativa'
        CHECK (status IN ('Ativa', 'Bloqueada', 'Encerrada')),


    FOREIGN KEY (id_cliente)
        REFERENCES Cliente(id_cliente),


    FOREIGN KEY (id_tipo)
        REFERENCES Tipo_De_Conta(id_tipo)
);


CREATE TABLE Emprestimo (
    id_emprestimo INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_conta INT NOT NULL,
    id_funcionario INT NOT NULL,
    valor_emprestimo DECIMAL(15,2) NOT NULL
        CHECK (valor_emprestimo > 0),
    taxa_juros_mes DECIMAL(8,2) NOT NULL
        CONSTRAINT ck_emprestimo_juros CHECK (taxa_juros_mes >= 0),
    quantidade_parcelas INT NOT NULL
        CONSTRAINT ck_emprestimo_parcelas CHECK (quantidade_parcelas > 0),
    data_pedido DATE DEFAULT CURRENT_DATE,
    status VARCHAR(20) DEFAULT 'Ativo'
        CHECK (status IN ('Ativo', 'Quitado', 'Cancelado')),


    FOREIGN KEY (id_conta)
        REFERENCES Conta(id_conta),


    FOREIGN KEY (id_funcionario)
        REFERENCES Funcionario(id_funcionario)
);


CREATE TABLE Transacao (
    id_transacao INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    id_conta INT NOT NULL,
    id_funcionario INT NOT NULL,
    tipo VARCHAR(20) NOT NULL
        CHECK (tipo IN ('Deposito', 'Saque')),
    valor DECIMAL(15,2) NOT NULL
        CHECK (valor > 0),
    data_hora TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    descricao VARCHAR(50),


    FOREIGN KEY (id_conta)
        REFERENCES Conta(id_conta),


    FOREIGN KEY (id_funcionario)
        REFERENCES Funcionario(id_funcionario)
);


CREATE TABLE Certificacao (
    id_certificacao INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome VARCHAR(50) NOT NULL UNIQUE
        CONSTRAINT ck_certificacao_nome CHECK (trim(nome) <> ''),
    entidade_emissora VARCHAR(50),
    validade_anos INT
        CONSTRAINT ck_validade_anos CHECK (validade_anos IS NULL OR validade_anos > 0),
    descricao VARCHAR(200)
);


CREATE TABLE Treinamento (
    id_treinamento INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nome VARCHAR(50) NOT NULL UNIQUE
        CONSTRAINT ck_treinamento_nome CHECK (trim(nome) <> ''),
    descricao VARCHAR(200),
    carga_horaria FLOAT
        CONSTRAINT ck_carga_horaria CHECK (carga_horaria IS NULL OR carga_horaria > 0),
    categoria VARCHAR(30),
    obrigacao BOOLEAN DEFAULT false
);


CREATE TABLE Cargo_Certificacao (
    id_cargo INT NOT NULL,
    id_certificacao INT NOT NULL,


    PRIMARY KEY (id_cargo, id_certificacao),


    FOREIGN KEY (id_cargo)
        REFERENCES Cargo(id_cargo),


    FOREIGN KEY (id_certificacao)
        REFERENCES Certificacao(id_certificacao)
);


CREATE TABLE Funcionario_Certificacao (
    id_funcionario INT NOT NULL,
    id_certificacao INT NOT NULL,
    data_obtencao DATE NOT NULL
        CONSTRAINT ck_obtencao_passada CHECK (data_obtencao <= CURRENT_DATE),
    data_validade DATE NOT NULL,
    pdf_certificado BYTEA,


    PRIMARY KEY (id_funcionario, id_certificacao),


    CHECK (data_validade IS NULL OR data_validade >= data_obtencao),


    FOREIGN KEY (id_funcionario)
        REFERENCES Funcionario(id_funcionario),


    FOREIGN KEY (id_certificacao)
        REFERENCES Certificacao(id_certificacao)
);


CREATE TABLE Funcionario_Treinamento (
    id_funcionario INT NOT NULL,
    id_treinamento INT NOT NULL,
    data_inscricao DATE,
    data_conclusao DATE,
    progresso INT DEFAULT 0
        CHECK (progresso BETWEEN 0 AND 100),
    status VARCHAR(15) DEFAULT 'Inscrito'
        CHECK (status IN ('Inscrito', 'Em andamento', 'Concluido', 'Cancelado')),


    PRIMARY KEY (id_funcionario, id_treinamento),


    -- se Concluido, data_conclusao é obrigatória
    CONSTRAINT ck_conclusao_obrigatoria
        CHECK (status <> 'Concluido' OR data_conclusao IS NOT NULL),


    -- conclusão não pode ser antes da inscrição
    CONSTRAINT ck_concluido_100
        CHECK (status <> 'Concluido' OR progresso = 100),
    CONSTRAINT ck_conclusao_apos_inscricao
        CHECK (data_conclusao IS NULL OR data_conclusao >= data_inscricao),


    FOREIGN KEY (id_funcionario)
        REFERENCES Funcionario(id_funcionario),


    FOREIGN KEY (id_treinamento)
        REFERENCES Treinamento(id_treinamento)
);