import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
from controllers.produto_controller import ProdutoController
from utils.tema import Tema

class TelaProduto:
    def __init__(self, parent):
        self.parent = parent
        self.criar_interface()
        self.carregar_produtos()

    def criar_interface(self):
        self.frame_principal = tk.Frame(
            self.parent, bg=Tema.COR_FUNDO
        )    
        self.frame_principal.pack(
            fill="both", expand=True
        )
        topo = tk.Frame(
            self.frame_principal, bg=Tema.COR_FUNDO
        )
        topo.pack(
            fill="x",
            padx=20, pady=20
        )
        titulo = tk.Label(
            topo, text="Produtos",
            bg=Tema.COR_FUNDO,
            font=("Segoe UI", 22, "bold")
        )
        titulo.pack(
            side="left"
        )
        self.entry_busca = ttk.Entry(
            topo, width=30
        )
        self.entry_busca.pack(
            side="right",
            padx=10
        )
        self.entry_busca.bind(
            "<KeyRelease>",
            lambda e: self.carregar_produtos()   
        )
        btn_novo = tk.Button(
            topo,
            text="+ Novo Produto",
            bg=Tema.COR_SUCESSO,
            fg="white",
            relief="flat",
            command=self.abrir_cadastro
        )
        btn_novo.pack(side="right")

        self.canvas = tk.Canvas(
            self.frame_principal,
            bg=Tema.COR_FUNDO,
            highlightthickness=0
        )
        self.canvas.pack(fill="both", expand=True)

        self.frame_cards = tk.Frame(self.canvas, bg=Tema.COR_FUNDO)

        self.canvas.create_window(
            (0, 0),
            window=self.frame_cards,
            anchor="nw"      
        )

    def carregar_produtos(self):
        for widget in self.frame_cards.winfo_children():
            widget.destroy()
        produtos = ProdutoController.listar()
        filtro = self.entry_busca.get().lower()
        linha = 0
        coluna = 0
        
        for produto in produtos:
            if filtro:
                if filtro not in produto["nome"].lower():
                    continue
            self.criar_card_produto(produto, linha, coluna)

            coluna += 1
            if coluna > 3:
                coluna = 0
                linha += 1

    def criar_card_produto(self, produto, linha, coluna):
        card = tk.Frame(
            self.frame_cards, bg="white", width=240, height=220, bd=1, relief="solid"
        )                        
        card.grid(row=linha, column=coluna, padx=15, pady=15)
        card.grid_propagate(False)
        tk.Label(card, text="🍨", font=("Segoe UI Emoji", 40), bg="white").pack(pady=10)
        tk.Label(card, text=produto["nome"], font=("Segoe UI", 14, "bold"), bg="white").pack()
        tk.Label(card, text=f"{produto['preco']:.2f}", font=("Segoe UI", 12), 
                 fg=Tema.COR_SUCESSO, bg="white").pack()
        tk.Label(card, text=f"Estoque: {produto['estoque']}", bg="white").pack(pady=5)

        # Botões
        frame_btn = tk.Frame(card, bg="white")
        frame_btn.pack(pady=10)
        tk.Button(frame_btn, text="Editar", bg=Tema.COR_PRIMARIA, fg="white", relief="flat", 
                  command=lambda: self.editar_produto(produto)).pack(side="left", padx=5)
        tk.Button(frame_btn, text="Excluir", bg=Tema.COR_ERRO, fg="white", relief="flat", 
                  command=lambda: self.excluir_produto(produto["id_produto"])).pack(side="left", padx=5)
        
    # Novo produto
    def abrir_cadastro(self):
        janela = tk.Toplevel()
        janela.title("Novo Produto")
        janela.geometry("400x300")
        tk.Label(janela, text="Nome").pack(pady=5)
        entry_nome = tk.Entry(janela)
        entry_nome.pack()
        tk.Label(janela, text="Preço").pack(pady=5)
        entry_preco = tk.Entry(janela)
        entry_preco.pack()
        tk.Label(janela, text="Estoque").pack(pady=5) 
        entry_estoque = tk.Entry(janela)
        entry_estoque.pack()

        def salvar():
            try:
                ProdutoController.salvar(
                    entry_nome.get(),
                    float(entry_preco.get()),
                    int(entry_estoque.get())
                )   
                self.carregar_produtos()
                janela.destroy()
            except:
                messagebox.showerror("Erro", "Dados inválidos")

        tk.Button(janela, text="Salvar", bg=Tema.COR_SUCESSO, fg="white", command=salvar).pack(pady=20) 

    # Editar
    def editar_produto(self, produto):
        messagebox.showinfo("Editar", f"Editar {produto['nome']}")

    def excluir_produto(self, id_produto):
        resposta = messagebox.askyesno("Excluir", "Deseja excluir?")
        if resposta:
            ProdutoController.excluir(id_produto)
            self.carregar_produtos()
    