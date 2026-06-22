import os
import shutil
import sqlite3
from datetime import datetime
import random

DB_NAME = "barbearia.db"



def conectar_banco():
    banco = sqlite3.connect(DB_NAME)
    banco.execute("PRAGMA foreign_keys = ON")
    return banco


def _agora():
    return datetime.now().strftime("%d/%m/%Y %H:%M")


def _hoje():
    return datetime.now().strftime("%d/%m/%Y")


def _table_exists(cursor, table):
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,))
    return cursor.fetchone() is not None


def _view_exists(cursor, view):
    cursor.execute("SELECT name FROM sqlite_master WHERE type='view' AND name=?", (view,))
    return cursor.fetchone() is not None


def _columns(cursor, table):
    if not _table_exists(cursor, table):
        return set()
    cursor.execute(f"PRAGMA table_info({table})")
    return {row[1] for row in cursor.fetchall()}


def _schema_modelo_ok(cursor):
    return (
        _table_exists(cursor, "pessoas") and "id_pessoa" in _columns(cursor, "pessoas")
        and _table_exists(cursor, "clientes") and "id_pessoa" in _columns(cursor, "clientes") and "cpf" in _columns(cursor, "clientes")
        and _table_exists(cursor, "profissionais") and "id_pessoa" in _columns(cursor, "profissionais") and "id_profissional" in _columns(cursor, "profissionais")
        and _table_exists(cursor, "agendamentos") and "cpf_cliente" in _columns(cursor, "agendamentos") and "id_agendamento" in _columns(cursor, "agendamentos")
        and _table_exists(cursor, "agendamento_servico")
        and _table_exists(cursor, "servico_atendimento")
        and _table_exists(cursor, "historicos") and "cpf_cliente" in _columns(cursor, "historicos")
    )


def _safe_select(cursor, sql):
    try:
        cursor.execute(sql)
        return cursor.fetchall()
    except sqlite3.Error:
        return []


