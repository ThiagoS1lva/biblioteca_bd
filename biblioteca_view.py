import tkinter as tk
from tkinter import ttk, messagebox
from biblioteca import (
    get_materials,
    get_pessoa,
    get_acesso_digital,
    get_administrador,
    get_emprestimos,
    insert_pessoa,
    get_pessoa_by_cpf,
    update_pessoa,
    delete_pessoa,
    check_pessoa_has_acesso_digital,
    delete_acesso_digital_by_cpf
)


def try_parse_number(s: str):
    if s is None:
        raise ValueError
    s = str(s).strip()
    if s.endswith('%'):
        s = s[:-1]
    s = s.replace(',', '')
    return float(s)


def sort_tree(tree: ttk.Treeview, col: str, reverse: bool, col_texts: dict):
    """Ordena a Treeview e atualiza indicador no heading.

    - reverse=False -> ordena crescente; True -> decrescente
    - col_texts: dict[col] = original_text
    """
    data = [(tree.set(k, col), k) for k in tree.get_children('')]

    # tentar ordenar numericamente
    try:
        data_parsed = [(try_parse_number(v), k) for v, k in data]
    except Exception:
        data_parsed = [(v.lower() if isinstance(v, str) else str(v), k) for v, k in data]

    data_parsed.sort(reverse=reverse, key=lambda t: t[0])

    for index, (_, k) in enumerate(data_parsed):
        tree.move(k, '', index)

    # atualizar todos os headings: remover setas nos outros
    for c, orig in col_texts.items():
        tree.heading(c, text=orig)

    # setar indicador na coluna atual
    arrow = '▼' if reverse else '▲'
    tree.heading(col, text=f"{col_texts.get(col, col)} {arrow}")

    # reatribuir comando para alternar
    tree.heading(col, command=lambda: sort_tree(tree, col, not reverse, col_texts))


def show_table(table_name: str, fetch_function):
    """Função genérica para mostrar qualquer tabela em uma Treeview."""
    top = tk.Toplevel(root)
    top.title(f"Tabela: {table_name}")
    top.geometry("900x450")

    # Frame principal
    main_frame = ttk.Frame(top)
    main_frame.pack(fill="both", expand=True)
    
    # Frame para botão de refresh
    btn_frame = ttk.Frame(main_frame)
    btn_frame.pack(fill="x", padx=10, pady=5)
    
    # Frame para a tabela
    table_frame = ttk.Frame(main_frame)
    table_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    tree = ttk.Treeview(table_frame, columns=[], show="headings")
    
    vsb = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
    hsb = ttk.Scrollbar(table_frame, orient="horizontal", command=tree.xview)
    tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

    tree.grid(row=0, column=0, sticky="nsew")
    vsb.grid(row=0, column=1, sticky="ns")
    hsb.grid(row=1, column=0, sticky="ew")

    table_frame.grid_rowconfigure(0, weight=1)
    table_frame.grid_columnconfigure(0, weight=1)
    
    # Variável para armazenar col_texts
    col_texts_var = {}

    def load_data():
        """Carrega/recarrega os dados da tabela."""
        cols, rows, err = fetch_function()
        if err:
            messagebox.showerror("Erro", f"Erro ao buscar {table_name}:\n{err}")
            return
        
        # Limpar dados existentes
        for item in tree.get_children():
            tree.delete(item)
        
        # Reconfigurar colunas
        tree["columns"] = cols
        
        # guardar textos originais dos headings
        col_texts_var.clear()
        for c in cols:
            col_texts_var[c] = c
        
        for c in cols:
            tree.heading(c, text=col_texts_var[c], command=lambda _c=c: sort_tree(tree, _c, False, col_texts_var))
            tree.column(c, width=120, anchor="w")
        
        # Inserir novos dados
        for r in rows:
            tree.insert("", "end", values=r)
        
        status_label.config(text=f"✓ Atualizado: {len(rows)} registro(s)")
    
    # Botão de refresh
    ttk.Button(
        btn_frame, 
        text="🔄 Atualizar Dados", 
        command=load_data
    ).pack(side="left", padx=5)
    
    # Label de status
    status_label = ttk.Label(btn_frame, text="", foreground="green")
    status_label.pack(side="left", padx=10)
    
    # Carregar dados inicialmente
    load_data()


