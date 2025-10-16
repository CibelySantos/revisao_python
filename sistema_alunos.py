import tkinter as tk
from tkinter import ttk, simpledialog, messagebox, filedialog
import pandas as pd

# Função para aplicar o estilo escuro à interface
def aplicar_estilo():
    style = ttk.Style()
    style.theme_use("clam")  # Tema base mais personalizável do Tkinter

    # Definição das cores principais da interface
    bg = "#ffffff"        # Cor de fundo
    fg = "#000000"        # Cor do texto
    accent = "#5b0484"    # Cor botões
    hover = "#7703ad"     # Hover botões
    highlight = "#ab70c7" # Aluno selecionado

    # Personaliza os estilos dos componentes
    style.configure("TFrame", background=bg)
    style.configure("TLabel", background=bg, foreground=fg, font=("Segoe UI", 10))
    style.configure("Treeview",
                    background="#ffffff",  # Fundo da tabela
                    foreground=fg,         # Texto da tabela
                    rowheight=25,
                    fieldbackground="#ffffff",
                    font=("Segoe UI", 10))
    style.configure("Treeview.Heading",  # Cabeçalhos da tabela
                    background=accent,
                    foreground="white",
                    font=("Segoe UI Semibold", 10))
    style.map("Treeview",
              background=[("selected", highlight)],
              foreground=[("selected", "black")])
    style.configure("TButton",
                    background=accent,
                    foreground="white",
                    font=("Segoe UI Semibold", 10),
                    padding=6,
                    borderwidth=0)
    style.map("TButton",
              background=[("active", hover)],
              relief=[("pressed", "flat")])

# Classe responsável por exibir a tabela de alunos
class TabelaAlunos(ttk.Frame):
    def __init__(self, parent, colunas):
        super().__init__(parent)

        # Criação da Treeview com as colunas passadas
        self.tree = ttk.Treeview(self, columns=colunas, show='headings')

        # Configura cada coluna da tabela
        for col in colunas:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100, anchor='center')

        # Scrollbar vertical
        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)

        # Posiciona os elementos na grid
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

    # Função para atualizar a tabela com os dados do DataFrame
    def atualizar(self, df):
        self.tree.delete(*self.tree.get_children())  # Limpa a tabela
        for _, row in df.iterrows():                 # Insere cada linha do DataFrame
            self.tree.insert('', 'end', values=list(row))

# Classe (janela principal)
class SistemaAlunos(tk.Tk):
    def __init__(self):
        super().__init__()

        aplicar_estilo()  # Aplica o estilo visual da interface

        # Configurações da janela
        self.title("Sistema de Alunos")
        self.geometry("800x550")
        self.configure(bg="#ffffff")

        # Define as colunas e o DataFrame base
        self.colunas = ['Nome', 'Idade', 'Curso', 'Nota Final']
        self.df = pd.DataFrame(columns=self.colunas)

        # Cria os elementos da interface
        self.criar_interface()
        # Tenta carregar dados iniciais de um arquivo CSV
        self.carregar_dados_iniciais()

    # Monta toda a interface do sistema
    def criar_interface(self):
        # Título principal
        titulo = ttk.Label(self, text="📚 Sistema de Gestão de Alunos", font=("Segoe UI Semibold", 16))
        titulo.pack(pady=10)

        # Frame que contém os botões
        frame_botoes = ttk.Frame(self)
        frame_botoes.pack(pady=10)

        # Lista de botões e suas funções
        botoes = [
            ("Cadastrar", self.cadastrar),
            ("Filtrar", self.filtrar),
            ("Salvar CSV", self.salvar_csv),
            ("Carregar CSV", self.carregar_csv)
        ]

        # Cria e posiciona cada botão no frame
        for txt, cmd in botoes:
            ttk.Button(frame_botoes, text=txt, command=cmd, width=15).pack(side='left', padx=8)

        # Label de status para feedback ao usuário
        self.status = ttk.Label(self, text="Status: Exibindo todos os alunos.")
        self.status.pack(fill='x', pady=5)

        # Cria a tabela que mostra os alunos
        self.tabela = TabelaAlunos(self, self.colunas)
        self.tabela.pack(fill='both', expand=True, padx=15, pady=10)

        # Rodapé de assinatura
        rodape = ttk.Label(self, text="Desenvolvido por Cibely Cristiny", font=("Segoe UI Italic", 9))
        rodape.pack(pady=5)

    # Função para cadastrar um novo aluno
    def cadastrar(self):
        # Coleta os dados do aluno via janelas de diálogo
        nome = simpledialog.askstring("Nome", "Nome do aluno:")
        if not nome: return
        idade = simpledialog.askinteger("Idade", "Idade do aluno:")
        if idade is None: return
        curso = simpledialog.askstring("Curso", "Curso:")
        if not curso: return
        nota = simpledialog.askfloat("Nota", "Nota final (0-100):")
        if nota is None or not (0 <= nota <= 100):
            messagebox.showerror("Erro", "Nota inválida!")
            return

        # Adiciona o novo aluno
        novo = pd.DataFrame([[nome, idade, curso, nota]], columns=self.colunas)
        self.df = pd.concat([self.df, novo], ignore_index=True)

        # Atualiza a tabela e mostra mensagem de sucesso
        self.tabela.atualizar(self.df)
        self.status.config(text=f"Aluno {nome} cadastrado!")
        messagebox.showinfo("Sucesso", f"{nome} foi cadastrado com sucesso!")

    # Função para filtrar alunos pela nota mínima
    def filtrar(self):
        nota_min = simpledialog.askfloat("Filtro", "Nota mínima:")
        if nota_min is None: return
        filtrado = self.df[self.df['Nota Final'] >= nota_min]
        self.tabela.atualizar(filtrado)
        self.status.config(text=f"Exibindo alunos com nota >= {nota_min}")

    # Função para salvar a tabela em um arquivo CSV
    def salvar_csv(self):
        arq = filedialog.asksaveasfilename(defaultextension=".csv", title="Salvar CSV")
        if arq:
            self.df.to_csv(arq, index=False)
            messagebox.showinfo("Salvo", f"Arquivo salvo em:\n{arq}")

    # Função para carregar dados de um arquivo CSV
    def carregar_csv(self):
        arq = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")], title="Carregar CSV")
        if arq:
            self.df = pd.read_csv(arq)
            self.tabela.atualizar(self.df)
            self.status.config(text=f"Dados carregados de {arq}")

    # Carrega os dados iniciais (se o arquivo padrão existir)
    def carregar_dados_iniciais(self):
        try:
            self.df = pd.read_csv("dados_alunos.csv")
        except:
            self.df = pd.DataFrame(columns=self.colunas)
        self.tabela.atualizar(self.df)

# Executa o sistema
if __name__ == "__main__":
    SistemaAlunos().mainloop()