def _criar_schema(cursor):
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pessoas (
            id_pessoa INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            email TEXT UNIQUE,
            senha TEXT,
            telefone TEXT,
            cpf TEXT UNIQUE,
            perfil TEXT NOT NULL DEFAULT 'cliente',
            ativo INTEGER NOT NULL DEFAULT 1,
            criado_em TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS administradores (
            adminID INTEGER PRIMARY KEY AUTOINCREMENT,
            id_pessoa INTEGER NOT NULL UNIQUE,
            FOREIGN KEY (id_pessoa) REFERENCES pessoas(id_pessoa)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recepcionistas (
            recepID INTEGER PRIMARY KEY AUTOINCREMENT,
            id_pessoa INTEGER NOT NULL UNIQUE,
            FOREIGN KEY (id_pessoa) REFERENCES pessoas(id_pessoa)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS profissionais (
            id_profissional INTEGER PRIMARY KEY AUTOINCREMENT,
            id_pessoa INTEGER NOT NULL UNIQUE,
            cargo TEXT,
            especialidade TEXT,
            ativo INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY (id_pessoa) REFERENCES pessoas(id_pessoa)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS clientes (
            cpf TEXT PRIMARY KEY,
            id_pessoa INTEGER NOT NULL UNIQUE,
            id_cliente INTEGER UNIQUE,
            ativo INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY (id_pessoa) REFERENCES pessoas(id_pessoa)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS servicos (
            id_servico INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_servico TEXT NOT NULL,
            descricao TEXT,
            valor REAL NOT NULL,
            ativo INTEGER NOT NULL DEFAULT 1
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS agendamentos (
            id_agendamento INTEGER PRIMARY KEY AUTOINCREMENT,
            data TEXT NOT NULL,
            horario TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Agendado',
            id_profissional INTEGER NOT NULL,
            cpf_cliente TEXT NOT NULL,
            observacoes TEXT,
            FOREIGN KEY (id_profissional) REFERENCES profissionais(id_profissional),
            FOREIGN KEY (cpf_cliente) REFERENCES clientes(cpf)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS agendamento_servico (
            id_agendamento INTEGER NOT NULL,
            id_servico INTEGER NOT NULL,
            PRIMARY KEY (id_agendamento, id_servico),
            FOREIGN KEY (id_agendamento) REFERENCES agendamentos(id_agendamento) ON DELETE CASCADE,
            FOREIGN KEY (id_servico) REFERENCES servicos(id_servico)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS historicos (
            id_historico INTEGER PRIMARY KEY AUTOINCREMENT,
            cpf_cliente TEXT NOT NULL,
            descricao TEXT,
            status TEXT,
            valor REAL DEFAULT 0,
            data_registro TEXT NOT NULL,
            FOREIGN KEY (cpf_cliente) REFERENCES clientes(cpf)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS atendimentos (
            id_atendimento INTEGER PRIMARY KEY AUTOINCREMENT,
            id_agendamento INTEGER NOT NULL UNIQUE,
            id_historico INTEGER,
            status TEXT NOT NULL,
            valor REAL DEFAULT 0,
            valor_final REAL DEFAULT 0,
            observacao TEXT,
            data_atendimento TEXT,
            FOREIGN KEY (id_agendamento) REFERENCES agendamentos(id_agendamento),
            FOREIGN KEY (id_historico) REFERENCES historicos(id_historico)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS servico_atendimento (
            id_servico INTEGER NOT NULL,
            id_atendimento INTEGER NOT NULL,
            PRIMARY KEY (id_servico, id_atendimento),
            FOREIGN KEY (id_servico) REFERENCES servicos(id_servico),
            FOREIGN KEY (id_atendimento) REFERENCES atendimentos(id_atendimento) ON DELETE CASCADE
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS descontos (
            codigo_desconto TEXT PRIMARY KEY,
            porcentagem REAL NOT NULL,
            valor_final REAL DEFAULT 0,
            descricao_desconto TEXT,
            ativo INTEGER NOT NULL DEFAULT 1
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pagamentos (
            id_pagamento INTEGER PRIMARY KEY AUTOINCREMENT,
            valor_pago REAL NOT NULL,
            data_pagamento TEXT NOT NULL,
            forma_pagamento TEXT NOT NULL,
            id_atendimento INTEGER NOT NULL UNIQUE,
            codigo_desconto TEXT,
            valor_desconto REAL DEFAULT 0,
            FOREIGN KEY (id_atendimento) REFERENCES atendimentos(id_atendimento),
            FOREIGN KEY (codigo_desconto) REFERENCES descontos(codigo_desconto)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS recibos (
            id_recibo INTEGER PRIMARY KEY AUTOINCREMENT,
            id_pagamento INTEGER NOT NULL,
            caminho_arquivo TEXT,
            data_emissao TEXT NOT NULL,
            FOREIGN KEY (id_pagamento) REFERENCES pagamentos(id_pagamento)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS backups (
            id_backup INTEGER PRIMARY KEY AUTOINCREMENT,
            nome_arquivo TEXT NOT NULL,
            data_backup TEXT NOT NULL,
            caminho_arquivo TEXT NOT NULL,
            status_arquivo TEXT NOT NULL DEFAULT 'Concluído',
            id_profissional INTEGER,
            FOREIGN KEY (id_profissional) REFERENCES profissionais(id_profissional)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id_usuario INTEGER PRIMARY KEY AUTOINCREMENT,
            id_pessoa INTEGER UNIQUE,
            email TEXT NOT NULL UNIQUE,
            senha TEXT NOT NULL,
            perfil TEXT NOT NULL,
            ativo INTEGER NOT NULL DEFAULT 1,
            FOREIGN KEY (id_pessoa) REFERENCES pessoas(id_pessoa)
        )
    """)

    _criar_views(cursor)


def _criar_views(cursor):
    cursor.execute("DROP VIEW IF EXISTS agendas")
    cursor.execute("DROP VIEW IF EXISTS agenda")
    cursor.execute("""
        CREATE VIEW agendas AS
        SELECT
            a.id_agendamento AS agendaID,
            s.id_servico AS servID,
            s.descricao AS descricao,
            a.data AS data,
            a.horario AS horario,
            a.status AS status,
            a.cpf_cliente AS cpf_cliente,
            a.id_profissional AS id_profissional
        FROM agendamentos a
        LEFT JOIN agendamento_servico ags ON ags.id_agendamento = a.id_agendamento
        LEFT JOIN servicos s ON s.id_servico = ags.id_servico
    """)
    cursor.execute("CREATE VIEW agenda AS SELECT * FROM agendas")


def _upsert_pessoa(cursor, nome, email=None, senha=None, telefone=None, cpf=None, perfil='cliente', ativo=1):
    nome = (nome or '').strip() or (email or cpf or 'Pessoa')
    email = (email or '').strip() or None
    telefone = (telefone or '').strip() or None
    cpf = (cpf or '').strip() or None
    senha = (senha or '').strip() or None

    row = None
    if cpf:
        cursor.execute("SELECT id_pessoa FROM pessoas WHERE cpf = ?", (cpf,))
        row = cursor.fetchone()
    elif email:
        cursor.execute("SELECT id_pessoa FROM pessoas WHERE email = ?", (email,))
        row = cursor.fetchone()

    if row:
        id_pessoa = row[0]
        try:
            cursor.execute("""
                UPDATE pessoas
                   SET nome = COALESCE(NULLIF(?, ''), nome),
                       email = COALESCE(?, email),
                       senha = COALESCE(?, senha),
                       telefone = COALESCE(?, telefone),
                       cpf = COALESCE(?, cpf),
                       perfil = COALESCE(?, perfil),
                       ativo = ?
                 WHERE id_pessoa = ?
            """, (nome, email, senha, telefone, cpf, perfil, ativo, id_pessoa))
        except sqlite3.IntegrityError:
            cursor.execute("""
                UPDATE pessoas
                   SET nome = COALESCE(NULLIF(?, ''), nome),
                       senha = COALESCE(?, senha),
                       telefone = COALESCE(?, telefone),
                       cpf = COALESCE(?, cpf),
                       perfil = COALESCE(?, perfil),
                       ativo = ?
                 WHERE id_pessoa = ?
            """, (nome, senha, telefone, cpf, perfil, ativo, id_pessoa))
        return id_pessoa

    try:
        cursor.execute("""
            INSERT INTO pessoas (nome, email, senha, telefone, cpf, perfil, ativo)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (nome, email, senha, telefone, cpf, perfil, ativo))
    except sqlite3.IntegrityError:
        cursor.execute("""
            INSERT INTO pessoas (nome, email, senha, telefone, cpf, perfil, ativo)
            VALUES (?, NULL, ?, ?, ?, ?, ?)
        """, (nome, senha, telefone, cpf, perfil, ativo))
    return cursor.lastrowid


def _registrar_papel_pessoa(cursor, id_pessoa, perfil):
    perfil_normalizado = (perfil or '').lower()
    if perfil_normalizado in ('admin', 'administrador'):
        cursor.execute("INSERT OR IGNORE INTO administradores (id_pessoa) VALUES (?)", (id_pessoa,))
    elif perfil_normalizado in ('recepcionista', 'recepcao'):
        cursor.execute("INSERT OR IGNORE INTO recepcionistas (id_pessoa) VALUES (?)", (id_pessoa,))


def _novo_id_cliente(cursor):
    cursor.execute("SELECT COALESCE(MAX(id_cliente), 0) + 1 FROM clientes")
    return cursor.fetchone()[0]


def _cpf_por_id_cliente(cursor, id_cliente):
    cursor.execute("SELECT cpf FROM clientes WHERE id_cliente = ? AND ativo = 1", (id_cliente,))
    row = cursor.fetchone()
    return row[0] if row else None


def _id_cliente_por_cpf(cursor, cpf):
    cursor.execute("SELECT id_cliente FROM clientes WHERE cpf = ?", (cpf,))
    row = cursor.fetchone()
    return row[0] if row else None


def _servico_agendamento(cursor, id_agendamento):
    cursor.execute("SELECT id_servico FROM agendamento_servico WHERE id_agendamento = ? ORDER BY id_servico LIMIT 1", (id_agendamento,))
    row = cursor.fetchone()
    return row[0] if row else None


def _registrar_historico(cursor, cpf_cliente, descricao='', status='', valor=0):
    if not cpf_cliente:
        return None
    cursor.execute("""
        INSERT INTO historicos (cpf_cliente, descricao, status, valor, data_registro)
        VALUES (?, ?, ?, ?, ?)
    """, (cpf_cliente, descricao, status, valor or 0, _agora()))
    return cursor.lastrowid


def _popular_usuarios_padrao(cursor):
    usuarios = [
        ("Administrador", "admin@barbearia.com", "123", "admin"),
        ("Recepcionista", "recepcao@barbearia.com", "123", "recepcionista"),
        ("Barbeiro", "barbeiro@barbearia.com", "123", "profissional"),
    ]
    for nome, email, senha, perfil in usuarios:
        id_pessoa = _upsert_pessoa(cursor, nome, email, senha, None, None, perfil, 1)
        _registrar_papel_pessoa(cursor, id_pessoa, perfil)
        cursor.execute("""
            INSERT INTO usuarios (id_pessoa, email, senha, perfil, ativo)
            VALUES (?, ?, ?, ?, 1)
            ON CONFLICT(email) DO UPDATE SET
                id_pessoa = excluded.id_pessoa,
                senha = excluded.senha,
                perfil = excluded.perfil,
                ativo = 1
        """, (id_pessoa, email, senha, perfil))


def criar_tabelas():
    precisa_migrar = False
    if os.path.exists(DB_NAME):
        banco_tmp = conectar_banco()
        cursor_tmp = banco_tmp.cursor()
        precisa_migrar = not _schema_modelo_ok(cursor_tmp)
        banco_tmp.close()
        if precisa_migrar:
            _migrar_banco_existente()

    banco = conectar_banco()
    cursor = banco.cursor()
    _criar_schema(cursor)
    _popular_usuarios_padrao(cursor)
    _sincronizar_papeis(cursor)
    banco.commit()
    banco.close()


def _sincronizar_papeis(cursor):
    cursor.execute("SELECT id_pessoa, perfil FROM pessoas WHERE ativo = 1")
    for id_pessoa, perfil in cursor.fetchall():
        _registrar_papel_pessoa(cursor, id_pessoa, perfil)

    cursor.execute("""
        SELECT pr.id_profissional, pr.id_pessoa
        FROM profissionais pr
        JOIN pessoas p ON p.id_pessoa = pr.id_pessoa
        WHERE pr.ativo = 1
    """)
    for _, id_pessoa in cursor.fetchall():
        cursor.execute("UPDATE pessoas SET perfil = 'profissional', ativo = 1 WHERE id_pessoa = ?", (id_pessoa,))


def _migrar_banco_existente():
    antigo = sqlite3.connect(DB_NAME)
    antigo.row_factory = sqlite3.Row
    cur = antigo.cursor()

    pessoas_old = _safe_select(cur, "SELECT * FROM pessoas")
    usuarios_old = _safe_select(cur, "SELECT * FROM usuarios")
    clientes_old = _safe_select(cur, "SELECT * FROM clientes")
    profissionais_old = _safe_select(cur, "SELECT * FROM profissionais")
    servicos_old = _safe_select(cur, "SELECT * FROM servicos")
    descontos_old = _safe_select(cur, "SELECT * FROM descontos")
    agendamentos_old = _safe_select(cur, "SELECT * FROM agendamentos")
    atendimentos_old = _safe_select(cur, "SELECT * FROM atendimentos")
    pagamentos_old = _safe_select(cur, "SELECT * FROM pagamentos")
    recibos_old = _safe_select(cur, "SELECT * FROM recibos")
    backups_old = _safe_select(cur, "SELECT * FROM backups")
    historicos_old = _safe_select(cur, "SELECT * FROM historicos")
    antigo.close()

    backup_nome = f"barbearia_antes_modelo_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    if os.path.exists(DB_NAME):
        shutil.copyfile(DB_NAME, backup_nome)
        os.remove(DB_NAME)

    banco = conectar_banco()
    cursor = banco.cursor()
    _criar_schema(cursor)

    def get(row, *names, default=None):
        for name in names:
            try:
                return row[name]
            except Exception:
                continue
        return default

    for row in pessoas_old:
        id_pessoa = get(row, 'id_pessoa', 'id')
        nome = get(row, 'nome', default='Pessoa')
        email = get(row, 'email')
        senha = get(row, 'senha')
        telefone = get(row, 'telefone')
        cpf = get(row, 'cpf')
        perfil = get(row, 'perfil', default='cliente')
        ativo = get(row, 'ativo', default=1)
        try:
            cursor.execute("""
                INSERT OR IGNORE INTO pessoas (id_pessoa, nome, email, senha, telefone, cpf, perfil, ativo)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (id_pessoa, nome, email, senha, telefone, cpf, perfil, ativo))
            _registrar_papel_pessoa(cursor, id_pessoa, perfil)
        except sqlite3.IntegrityError:
            _upsert_pessoa(cursor, nome, email, senha, telefone, cpf, perfil, ativo)

    for row in usuarios_old:
        nome = get(row, 'nome', default=get(row, 'email', default='Usuário'))
        email = get(row, 'email')
        senha = get(row, 'senha')
        perfil = get(row, 'perfil', default='admin')
        ativo = get(row, 'ativo', default=1)
        id_pessoa = _upsert_pessoa(cursor, nome, email, senha, None, None, perfil, ativo)
        _registrar_papel_pessoa(cursor, id_pessoa, perfil)
        cursor.execute("""
            INSERT OR REPLACE INTO usuarios (id_pessoa, email, senha, perfil, ativo)
            VALUES (?, ?, ?, ?, ?)
        """, (id_pessoa, email, senha, perfil, ativo))

    cliente_id_to_cpf = {}
    for row in clientes_old:
        id_cliente = get(row, 'id_cliente', 'id')
        nome = get(row, 'nome', 'nomeCliente', default='Cliente')
        cpf = get(row, 'cpf', 'CPF', default=f"SEMCPF{id_cliente or random.randint(1000,9999)}")
        telefone = get(row, 'telefone', 'telefoneCliente')
        email = get(row, 'email')
        ativo = get(row, 'ativo', default=1)
        id_pessoa = _upsert_pessoa(cursor, nome, email, None, telefone, cpf, 'cliente', ativo)
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO clientes (cpf, id_pessoa, id_cliente, ativo)
                VALUES (?, ?, ?, ?)
            """, (cpf, id_pessoa, id_cliente, ativo))
            cliente_id_to_cpf[id_cliente] = cpf
        except sqlite3.IntegrityError:
            cursor.execute("SELECT id_cliente FROM clientes WHERE cpf = ?", (cpf,))
            existente = cursor.fetchone()
            cliente_id_to_cpf[id_cliente] = cpf
            if not existente:
                cursor.execute("INSERT OR IGNORE INTO clientes (cpf, id_pessoa, id_cliente, ativo) VALUES (?, ?, ?, ?)", (cpf, id_pessoa, id_cliente, ativo))

    profissional_old_to_new = {}
    for row in profissionais_old:
        id_prof = get(row, 'id_profissional', 'id')
        nome = get(row, 'nome', default='Profissional')
        cpf = get(row, 'cpf')
        email = get(row, 'email')
        telefone = get(row, 'telefone')
        cargo = get(row, 'cargo')
        esp = get(row, 'especialidade')
        ativo = get(row, 'ativo', default=1)
        id_pessoa = _upsert_pessoa(cursor, nome, email, None, telefone, cpf, 'profissional', ativo)
        try:
            cursor.execute("""
                INSERT OR REPLACE INTO profissionais (id_profissional, id_pessoa, cargo, especialidade, ativo)
                VALUES (?, ?, ?, ?, ?)
            """, (id_prof, id_pessoa, cargo, esp, ativo))
            profissional_old_to_new[id_prof] = id_prof
        except sqlite3.IntegrityError:
            cursor.execute("SELECT id_profissional FROM profissionais WHERE id_pessoa = ?", (id_pessoa,))
            r = cursor.fetchone()
            profissional_old_to_new[id_prof] = r[0] if r else id_prof

    servico_old_to_new = {}
    for row in servicos_old:
        id_serv = get(row, 'id_servico', 'id')
        nome = get(row, 'nome_servico', 'nome', default='Serviço')
        desc = get(row, 'descricao')
        valor = get(row, 'valor', default=0)
        ativo = get(row, 'ativo', default=1)
        cursor.execute("""
            INSERT OR REPLACE INTO servicos (id_servico, nome_servico, descricao, valor, ativo)
            VALUES (?, ?, ?, ?, ?)
        """, (id_serv, nome, desc, valor, ativo))
        servico_old_to_new[id_serv] = id_serv

    desconto_id_to_codigo = {}
    for row in descontos_old:
        codigo = get(row, 'codigo_desconto', 'codigo', default=None)
        if not codigo:
            codigo = f"DESC{get(row, 'id', default=random.randint(1000,9999))}"
        desconto_id_to_codigo[get(row, 'id', default=codigo)] = codigo
        cursor.execute("""
            INSERT OR REPLACE INTO descontos (codigo_desconto, porcentagem, valor_final, descricao_desconto, ativo)
            VALUES (?, ?, ?, ?, ?)
        """, (codigo, get(row, 'porcentagem', default=0), get(row, 'valor_final', default=0), get(row, 'descricao_desconto', 'descricao'), get(row, 'ativo', default=1)))

    agendamento_id_to_cpf = {}
    agendamento_id_to_serv = {}
    for row in agendamentos_old:
        id_ag = get(row, 'id_agendamento', 'id')
        id_cli = get(row, 'cliente_id')
        cpf_cli = get(row, 'cpf_cliente', 'CPF_Cliente', default=cliente_id_to_cpf.get(id_cli))
        id_prof = get(row, 'id_profissional', 'profissional_id')
        id_prof = profissional_old_to_new.get(id_prof, id_prof)
        id_serv = get(row, 'id_servico', 'servico_id')
        id_serv = servico_old_to_new.get(id_serv, id_serv)
        if not cpf_cli or not id_prof:
            continue
        cursor.execute("""
            INSERT OR REPLACE INTO agendamentos (id_agendamento, data, horario, status, id_profissional, cpf_cliente, observacoes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (id_ag, get(row, 'data', default=_hoje()), get(row, 'horario', default=''), get(row, 'status', default='Agendado'), id_prof, cpf_cli, get(row, 'observacoes')))
        if id_serv:
            cursor.execute("INSERT OR IGNORE INTO agendamento_servico (id_agendamento, id_servico) VALUES (?, ?)", (id_ag, id_serv))
        agendamento_id_to_cpf[id_ag] = cpf_cli
        agendamento_id_to_serv[id_ag] = id_serv

    hist_old_to_new = {}
    for row in historicos_old:
        id_hist = get(row, 'id_historico', 'id')
        cpf_cli = get(row, 'cpf_cliente')
        if not cpf_cli:
            cli_id = get(row, 'cliente_id')
            cpf_cli = cliente_id_to_cpf.get(cli_id)
        if not cpf_cli:
            continue
        cursor.execute("""
            INSERT OR REPLACE INTO historicos (id_historico, cpf_cliente, descricao, status, valor, data_registro)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (id_hist, cpf_cli, get(row, 'descricao'), get(row, 'status'), get(row, 'valor', default=0), get(row, 'data_registro', default=_agora())))
        hist_old_to_new[id_hist] = id_hist

    atendimento_old_to_new = {}
    for row in atendimentos_old:
        id_at = get(row, 'id_atendimento', 'id')
        id_ag = get(row, 'id_agendamento', 'agendamento_id')
        cpf_cli = agendamento_id_to_cpf.get(id_ag)
        if not cpf_cli:
            continue
        valor = get(row, 'valor', 'valor_final', default=0) or 0
        status = get(row, 'status', default='Em Andamento')
        obs = get(row, 'observacao', 'observacoes')
        id_hist = get(row, 'id_historico') or _registrar_historico(cursor, cpf_cli, 'Histórico do atendimento', status, valor)
        cursor.execute("""
            INSERT OR REPLACE INTO atendimentos (id_atendimento, id_agendamento, id_historico, status, valor, valor_final, observacao, data_atendimento)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (id_at, id_ag, id_hist, status, valor, valor, obs, get(row, 'data_atendimento')))
        id_serv = get(row, 'id_servico', 'servico_id', default=agendamento_id_to_serv.get(id_ag))
        if id_serv:
            cursor.execute("INSERT OR IGNORE INTO servico_atendimento (id_servico, id_atendimento) VALUES (?, ?)", (id_serv, id_at))
        atendimento_old_to_new[id_at] = id_at

    pagamento_id_to_new = {}
    for row in pagamentos_old:
        id_pg = get(row, 'id_pagamento', 'id')
        id_at = get(row, 'id_atendimento', 'atendimento_id')
        codigo_desc = get(row, 'codigo_desconto')
        if not codigo_desc:
            codigo_desc = desconto_id_to_codigo.get(get(row, 'desconto_id'))
        cursor.execute("""
            INSERT OR REPLACE INTO pagamentos (id_pagamento, valor_pago, data_pagamento, forma_pagamento, id_atendimento, codigo_desconto, valor_desconto)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (id_pg, get(row, 'valor_pago', default=0), get(row, 'data_pagamento', default=_agora()), get(row, 'forma_pagamento', default=''), id_at, codigo_desc, get(row, 'valor_desconto', default=0)))
        pagamento_id_to_new[id_pg] = id_pg

    for row in recibos_old:
        cursor.execute("""
            INSERT OR REPLACE INTO recibos (id_recibo, id_pagamento, caminho_arquivo, data_emissao)
            VALUES (?, ?, ?, ?)
        """, (get(row, 'id_recibo', 'id'), get(row, 'id_pagamento', 'pagamento_id'), get(row, 'caminho_arquivo'), get(row, 'data_emissao', default=_agora())))

    for row in backups_old:
        caminho = get(row, 'caminho_arquivo', default='')
        nome = get(row, 'nome_arquivo', default=os.path.basename(caminho) or 'backup.db')
        cursor.execute("""
            INSERT OR REPLACE INTO backups (id_backup, nome_arquivo, data_backup, caminho_arquivo, status_arquivo, id_profissional)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (get(row, 'id_backup', 'id'), nome, get(row, 'data_backup', default=_agora()), caminho, get(row, 'status_arquivo', default='Concluído'), get(row, 'id_profissional')))

    _popular_usuarios_padrao(cursor)
    banco.commit()
    banco.close()



def verificar_login(email, senha):
    banco = conectar_banco()
    cursor = banco.cursor()
    cursor.execute("""
        SELECT id_pessoa, nome, email, perfil
        FROM pessoas
        WHERE email = ? AND senha = ? AND ativo = 1
    """, (email, senha))
    usuario = cursor.fetchone()
    banco.close()
    if usuario:
        id_pessoa, nome, email_usuario, perfil = usuario
        try:
            from sessao import sessao
            sessao.iniciar(id_pessoa, nome, email_usuario, perfil)
        except Exception:
            pass
        return id_pessoa, email_usuario, perfil
    return None



def cadastrar_servico(nome, descricao, valor):
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("INSERT INTO servicos (nome_servico, descricao, valor, ativo) VALUES (?, ?, ?, 1)", (nome, descricao, valor))
    banco.commit(); banco.close()


def listar_servicos():
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("SELECT id_servico, nome_servico, descricao, valor FROM servicos WHERE ativo = 1 ORDER BY nome_servico")
    dados = cursor.fetchall(); banco.close(); return dados


def atualizar_servico(id_servico, nome, descricao, valor):
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("UPDATE servicos SET nome_servico=?, descricao=?, valor=? WHERE id_servico=?", (nome, descricao, valor, id_servico))
    banco.commit(); banco.close()


def excluir_servico(id_servico):
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("UPDATE servicos SET ativo = 0 WHERE id_servico = ?", (id_servico,))
    banco.commit(); banco.close()



def cadastrar_profissional(nome, cpf, email, tel, cargo, esp):
    banco = conectar_banco(); cursor = banco.cursor()
    id_pessoa = _upsert_pessoa(cursor, nome, email, None, tel, cpf, 'profissional', 1)
    cursor.execute("""
        INSERT INTO profissionais (id_pessoa, cargo, especialidade, ativo)
        VALUES (?, ?, ?, 1)
    """, (id_pessoa, cargo, esp))
    banco.commit(); banco.close()


def listar_profissionais():
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("""
        SELECT pr.id_profissional, p.nome, COALESCE(p.cpf, ''), COALESCE(p.email, ''),
               COALESCE(p.telefone, ''), COALESCE(pr.cargo, ''), COALESCE(pr.especialidade, '')
        FROM profissionais pr
        JOIN pessoas p ON p.id_pessoa = pr.id_pessoa
        WHERE pr.ativo = 1 AND p.ativo = 1
        ORDER BY p.nome
    """)
    dados = cursor.fetchall(); banco.close(); return dados


def get_or_create_profissional_by_email(email):
    if not email:
        return None
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("""
        SELECT pr.id_profissional
        FROM profissionais pr
        JOIN pessoas p ON p.id_pessoa = pr.id_pessoa
        WHERE p.email = ? AND pr.ativo = 1 AND p.ativo = 1
    """, (email,))
    row = cursor.fetchone()
    if row:
        banco.close(); return row[0]

    cursor.execute("SELECT nome, senha FROM pessoas WHERE email = ? AND perfil IN ('profissional','barbeiro')", (email,))
    pessoa = cursor.fetchone()
    if not pessoa:
        banco.close(); return None

    nome, _ = pessoa
    cpf = f"AUTO{int(datetime.now().timestamp())}{random.randint(1000,9999)}"
    id_pessoa = _upsert_pessoa(cursor, nome, email, None, '', cpf, 'profissional', 1)
    cursor.execute("INSERT INTO profissionais (id_pessoa, cargo, especialidade, ativo) VALUES (?, 'Barbeiro', '', 1)", (id_pessoa,))
    id_prof = cursor.lastrowid
    banco.commit(); banco.close(); return id_prof


def atualizar_profissional(id_profissional, nome, cpf, email, telefone, cargo, especialidade):
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("SELECT id_pessoa FROM profissionais WHERE id_profissional = ?", (id_profissional,))
    row = cursor.fetchone()
    if not row:
        banco.close(); return
    id_pessoa = row[0]
    cursor.execute("""
        UPDATE pessoas SET nome=?, cpf=?, email=?, telefone=?, perfil='profissional' WHERE id_pessoa=?
    """, (nome, cpf, email, telefone, id_pessoa))
    cursor.execute("UPDATE profissionais SET cargo=?, especialidade=? WHERE id_profissional=?", (cargo, especialidade, id_profissional))
    banco.commit(); banco.close()


def excluir_profissional(id_profissional):
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("UPDATE profissionais SET ativo = 0 WHERE id_profissional = ?", (id_profissional,))
    cursor.execute("SELECT id_pessoa FROM profissionais WHERE id_profissional = ?", (id_profissional,))
    row = cursor.fetchone()
    if row:
        cursor.execute("UPDATE pessoas SET ativo = 0 WHERE id_pessoa = ?", (row[0],))
    banco.commit(); banco.close()



def cadastrar_desconto(codigo, porcentagem, descricao):
    codigo = (codigo or '').upper().strip()
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("SELECT ativo FROM descontos WHERE codigo_desconto = ?", (codigo,))
    existente = cursor.fetchone()
    if existente:
        if existente[0] == 0:
            cursor.execute("UPDATE descontos SET porcentagem=?, descricao_desconto=?, ativo=1 WHERE codigo_desconto=?", (porcentagem, descricao, codigo))
            banco.commit(); banco.close(); return True
        banco.close(); return False
    cursor.execute("""
        INSERT INTO descontos (codigo_desconto, porcentagem, valor_final, descricao_desconto, ativo)
        VALUES (?, ?, 0, ?, 1)
    """, (codigo, porcentagem, descricao))
    banco.commit(); banco.close(); return True


def listar_descontos():
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("SELECT codigo_desconto, codigo_desconto, porcentagem, descricao_desconto FROM descontos WHERE ativo = 1 ORDER BY codigo_desconto")
    dados = cursor.fetchall(); banco.close(); return dados


def buscar_desconto_por_codigo(codigo):
    if not codigo:
        return None
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("SELECT codigo_desconto, codigo_desconto, porcentagem, descricao_desconto FROM descontos WHERE codigo_desconto = ? AND ativo = 1", (codigo.upper(),))
    dado = cursor.fetchone(); banco.close(); return dado


def atualizar_desconto(id_desconto, codigo, porcentagem, descricao):
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("UPDATE descontos SET codigo_desconto=?, porcentagem=?, descricao_desconto=? WHERE codigo_desconto=?", (codigo.upper(), porcentagem, descricao, id_desconto))
    banco.commit(); banco.close()


def excluir_desconto(id_desconto):
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("UPDATE descontos SET ativo = 0 WHERE codigo_desconto = ?", (id_desconto,))
    banco.commit(); banco.close()



def cadastrar_cliente(nome, cpf, telefone, email=""):
    banco = conectar_banco(); cursor = banco.cursor()
    id_pessoa = _upsert_pessoa(cursor, nome, email, None, telefone, cpf, 'cliente', 1)
    id_cliente = _novo_id_cliente(cursor)
    cursor.execute("""
        INSERT INTO clientes (cpf, id_pessoa, id_cliente, ativo)
        VALUES (?, ?, ?, 1)
    """, (cpf, id_pessoa, id_cliente))
    banco.commit(); banco.close()


def cpf_cliente_existe(cpf, ignorar_id=None):
    banco = conectar_banco(); cursor = banco.cursor()
    sql = "SELECT id_cliente FROM clientes WHERE cpf = ? AND ativo = 1"
    params = [cpf]
    if ignorar_id is not None:
        sql += " AND id_cliente <> ?"
        params.append(ignorar_id)
    cursor.execute(sql, params)
    existe = cursor.fetchone() is not None
    banco.close(); return existe


def listar_clientes():
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("""
        SELECT c.id_cliente, p.nome, c.cpf, COALESCE(p.telefone, ''), COALESCE(p.email, '')
        FROM clientes c
        JOIN pessoas p ON p.id_pessoa = c.id_pessoa
        WHERE c.ativo = 1 AND p.ativo = 1
        ORDER BY p.nome
    """)
    dados = cursor.fetchall(); banco.close(); return dados


def atualizar_cliente(id_cliente, nome, cpf, telefone, email):
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("SELECT cpf, id_pessoa FROM clientes WHERE id_cliente = ?", (id_cliente,))
    row = cursor.fetchone()
    if not row:
        banco.close(); return
    cpf_antigo, id_pessoa = row
    cursor.execute("UPDATE pessoas SET nome=?, cpf=?, telefone=?, email=? WHERE id_pessoa=?", (nome, cpf, telefone, email, id_pessoa))
    cursor.execute("UPDATE clientes SET cpf=? WHERE id_cliente=?", (cpf, id_cliente))
    cursor.execute("UPDATE agendamentos SET cpf_cliente=? WHERE cpf_cliente=?", (cpf, cpf_antigo))
    cursor.execute("UPDATE historicos SET cpf_cliente=? WHERE cpf_cliente=?", (cpf, cpf_antigo))
    banco.commit(); banco.close()


def excluir_cliente(id_cliente):
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("UPDATE clientes SET ativo = 0 WHERE id_cliente = ?", (id_cliente,))
    cursor.execute("SELECT id_pessoa FROM clientes WHERE id_cliente = ?", (id_cliente,))
    row = cursor.fetchone()
    if row:
        cursor.execute("UPDATE pessoas SET ativo = 0 WHERE id_pessoa = ?", (row[0],))
    banco.commit(); banco.close()



def cadastrar_agendamento(cliente_id, profissional_id, servico_id, data, horario, observacoes=""):
    banco = conectar_banco(); cursor = banco.cursor()
    cpf_cliente = _cpf_por_id_cliente(cursor, cliente_id)
    if not cpf_cliente:
        banco.close(); raise ValueError("Cliente não encontrado.")
    cursor.execute("""
        INSERT INTO agendamentos (data, horario, status, id_profissional, cpf_cliente, observacoes)
        VALUES (?, ?, 'Agendado', ?, ?, ?)
    """, (data, horario, profissional_id, cpf_cliente, observacoes))
    id_agendamento = cursor.lastrowid
    cursor.execute("INSERT INTO agendamento_servico (id_agendamento, id_servico) VALUES (?, ?)", (id_agendamento, servico_id))
    _registrar_historico(cursor, cpf_cliente, 'Agendamento registrado', 'Agendado', 0)
    banco.commit(); banco.close()


def profissional_tem_agendamento(profissional_id, data, horario):
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("""
        SELECT id_agendamento FROM agendamentos
        WHERE id_profissional = ? AND data = ? AND horario = ?
          AND status IN ('Agendado', 'Em Andamento')
        LIMIT 1
    """, (profissional_id, data, horario))
    ocupado = cursor.fetchone() is not None
    banco.close(); return ocupado


def listar_agendamentos(status=None):
    banco = conectar_banco(); cursor = banco.cursor()
    sql = """
        SELECT a.id_agendamento,
               pc.nome AS cliente,
               pp.nome AS profissional,
               s.nome_servico,
               a.data,
               a.horario,
               a.status,
               s.id_servico,
               pr.id_profissional,
               c.id_cliente
        FROM agendamentos a
        JOIN clientes c ON c.cpf = a.cpf_cliente
        JOIN pessoas pc ON pc.id_pessoa = c.id_pessoa
        JOIN profissionais pr ON pr.id_profissional = a.id_profissional
        JOIN pessoas pp ON pp.id_pessoa = pr.id_pessoa
        JOIN agendamento_servico ags ON ags.id_agendamento = a.id_agendamento
        JOIN servicos s ON s.id_servico = ags.id_servico
    """
    params = []
    if status:
        sql += " WHERE a.status = ?"
        params.append(status)
    sql += " ORDER BY a.id_agendamento DESC"
    cursor.execute(sql, params)
    dados = cursor.fetchall(); banco.close(); return dados


def contar_agendamentos(status=None):
    banco = conectar_banco(); cursor = banco.cursor()
    sql = "SELECT COUNT(id_agendamento) FROM agendamentos"
    params = []
    if status:
        sql += " WHERE status = ?"
        params.append(status)
    cursor.execute(sql, params)
    total = cursor.fetchone()[0]
    banco.close(); return total or 0


def listar_fila_agendamentos():
    return listar_agendamentos("Agendado")


def cancelar_agendamento(id_agendamento):
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("UPDATE agendamentos SET status = 'Cancelado' WHERE id_agendamento = ?", (id_agendamento,))
    cursor.execute("SELECT cpf_cliente FROM agendamentos WHERE id_agendamento = ?", (id_agendamento,))
    row = cursor.fetchone()
    if row:
        _registrar_historico(cursor, row[0], 'Agendamento cancelado', 'Cancelado', 0)
    banco.commit(); banco.close()


def iniciar_atendimento_recepcao(id_agendamento, id_servico, id_profissional):
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("UPDATE agendamentos SET status = 'Em Andamento' WHERE id_agendamento = ?", (id_agendamento,))
    cursor.execute("SELECT id_atendimento FROM atendimentos WHERE id_agendamento = ?", (id_agendamento,))
    row_at = cursor.fetchone()
    cursor.execute("SELECT cpf_cliente FROM agendamentos WHERE id_agendamento = ?", (id_agendamento,))
    row_ag = cursor.fetchone()
    cpf_cliente = row_ag[0] if row_ag else None
    id_hist = _registrar_historico(cursor, cpf_cliente, 'Atendimento iniciado', 'Em Andamento', 0)
    if row_at is None:
        cursor.execute("""
            INSERT INTO atendimentos (id_agendamento, id_historico, status, valor, valor_final, observacao, data_atendimento)
            VALUES (?, ?, 'Em Andamento', 0, 0, '', ?)
        """, (id_agendamento, id_hist, _agora()))
        id_atendimento = cursor.lastrowid
    else:
        id_atendimento = row_at[0]
        cursor.execute("UPDATE atendimentos SET status='Em Andamento', id_historico=COALESCE(id_historico, ?) WHERE id_atendimento=?", (id_hist, id_atendimento))
    cursor.execute("INSERT OR IGNORE INTO servico_atendimento (id_servico, id_atendimento) VALUES (?, ?)", (id_servico, id_atendimento))
    banco.commit(); banco.close()



def listar_atendimentos_barbeiro():
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("""
        SELECT at.id_atendimento, pc.nome, s.nome_servico, a.horario, s.valor, pp.nome
        FROM atendimentos at
        JOIN agendamentos a ON at.id_agendamento = a.id_agendamento
        JOIN clientes c ON c.cpf = a.cpf_cliente
        JOIN pessoas pc ON pc.id_pessoa = c.id_pessoa
        JOIN profissionais pr ON pr.id_profissional = a.id_profissional
        JOIN pessoas pp ON pp.id_pessoa = pr.id_pessoa
        JOIN servico_atendimento sat ON sat.id_atendimento = at.id_atendimento
        JOIN servicos s ON s.id_servico = sat.id_servico
        WHERE at.status = 'Em Andamento'
        ORDER BY a.horario
    """)
    dados = cursor.fetchall(); banco.close(); return dados


def finalizar_atendimento_barbeiro(id_atendimento, valor_final, observacoes):
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("""
        UPDATE atendimentos
           SET status = 'Concluído', valor = ?, valor_final = ?, observacao = ?, data_atendimento = ?
         WHERE id_atendimento = ?
    """, (valor_final, valor_final, observacoes, _agora(), id_atendimento))
    cursor.execute("""
        UPDATE agendamentos SET status = 'Concluído'
        WHERE id_agendamento = (SELECT id_agendamento FROM atendimentos WHERE id_atendimento = ?)
    """, (id_atendimento,))
    cursor.execute("""
        SELECT a.cpf_cliente
        FROM atendimentos at
        JOIN agendamentos a ON a.id_agendamento = at.id_agendamento
        WHERE at.id_atendimento = ?
    """, (id_atendimento,))
    row = cursor.fetchone()
    if row:
        _registrar_historico(cursor, row[0], 'Atendimento concluído pelo profissional', 'Concluído', valor_final)
    banco.commit(); banco.close()


def listar_caixa_pendente():
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("""
        SELECT at.id_atendimento, pc.nome, s.nome_servico, at.valor_final, pp.nome
        FROM atendimentos at
        JOIN agendamentos a ON at.id_agendamento = a.id_agendamento
        JOIN clientes c ON c.cpf = a.cpf_cliente
        JOIN pessoas pc ON pc.id_pessoa = c.id_pessoa
        JOIN profissionais pr ON pr.id_profissional = a.id_profissional
        JOIN pessoas pp ON pp.id_pessoa = pr.id_pessoa
        JOIN servico_atendimento sat ON sat.id_atendimento = at.id_atendimento
        JOIN servicos s ON s.id_servico = sat.id_servico
        WHERE at.status = 'Concluído'
          AND at.id_atendimento NOT IN (SELECT id_atendimento FROM pagamentos)
        ORDER BY at.id_atendimento DESC
    """)
    dados = cursor.fetchall(); banco.close(); return dados


def listar_atendimentos_concluidos():
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("""
        SELECT at.id_atendimento, pc.nome, s.nome_servico, pp.nome, at.valor_final, at.data_atendimento, at.observacao
        FROM atendimentos at
        JOIN agendamentos a ON at.id_agendamento = a.id_agendamento
        JOIN clientes c ON c.cpf = a.cpf_cliente
        JOIN pessoas pc ON pc.id_pessoa = c.id_pessoa
        JOIN profissionais pr ON pr.id_profissional = a.id_profissional
        JOIN pessoas pp ON pp.id_pessoa = pr.id_pessoa
        JOIN servico_atendimento sat ON sat.id_atendimento = at.id_atendimento
        JOIN servicos s ON s.id_servico = sat.id_servico
        WHERE at.status = 'Concluído'
        ORDER BY at.id_atendimento DESC
    """)
    dados = cursor.fetchall(); banco.close(); return dados



def registrar_pagamento(id_atendimento, valor_pago, forma_pagto, codigo_desconto=""):
    banco = conectar_banco(); cursor = banco.cursor()
    codigo_desconto = (codigo_desconto or '').upper().strip() or None
    valor_desconto = 0.0
    if codigo_desconto:
        cursor.execute("SELECT porcentagem FROM descontos WHERE codigo_desconto = ? AND ativo = 1", (codigo_desconto,))
        desc = cursor.fetchone()
        if desc:
            valor_desconto = round(valor_pago * (desc[0] / 100), 2)
            valor_pago = round(valor_pago - valor_desconto, 2)
        else:
            codigo_desconto = None

    data_pagamento = _agora()
    cursor.execute("""
        INSERT INTO pagamentos (valor_pago, data_pagamento, forma_pagamento, id_atendimento, codigo_desconto, valor_desconto)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (valor_pago, data_pagamento, forma_pagto, id_atendimento, codigo_desconto, valor_desconto))
    id_pagamento = cursor.lastrowid

    cursor.execute("""
        SELECT pc.nome, c.cpf, s.nome_servico, pp.nome, a.data, a.horario, a.cpf_cliente
        FROM atendimentos at
        JOIN agendamentos a ON at.id_agendamento = a.id_agendamento
        JOIN clientes c ON c.cpf = a.cpf_cliente
        JOIN pessoas pc ON pc.id_pessoa = c.id_pessoa
        JOIN profissionais pr ON pr.id_profissional = a.id_profissional
        JOIN pessoas pp ON pp.id_pessoa = pr.id_pessoa
        JOIN servico_atendimento sat ON sat.id_atendimento = at.id_atendimento
        JOIN servicos s ON s.id_servico = sat.id_servico
        WHERE at.id_atendimento = ?
    """, (id_atendimento,))
    cliente, cpf, servico, profissional, data_ag, hora_ag, cpf_cliente = cursor.fetchone()

    if not os.path.exists("recibos"):
        os.makedirs("recibos")
    nome_arquivo = f"recibo_{cliente.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
    caminho_recibo = os.path.join("recibos", nome_arquivo)
    conteudo_recibo = f"""
========================================
          BARBEARIA IMPERIAL
          RECIBO DE PAGAMENTO
========================================
Data de Emissão: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}

Cliente: {cliente}
CPF: {cpf}
Profissional: {profissional}
Serviço: {servico}
Data/Hora Agendada: {data_ag} às {hora_ag}

Forma de Pagamento: {forma_pagto}
Desconto Aplicado: R$ {valor_desconto:.2f}
Valor Total Pago: R$ {valor_pago:.2f}

========================================
Obrigado pela preferência! Volte sempre!
========================================
"""
    with open(caminho_recibo, "w", encoding="utf-8") as arquivo:
        arquivo.write(conteudo_recibo)

    cursor.execute("INSERT INTO recibos (id_pagamento, caminho_arquivo, data_emissao) VALUES (?, ?, ?)", (id_pagamento, caminho_recibo, data_pagamento))
    _registrar_historico(cursor, cpf_cliente, 'Pagamento registrado e recibo emitido', 'Finalizado e Pago', valor_pago)
    banco.commit(); banco.close()
    return caminho_recibo


def listar_pagamentos():
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("""
        SELECT pg.id_pagamento, pc.nome, s.nome_servico, pp.nome, pg.valor_pago,
               pg.forma_pagamento, pg.data_pagamento, COALESCE(pg.codigo_desconto, '')
        FROM pagamentos pg
        JOIN atendimentos at ON pg.id_atendimento = at.id_atendimento
        JOIN agendamentos a ON at.id_agendamento = a.id_agendamento
        JOIN clientes c ON c.cpf = a.cpf_cliente
        JOIN pessoas pc ON pc.id_pessoa = c.id_pessoa
        JOIN profissionais pr ON pr.id_profissional = a.id_profissional
        JOIN pessoas pp ON pp.id_pessoa = pr.id_pessoa
        JOIN servico_atendimento sat ON sat.id_atendimento = at.id_atendimento
        JOIN servicos s ON s.id_servico = sat.id_servico
        ORDER BY pg.id_pagamento DESC
    """)
    dados = cursor.fetchall(); banco.close(); return dados


def listar_pagamentos_com_recibos():
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("""
        SELECT pg.id_pagamento, pc.nome, s.nome_servico, pp.nome, pg.valor_pago,
               pg.forma_pagamento, pg.data_pagamento, COALESCE(pg.codigo_desconto, ''),
               COALESCE(r.caminho_arquivo, '')
        FROM pagamentos pg
        JOIN atendimentos at ON pg.id_atendimento = at.id_atendimento
        JOIN agendamentos a ON at.id_agendamento = a.id_agendamento
        JOIN clientes c ON c.cpf = a.cpf_cliente
        JOIN pessoas pc ON pc.id_pessoa = c.id_pessoa
        JOIN profissionais pr ON pr.id_profissional = a.id_profissional
        JOIN pessoas pp ON pp.id_pessoa = pr.id_pessoa
        JOIN servico_atendimento sat ON sat.id_atendimento = at.id_atendimento
        JOIN servicos s ON s.id_servico = sat.id_servico
        LEFT JOIN recibos r ON r.id_pagamento = pg.id_pagamento
        ORDER BY pg.id_pagamento DESC
    """)
    dados = cursor.fetchall(); banco.close(); return dados



def buscar_historico_cliente(cpf):
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("""
        SELECT h.data_registro, COALESCE(s.nome_servico, h.descricao, '-'), COALESCE(pp.nome, '-'),
               COALESCE(h.status, a.status, '-'), COALESCE(h.valor, at.valor_final, s.valor, 0)
        FROM historicos h
        LEFT JOIN agendamentos a ON a.cpf_cliente = h.cpf_cliente
        LEFT JOIN atendimentos at ON at.id_agendamento = a.id_agendamento
        LEFT JOIN profissionais pr ON pr.id_profissional = a.id_profissional
        LEFT JOIN pessoas pp ON pp.id_pessoa = pr.id_pessoa
        LEFT JOIN servico_atendimento sat ON sat.id_atendimento = at.id_atendimento
        LEFT JOIN agendamento_servico ags ON ags.id_agendamento = a.id_agendamento
        LEFT JOIN servicos s ON s.id_servico = COALESCE(sat.id_servico, ags.id_servico)
        WHERE h.cpf_cliente = ?
        GROUP BY h.id_historico
        ORDER BY h.id_historico DESC
    """, (cpf,))
    dados = cursor.fetchall(); banco.close(); return dados


def listar_historico_geral():
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("""
        SELECT pc.nome, c.cpf, COALESCE(s.nome_servico, '-'), COALESCE(pp.nome, '-'),
               h.data_registro, COALESCE(a.horario, ''), COALESCE(h.status, a.status, '-'), COALESCE(h.valor, at.valor_final, s.valor, 0)
        FROM historicos h
        JOIN clientes c ON c.cpf = h.cpf_cliente
        JOIN pessoas pc ON pc.id_pessoa = c.id_pessoa
        LEFT JOIN agendamentos a ON a.cpf_cliente = h.cpf_cliente
        LEFT JOIN atendimentos at ON at.id_agendamento = a.id_agendamento
        LEFT JOIN profissionais pr ON pr.id_profissional = a.id_profissional
        LEFT JOIN pessoas pp ON pp.id_pessoa = pr.id_pessoa
        LEFT JOIN servico_atendimento sat ON sat.id_atendimento = at.id_atendimento
        LEFT JOIN agendamento_servico ags ON ags.id_agendamento = a.id_agendamento
        LEFT JOIN servicos s ON s.id_servico = COALESCE(sat.id_servico, ags.id_servico)
        GROUP BY h.id_historico
        ORDER BY h.id_historico DESC
    """)
    dados = cursor.fetchall(); banco.close(); return dados



def obter_relatorio_faturamento():
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("SELECT COUNT(id_pagamento), COALESCE(SUM(valor_pago), 0) FROM pagamentos")
    total_pagamentos, faturamento = cursor.fetchone()
    cursor.execute("SELECT COUNT(cpf) FROM clientes WHERE ativo = 1")
    total_clientes = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(id_agendamento) FROM agendamentos WHERE status = 'Agendado'")
    agendados = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(id_atendimento) FROM atendimentos WHERE status = 'Concluído'")
    concluidos = cursor.fetchone()[0]
    banco.close(); return total_pagamentos or 0, faturamento or 0.0, total_clientes or 0, agendados or 0, concluidos or 0


def gerar_relatorio_faturamento(caminho_destino=None):
    try:
        total_pagamentos, faturamento, total_clientes, agendados, concluidos = obter_relatorio_faturamento()
        pagamentos = listar_pagamentos()
        if caminho_destino is None:
            if not os.path.exists("relatorios"):
                os.makedirs("relatorios")
            caminho_destino = os.path.join("relatorios", f"relatorio_faturamento_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt")
        linhas = [
            "========================================",
            "          BARBEARIA IMPERIAL",
            "       RELATORIO DE FATURAMENTO",
            "========================================",
            f"Gerado em: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}",
            "",
            "RESUMO",
            f"Total de pagamentos: {total_pagamentos}",
            f"Faturamento bruto: R$ {faturamento:.2f}",
            f"Clientes ativos: {total_clientes}",
            f"Agendamentos pendentes: {agendados}",
            f"Atendimentos concluidos: {concluidos}",
            "",
            "PAGAMENTOS",
        ]
        if pagamentos:
            for pagamento in pagamentos:
                _, cliente, servico, profissional, valor, forma, data_pagamento, desconto = pagamento
                desconto_txt = f" | Cupom: {desconto}" if desconto else ""
                linhas.append(f"{data_pagamento} | Cliente: {cliente} | Servico: {servico} | Profissional: {profissional} | Forma: {forma} | Valor: R$ {valor:.2f}{desconto_txt}")
        else:
            linhas.append("Nenhum pagamento registrado.")
        linhas.extend(["", "========================================"])
        with open(caminho_destino, "w", encoding="utf-8") as arquivo:
            arquivo.write("\n".join(linhas))
        return True, caminho_destino
    except Exception as e:
        return False, str(e)


def realizar_backup_seguranca(caminho_destino=None):
    try:
        criar_tabelas()
        data_hora = datetime.now().strftime("%Y%m%d_%H%M%S")
        if caminho_destino is None:
            if not os.path.exists("backups"):
                os.makedirs("backups")
            caminho_destino = os.path.join("backups", f"backup_barbearia_{data_hora}.db")
        origem = conectar_banco()
        destino = sqlite3.connect(caminho_destino)
        origem.backup(destino)
        destino.close(); origem.close()
        banco = conectar_banco(); cursor = banco.cursor()
        nome_arquivo = os.path.basename(caminho_destino)
        cursor.execute("""
            INSERT INTO backups (nome_arquivo, data_backup, caminho_arquivo, status_arquivo, id_profissional)
            VALUES (?, ?, ?, 'Concluído', NULL)
        """, (nome_arquivo, datetime.now().strftime("%d/%m/%Y %H:%M:%S"), caminho_destino))
        banco.commit(); banco.close()
        return True, caminho_destino
    except Exception as e:
        return False, str(e)


def listar_backups():
    banco = conectar_banco(); cursor = banco.cursor()
    cursor.execute("SELECT id_backup, caminho_arquivo, data_backup FROM backups ORDER BY id_backup DESC")
    dados = cursor.fetchall(); banco.close(); return dados