def show_insert_pessoa_form():
    """Mostra formulário para inserir uma nova pessoa."""
    form_window = tk.Toplevel(root)
    form_window.title("Inserção de Nova Pessoa")
    form_window.geometry("500x450")
    
    # Frame principal com padding
    main_frame = ttk.Frame(form_window, padding="20")
    main_frame.pack(fill="both", expand=True)
    
    # Título
    ttk.Label(main_frame, text="Cadastro de Nova Pessoa", font=("Arial", 14, "bold")).grid(
        row=0, column=0, columnspan=2, pady=(0, 20)
    )
    
    # Campos obrigatórios
    fields = [
        ("CPF (11 dígitos):", "cpf"),
        ("Nome Completo:", "nome"),
        ("Endereço:", "endereco"),
        ("Bairro:", "bairro"),
        ("Cidade:", "cidade"),
        ("UF (2 letras):", "uf"),
        ("CEP (8 dígitos):", "cep"),
        ("Email:", "email"),
        ("Telefone (11 dígitos):", "telefone"),
    ]
    
    entries = {}
    row = 1
    
    for label_text, field_name in fields:
        ttk.Label(main_frame, text=label_text).grid(row=row, column=0, sticky="w", pady=5, padx=(0, 10))
        entry = ttk.Entry(main_frame, width=35)
        entry.grid(row=row, column=1, sticky="ew", pady=5)
        entries[field_name] = entry
        row += 1
    
    # Configurar coluna para expandir
    main_frame.columnconfigure(1, weight=1)
    
    # Frame para botões
    btn_frame = ttk.Frame(main_frame)
    btn_frame.grid(row=row, column=0, columnspan=2, pady=(20, 0))
    
    def submit_form():
        """Valida e envia os dados para o banco."""
        # Coletar valores
        data = {key: entry.get().strip() for key, entry in entries.items()}
        
        # Validações básicas
        if not all(data.values()):
            messagebox.showerror("Erro de Validação", "Todos os campos são obrigatórios!")
            return
        
        if len(data['cpf']) != 11 or not data['cpf'].isdigit():
            messagebox.showerror("Erro de Validação", "CPF deve conter exatamente 11 dígitos numéricos!")
            return
        
        if len(data['uf']) != 2 or not data['uf'].isalpha():
            messagebox.showerror("Erro de Validação", "UF deve conter exatamente 2 letras!")
            return
        
        if len(data['cep']) != 8 or not data['cep'].isdigit():
            messagebox.showerror("Erro de Validação", "CEP deve conter exatamente 8 dígitos numéricos!")
            return
        
        if len(data['telefone']) != 11 or not data['telefone'].isdigit():
            messagebox.showerror("Erro de Validação", "Telefone deve conter exatamente 11 dígitos numéricos!")
            return
        
        if '@' not in data['email']:
            messagebox.showerror("Erro de Validação", "Email inválido!")
            return
        
        # Tentar inserir no banco
        success, error = insert_pessoa(
            cpf=data['cpf'],
            nome=data['nome'],
            endereco=data['endereco'],
            bairro=data['bairro'],
            cidade=data['cidade'],
            uf=data['uf'].upper(),
            cep=data['cep'],
            email=data['email'],
            telefone=data['telefone']
        )
        
        if success:
            messagebox.showinfo("Sucesso", "Pessoa cadastrada com sucesso!")
            form_window.destroy()
        else:
            messagebox.showerror("Erro ao Inserir", f"Erro ao cadastrar pessoa:\n\n{error}")
    
    def cancel_form():
        """Cancela e fecha o formulário."""
        form_window.destroy()
    
    ttk.Button(btn_frame, text="Concluir", command=submit_form).pack(side="left", padx=5)
    ttk.Button(btn_frame, text="Cancelar", command=cancel_form).pack(side="left", padx=5)


