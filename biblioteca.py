import psycopg2


def _query_table(table_name, host="localhost", port=5432, database="biblioteca", user="postgres", password="123"):
    """Helper genérico para consultar uma tabela.

    Retorna (columns, rows, error).
    """
    try:
        conn = psycopg2.connect(
            host=host,
            port=str(port),
            database=database,
            user=user,
            password=password,
        )
        cur = conn.cursor()
        cur.execute(f"SELECT * FROM {table_name};")
        rows = cur.fetchall()
        cols = [desc[0] for desc in cur.description] if cur.description else []
        cur.close()
        conn.close()
        return cols, rows, None
    except Exception as e:
        return [], [], str(e)


def get_materials(host="localhost", port=5432, database="biblioteca", user="postgres", password="123"):
    """Retorna (columns, rows, error) para a tabela 'material'."""
    return _query_table("material", host, port, database, user, password)


def get_pessoa(host="localhost", port=5432, database="biblioteca", user="postgres", password="123"):
    """Retorna (columns, rows, error) para a tabela 'pessoa'."""
    return _query_table("pessoa", host, port, database, user, password)


def get_acesso_digital(host="localhost", port=5432, database="biblioteca", user="postgres", password="123"):
    """Retorna (columns, rows, error) para a tabela 'acesso_digital'."""
    return _query_table("acesso_digital", host, port, database, user, password)


def get_administrador(host="localhost", port=5432, database="biblioteca", user="postgres", password="123"):
    """Retorna (columns, rows, error) para a tabela 'administrador'."""
    return _query_table("administrador", host, port, database, user, password)


def get_emprestimos(host="localhost", port=5432, database="biblioteca", user="postgres", password="123"):
    """Retorna (columns, rows, error) para a tabela 'emprestimos'."""
    return _query_table("emprestimos", host, port, database, user, password)


def insert_pessoa(cpf, nome, endereco, bairro, cidade, uf, cep, email, telefone, 
                  status_matricula='A', login=None, senha=None,
                  host="localhost", port=5432, database="biblioteca", user="postgres", password="123"):
    """Insere uma nova pessoa no banco.
    
    Campos obrigatórios: cpf, nome, endereco, bairro, cidade, uf, cep, email, telefone
    Campos opcionais: status_matricula (default 'A'), login, senha
    
    Retorna (success: bool, error_message: str or None)
    """
    try:
        conn = psycopg2.connect(
            host=host,
            port=str(port),
            database=database,
            user=user,
            password=password,
        )
        cur = conn.cursor()
        
        sql = """
            INSERT INTO Pessoa (cpf, nome, endereco, bairro, cidade, uf, cep, email, telefone, status_matricula, login, senha)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        
        cur.execute(sql, (cpf, nome, endereco, bairro, cidade, uf, cep, email, telefone, status_matricula, login, senha))
        conn.commit()
        
        cur.close()
        conn.close()
        return True, None
    except Exception as e:
        return False, str(e)


def get_pessoa_by_cpf(cpf, host="localhost", port=5432, database="biblioteca", user="postgres", password="123"):
    """Busca uma pessoa específica pelo CPF.
    
    Retorna (pessoa_data: dict or None, error: str or None)
    pessoa_data é um dicionário com as colunas como chaves
    """
    try:
        conn = psycopg2.connect(
            host=host,
            port=str(port),
            database=database,
            user=user,
            password=password,
        )
        cur = conn.cursor()
        cur.execute("SELECT * FROM Pessoa WHERE cpf = %s;", (cpf,))
        row = cur.fetchone()
        
        if row:
            cols = [desc[0] for desc in cur.description]
            pessoa_data = dict(zip(cols, row))
            cur.close()
            conn.close()
            return pessoa_data, None
        else:
            cur.close()
            conn.close()
            return None, "CPF não encontrado"
    except Exception as e:
        return None, str(e)


def update_pessoa(cpf, email=None, login=None, senha=None,
                  host="localhost", port=5432, database="biblioteca", user="postgres", password="123"):
    """Atualiza email, login e/ou senha de uma pessoa pelo CPF.
    
    Apenas os campos fornecidos (não None) serão atualizados.
    Retorna (success: bool, error_message: str or None)
    """
    try:
        conn = psycopg2.connect(
            host=host,
            port=str(port),
            database=database,
            user=user,
            password=password,
        )
        cur = conn.cursor()
        
        # Construir query dinamicamente apenas com campos fornecidos
        updates = []
        params = []
        
        if email is not None:
            updates.append("email = %s")
            params.append(email)
        
        if login is not None:
            updates.append("login = %s")
            params.append(login)
        
        if senha is not None:
            updates.append("senha = %s")
            params.append(senha)
        
        if not updates:
            return False, "Nenhum campo para atualizar foi fornecido"
        
        params.append(cpf)  # CPF vai no WHERE
        
        sql = f"UPDATE Pessoa SET {', '.join(updates)} WHERE cpf = %s"
        
        cur.execute(sql, params)
        
        if cur.rowcount == 0:
            conn.rollback()
            cur.close()
            conn.close()
            return False, "CPF não encontrado"
        
        conn.commit()
        cur.close()
        conn.close()
        return True, None
    except Exception as e:
        return False, str(e)


def check_pessoa_has_acesso_digital(cpf, host="localhost", port=5432, database="biblioteca", user="postgres", password="123"):
    """Verifica se uma pessoa tem registros na tabela acesso_digital.
    
    Retorna (has_records: bool, count: int, error: str or None)
    """
    try:
        conn = psycopg2.connect(
            host=host,
            port=str(port),
            database=database,
            user=user,
            password=password,
        )
        cur = conn.cursor()
        
        cur.execute("SELECT COUNT(*) FROM acesso_digital WHERE pessoa_cpf = %s", (cpf,))
        count = cur.fetchone()[0]
        
        cur.close()
        conn.close()
        
        return count > 0, count, None
    except Exception as e:
        return False, 0, str(e)


def delete_acesso_digital_by_cpf(cpf, host="localhost", port=5432, database="biblioteca", user="postgres", password="123"):
    """Remove todos os registros de acesso_digital de uma pessoa pelo CPF.
    
    Retorna (success: bool, count_deleted: int, error: str or None)
    """
    try:
        conn = psycopg2.connect(
            host=host,
            port=str(port),
            database=database,
            user=user,
            password=password,
        )
        cur = conn.cursor()
        
        cur.execute("DELETE FROM acesso_digital WHERE cpf = %s", (cpf,))
        count = cur.rowcount
        
        conn.commit()
        cur.close()
        conn.close()
        
        return True, count, None
    except Exception as e:
        return False, 0, str(e)


def delete_pessoa(cpf, host="localhost", port=5432, database="biblioteca", user="postgres", password="123"):
    """Remove uma pessoa do banco pelo CPF.
    
    Retorna (success: bool, error_message: str or None)
    """
    try:
        conn = psycopg2.connect(
            host=host,
            port=str(port),
            database=database,
            user=user,
            password=password,
        )
        cur = conn.cursor()
        
        cur.execute("DELETE FROM Pessoa WHERE cpf = %s", (cpf,))
        
        if cur.rowcount == 0:
            conn.rollback()
            cur.close()
            conn.close()
            return False, "CPF não encontrado"
        
        conn.commit()
        cur.close()
        conn.close()
        return True, None
    except Exception as e:
        return False, str(e)


if __name__ == "__main__":
    # Execução direta: imprime resultados (comportamento antigo preservado)
    cols, rows, err = get_materials()
    if err:
        print("Erro ao conectar/consultar:", err)
    else:
        print(cols)
        for linha in rows:
            print(linha)