def show_edit_pessoa_form():
    """Mostra formulário para editar email, login e senha de uma pessoa pelo CPF."""
    form_window = tk.Toplevel(root)
    form_window.title("Editar Pessoa")
    form_window.geometry("500x400")
    
    # Frame principal com padding
    main_frame = ttk.Frame(form_window, padding="20")
    main_frame.pack(fill="both", expand=True)
    
    # Título
    ttk.Label(main_frame, text="Editar Dados de Pessoa", font=("Arial", 14, "bold")).grid(
        row=0, column=0, columnspan=2, pady=(0, 20)
    )
    
    # Campo de busca por CPF
    ttk.Label(main_frame, text="CPF (11 dígitos):", font=("Arial", 10, "bold")).grid(
        row=1, column=0, sticky="w", pady=5, padx=(0, 10)
    )
    cpf_entry = ttk.Entry(main_frame, width=35)
    cpf_entry.grid(row=1, column=1, sticky="ew", pady=5)
    
    # Frame para dados da pessoa (inicialmente oculto)
    data_frame = ttk.LabelFrame(main_frame, text="Dados Editáveis", padding="10")
    data_frame.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(20, 0))
    data_frame.grid_remove()  # Ocultar inicialmente
    
    # Campos editáveis
    ttk.Label(data_frame, text="Email:").grid(row=0, column=0, sticky="w", pady=5, padx=(0, 10))
    email_entry = ttk.Entry(data_frame, width=35)
    email_entry.grid(row=0, column=1, sticky="ew", pady=5)
    
    ttk.Label(data_frame, text="Login:").grid(row=1, column=0, sticky="w", pady=5, padx=(0, 10))
    login_entry = ttk.Entry(data_frame, width=35)
    login_entry.grid(row=1, column=1, sticky="ew", pady=5)
    
    ttk.Label(data_frame, text="Senha:").grid(row=2, column=0, sticky="w", pady=5, padx=(0, 10))
    senha_entry = ttk.Entry(data_frame, width=35, show="*")
    senha_entry.grid(row=2, column=1, sticky="ew", pady=5)
    
    data_frame.columnconfigure(1, weight=1)
    
    # Label para mostrar nome da pessoa encontrada
    nome_label = ttk.Label(main_frame, text="", foreground="green", font=("Arial", 9, "italic"))
    nome_label.grid(row=2, column=0, columnspan=2, pady=5)
    
    # Configurar coluna para expandir
    main_frame.columnconfigure(1, weight=1)
    
    # Variável para armazenar dados da pessoa
    pessoa_atual = {"data": None}
    
    def buscar_pessoa():
        """Busca pessoa pelo CPF e preenche os campos."""
        cpf = cpf_entry.get().strip()
        
        if not cpf:
            messagebox.showerror("Erro", "Digite um CPF!")
            return
        
        if len(cpf) != 11 or not cpf.isdigit():
            messagebox.showerror("Erro de Validação", "CPF deve conter exatamente 11 dígitos numéricos!")
            return
        
        # Buscar no banco
        pessoa_data, error = get_pessoa_by_cpf(cpf)
        
        if error:
            messagebox.showerror("Erro", f"Erro ao buscar pessoa:\n{error}")
            data_frame.grid_remove()
            nome_label.config(text="")
            return
        
        # Preencher campos
        pessoa_atual["data"] = pessoa_data
        email_entry.delete(0, tk.END)
        email_entry.insert(0, pessoa_data.get('email', ''))
        
        login_entry.delete(0, tk.END)
        login_entry.insert(0, pessoa_data.get('login', '') or '')
        
        senha_entry.delete(0, tk.END)
        senha_entry.insert(0, pessoa_data.get('senha', '') or '')
        
        # Mostrar frame de dados e nome
        nome_label.config(text=f"✓ Pessoa encontrada: {pessoa_data.get('nome', '')}")
        data_frame.grid()
    
    def salvar_alteracoes():
        """Salva as alterações no banco."""
        if not pessoa_atual["data"]:
            messagebox.showerror("Erro", "Busque uma pessoa primeiro!")
            return
        
        cpf = cpf_entry.get().strip()
        email = email_entry.get().strip()
        login = login_entry.get().strip() or None
        senha = senha_entry.get().strip() or None
        
        # Validação de email
        if not email or '@' not in email:
            messagebox.showerror("Erro de Validação", "Email inválido!")
            return
        
        # Atualizar no banco
        success, error = update_pessoa(cpf=cpf, email=email, login=login, senha=senha)
        
        if success:
            messagebox.showinfo("Sucesso", "Dados atualizados com sucesso!")
            form_window.destroy()
        else:
            messagebox.showerror("Erro ao Atualizar", f"Erro ao atualizar pessoa:\n\n{error}")
    
    def cancelar():
        """Cancela e fecha o formulário."""
        form_window.destroy()
    
    # Frame para botões de busca
    search_btn_frame = ttk.Frame(main_frame)
    search_btn_frame.grid(row=2, column=0, columnspan=2, pady=10)
    ttk.Button(search_btn_frame, text="🔍 Buscar", command=buscar_pessoa).pack(side="left", padx=5)
    
    # Frame para botões de ação (salvar/cancelar)
    action_btn_frame = ttk.Frame(main_frame)
    action_btn_frame.grid(row=4, column=0, columnspan=2, pady=(20, 0))
    ttk.Button(action_btn_frame, text="💾 Salvar Alterações", command=salvar_alteracoes).pack(side="left", padx=5)
    ttk.Button(action_btn_frame, text="Cancelar", command=cancelar).pack(side="left", padx=5)


def show_delete_pessoa_form():
    """Mostra formulário para remover uma pessoa pelo CPF."""
    form_window = tk.Toplevel(root)
    form_window.title("Remover Pessoa")
    form_window.geometry("500x300")
    
    # Frame principal com padding
    main_frame = ttk.Frame(form_window, padding="20")
    main_frame.pack(fill="both", expand=True)
    
    # Título
    ttk.Label(main_frame, text="Remover Pessoa do Sistema", font=("Arial", 14, "bold")).grid(
        row=0, column=0, columnspan=2, pady=(0, 20)
    )
    
    # Campo de busca por CPF
    ttk.Label(main_frame, text="CPF (11 dígitos):", font=("Arial", 10, "bold")).grid(
        row=1, column=0, sticky="w", pady=5, padx=(0, 10)
    )
    cpf_entry = ttk.Entry(main_frame, width=35)
    cpf_entry.grid(row=1, column=1, sticky="ew", pady=5)
    
    # Label para mostrar informações da pessoa encontrada
    info_frame = ttk.LabelFrame(main_frame, text="Dados da Pessoa", padding="10")
    info_frame.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(20, 0))
    info_frame.grid_remove()  # Ocultar inicialmente
    
    nome_label = ttk.Label(info_frame, text="", font=("Arial", 10))
    nome_label.pack(anchor="w", pady=2)
    
    email_label = ttk.Label(info_frame, text="", font=("Arial", 10))
    email_label.pack(anchor="w", pady=2)
    
    cidade_label = ttk.Label(info_frame, text="", font=("Arial", 10))
    cidade_label.pack(anchor="w", pady=2)
    
    # Configurar coluna para expandir
    main_frame.columnconfigure(1, weight=1)
    
    # Variável para armazenar dados da pessoa
    pessoa_atual = {"data": None}
    
    def buscar_pessoa():
        """Busca pessoa pelo CPF e exibe os dados."""
        cpf = cpf_entry.get().strip()
        
        if not cpf:
            messagebox.showerror("Erro", "Digite um CPF!")
            return
        
        if len(cpf) != 11 or not cpf.isdigit():
            messagebox.showerror("Erro de Validação", "CPF deve conter exatamente 11 dígitos numéricos!")
            return
        
        # Buscar no banco
        pessoa_data, error = get_pessoa_by_cpf(cpf)
        
        if error:
            messagebox.showerror("Erro", f"Erro ao buscar pessoa:\n{error}")
            info_frame.grid_remove()
            return
        
        # Mostrar dados da pessoa
        pessoa_atual["data"] = pessoa_data
        nome_label.config(text=f"Nome: {pessoa_data.get('nome', '')}")
        email_label.config(text=f"Email: {pessoa_data.get('email', '')}")
        cidade_label.config(text=f"Cidade: {pessoa_data.get('cidade', '')} - {pessoa_data.get('uf', '')}")
        
        info_frame.grid()
    
    def remover_pessoa():
        """Remove a pessoa do banco após confirmação (e acesso_digital se houver)."""
        if not pessoa_atual["data"]:
            messagebox.showerror("Erro", "Busque uma pessoa primeiro!")
            return
        
        cpf = cpf_entry.get().strip()
        nome = pessoa_atual["data"].get('nome', '')
        
        # Verificar se pessoa tem histórico em acesso_digital
        has_acesso, count_acesso, error = check_pessoa_has_acesso_digital(cpf)
        
        if error:
            messagebox.showerror("Erro", f"Erro ao verificar histórico:\n{error}")
            return
        
        # Primeiro popup: confirmação básica
        resposta = messagebox.askyesno(
            "Confirmar Remoção",
            f"Tem certeza que deseja remover a pessoa:\n\n"
            f"CPF: {cpf}\n"
            f"Nome: {nome}\n\n"
            f"Esta ação NÃO pode ser desfeita!",
            icon='warning'
        )
        
        if not resposta:
            return
        
        # Se pessoa tem histórico em acesso_digital, pedir confirmação adicional
        if has_acesso:
            resposta_acesso = messagebox.askyesno(
                "Histórico de Acesso Digital Encontrado",
                f"Esta pessoa tem {count_acesso} registro(s) em Acesso Digital.\n\n"
                f"Para remover a pessoa, é necessário excluir também\n"
                f"todo o histórico de acesso digital.\n\n"
                f"Deseja continuar e excluir TUDO?",
                icon='warning'
            )
            
            if not resposta_acesso:
                return
            
            # Remover registros de acesso_digital primeiro
            success_acesso, count_deleted, error_acesso = delete_acesso_digital_by_cpf(cpf)
            
            if not success_acesso:
                messagebox.showerror("Erro ao Remover Acesso Digital", 
                                   f"Erro ao remover histórico de acesso:\n\n{error_acesso}")
                return
        
        # Remover a pessoa do banco
        success, error = delete_pessoa(cpf)
        
        if success:
            msg = f"Pessoa {nome} removida com sucesso!"
            if has_acesso:
                msg += f"\n{count_deleted} registro(s) de acesso digital também foram removidos."
            messagebox.showinfo("Sucesso", msg)
            form_window.destroy()
        else:
            messagebox.showerror("Erro ao Remover", f"Erro ao remover pessoa:\n\n{error}")
    
    def cancelar():
        """Cancela e fecha o formulário."""
        form_window.destroy()
    
    # Frame para botões de busca
    search_btn_frame = ttk.Frame(main_frame)
    search_btn_frame.grid(row=2, column=0, columnspan=2, pady=10)
    ttk.Button(search_btn_frame, text="🔍 Buscar", command=buscar_pessoa).pack(side="left", padx=5)
    
    # Frame para botões de ação
    action_btn_frame = ttk.Frame(main_frame)
    action_btn_frame.grid(row=4, column=0, columnspan=2, pady=(20, 0))
    ttk.Button(action_btn_frame, text="🗑️ Remover Pessoa", command=remover_pessoa).pack(side="left", padx=5)
    ttk.Button(action_btn_frame, text="Cancelar", command=cancelar).pack(side="left", padx=5)


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Visualizador de Tabelas - Biblioteca")
    root.geometry("400x450")

    # Frame para os botões
    btn_frame = ttk.Frame(root)
    btn_frame.pack(padx=20, pady=20, fill="both", expand=True)

    # Botões para cada tabela
    ttk.Button(
        btn_frame,
        text="Mostrar Tabela: Material",
        command=lambda: show_table("Material", get_materials)
    ).pack(pady=5, fill="x")

    ttk.Button(
        btn_frame,
        text="Mostrar Tabela: Pessoa",
        command=lambda: show_table("Pessoa", get_pessoa)
    ).pack(pady=5, fill="x")

    ttk.Button(
        btn_frame,
        text="Mostrar Tabela: Acesso Digital",
        command=lambda: show_table("Acesso Digital", get_acesso_digital)
    ).pack(pady=5, fill="x")

    ttk.Button(
        btn_frame,
        text="Mostrar Tabela: Administrador",
        command=lambda: show_table("Administrador", get_administrador)
    ).pack(pady=5, fill="x")

    ttk.Button(
        btn_frame,
        text="Mostrar Tabela: Empréstimos",
        command=lambda: show_table("Empréstimos", get_emprestimos)
    ).pack(pady=5, fill="x")

    # Separador visual
    ttk.Separator(btn_frame, orient="horizontal").pack(fill="x", pady=10)

    # Botão de inserção de pessoa
    ttk.Button(
        btn_frame,
        text="➕ Inserção de Nova Pessoa",
        command=show_insert_pessoa_form
    ).pack(pady=5, fill="x")

    # Botão de edição de pessoa
    ttk.Button(
        btn_frame,
        text="✏️ Editar Pessoa",
        command=show_edit_pessoa_form
    ).pack(pady=5, fill="x")

    # Botão de remoção de pessoa
    ttk.Button(
        btn_frame,
        text="🗑️ Remover Pessoa",
        command=show_delete_pessoa_form
    ).pack(pady=5, fill="x")

    root.mainloop()
