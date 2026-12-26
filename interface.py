# import threading
# import tkinter as tk
# from tkinter import filedialog, messagebox, scrolledtext
# import sys
# from motor_tradutor import TradutorPastaGDScript

# class RedirecionadorLog:
#     def __init__(self, widget_texto):
#         self.widget_texto = widget_texto

#     def write(self, mensagem):
#         self.widget_texto.configure(state='normal')
#         self.widget_texto.insert(tk.END, mensagem)
#         self.widget_texto.see(tk.END)
#         self.widget_texto.configure(state='disabled')

#     def flush(self):
#         pass

# class AppTradutorGodot:
#     def __init__(self, root):
#         self.root = root
#         self.root.title("Tradutor de GDScript (Godot)")
#         self.root.geometry("620x480")
#         self.root.resizable(False, False)
#         self.root.configure(padx=20, pady=20)

#         self.caminho_pasta = tk.StringVar()
#         self.incluir_subpastas = tk.BooleanVar(value=True)
#         self.idioma_destino = tk.StringVar(value="en")

#         self._criar_widgets()

#     def _criar_widgets(self):
#         # Título
#         lbl_titulo = tk.Label(self.root, text="Tradutor de Scripts GDScript", font=("Segoe UI", 14, "bold"))
#         lbl_titulo.pack(anchor="w", pady=(0, 15))

#         # Seleção de Pasta
#         frame_pasta = tk.Frame(self.root)
#         frame_pasta.pack(fill="x", pady=(0, 10))

#         tk.Label(frame_pasta, text="Pasta dos scripts (.gd):", font=("Segoe UI", 10)).pack(anchor="w")
        
#         entrada_pasta = tk.Entry(frame_pasta, textvariable=self.caminho_pasta, font=("Segoe UI", 10), width=58)
#         entrada_pasta.pack(side="left", pady=(5, 0), ipady=3)

#         btn_procurar = tk.Button(frame_pasta, text="Procurar...", font=("Segoe UI", 9, "bold"), command=self._selecionar_pasta)
#         btn_procurar.pack(side="right", pady=(5, 0), padx=(5, 0), ipady=2)

#         # Opções (Subpastas e Idioma)
#         frame_opcoes = tk.Frame(self.root)
#         frame_opcoes.pack(fill="x", pady=(5, 15))

#         chk_subpastas = tk.Checkbutton(
#             frame_opcoes,
#             text="Incluir subpastas do projeto",
#             variable=self.incluir_subpastas,
#             font=("Segoe UI", 10)
#         )
#         chk_subpastas.pack(side="left")

#         frame_idioma = tk.Frame(frame_opcoes)
#         frame_idioma.pack(side="right")
#         tk.Label(frame_idioma, text="Traduzir para:", font=("Segoe UI", 10)).pack(side="left", padx=(0, 5))
        
#         menu_idioma = tk.OptionMenu(frame_idioma, self.idioma_destino, "en", "pt", "es")
#         menu_idioma.config(font=("Segoe UI", 9))
#         menu_idioma.pack(side="left")

#         # Botão Principal
#         self.btn_traduzir = tk.Button(
#             self.root,
#             text="TRADUZIR SCRIPTS",
#             font=("Segoe UI", 11, "bold"),
#             bg="#2b7de9",
#             fg="white",
#             cursor="hand2",
#             command=self._iniciar_traducao
#         )
#         self.btn_traduzir.pack(fill="x", ipady=6, pady=(0, 15))

#         # Área de Log (Terminal embutido)
#         tk.Label(self.root, text="Progresso e Dicionário:", font=("Segoe UI", 9, "bold")).pack(anchor="w")
#         self.area_log = scrolledtext.ScrolledText(self.root, height=13, font=("Consolas", 9), state='disabled', bg="#1e1e1e", fg="#d4d4d4")
#         self.area_log.pack(fill="both", expand=True, pady=(5, 0))

#         # Redireciona os prints do motor para a janela
#         sys.stdout = RedirecionadorLog(self.area_log)

#     def _selecionar_pasta(self):
#         pasta = filedialog.askdirectory(title="Selecione a pasta do seu projeto Godot")
#         if pasta:
#             self.caminho_pasta.set(pasta)

#     def _iniciar_traducao(self):
#         pasta = self.caminho_pasta.get().strip()
#         if not pasta:
#             messagebox.showwarning("Aviso", "Por favor, selecione uma pasta primeiro!")
#             return

#         self.btn_traduzir.config(state="disabled", text="TRADUZINDO... AGUARDE")
#         self.area_log.configure(state='normal')
#         self.area_log.delete(1.0, tk.END)
#         self.area_log.configure(state='disabled')

#         # Roda em segundo plano para a janela não travar enquanto traduz
#         thread = threading.Thread(target=self._executar_em_segundo_plano, args=(pasta,))
#         thread.daemon = True
#         thread.start()

#     def _executar_em_segundo_plano(self, pasta):
#         try:
#             tradutor = TradutorPastaGDScript(idioma_destino=self.idioma_destino.get())
#             tradutor.traduzir_pasta(pasta, incluir_subpastas=self.incluir_subpastas.get())
#             self.root.after(0, lambda: messagebox.showinfo("Sucesso", "Tradução concluída! Confira a pasta 'traduzidos_en'."))
#         except Exception as e:
#             self.root.after(0, lambda: messagebox.showerror("Erro", f"Ocorreu um erro: {e}"))
#         finally:
#             self.root.after(0, lambda: self.btn_traduzir.config(state="normal", text="TRADUZIR SCRIPTS"))

# if __name__ == "__main__":
#     janela = tk.Tk()
#     app = AppTradutorGodot(janela)
#     janela.mainloop()

import threading
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from motor_tradutor import TradutorPastaGDScript

class AppTradutorGodot:
    def __init__(self, root):
        self.root = root
        self.root.title("Tradutor de GDScript (Godot)")
        self.root.geometry("680x560")
        self.root.configure(padx=20, pady=20)

        self.caminho_pasta = tk.StringVar()
        self.incluir_subpastas = tk.BooleanVar(value=True)
        self.idioma_destino = tk.StringVar(value="en")
        self.tradutor_atual = None

        self._criar_widgets()

    def _criar_widgets(self):
        tk.Label(self.root, text="Tradutor de Scripts GDScript", font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(0, 10))

        # Seleção de Pasta
        frame_pasta = tk.Frame(self.root)
        frame_pasta.pack(fill="x", pady=(0, 10))

        tk.Label(frame_pasta, text="Pasta dos scripts (.gd):", font=("Segoe UI", 10)).pack(anchor="w")
        tk.Entry(frame_pasta, textvariable=self.caminho_pasta, font=("Segoe UI", 10)).pack(side="left", fill="x", expand=True, pady=(5, 0), ipady=3)
        tk.Button(frame_pasta, text="Procurar...", font=("Segoe UI", 9, "bold"), command=self._selecionar_pasta).pack(side="right", pady=(5, 0), padx=(8, 0), ipady=2)

        # Opções
        frame_opcoes = tk.Frame(self.root)
        frame_opcoes.pack(fill="x", pady=(0, 10))
        tk.Checkbutton(frame_opcoes, text="Incluir subpastas do projeto", variable=self.incluir_subpastas, font=("Segoe UI", 10)).pack(side="left")

        frame_idioma = tk.Frame(frame_opcoes)
        frame_idioma.pack(side="right")
        tk.Label(frame_idioma, text="Idioma:", font=("Segoe UI", 10)).pack(side="left", padx=(0, 5))
        tk.OptionMenu(frame_idioma, self.idioma_destino, "en", "pt", "es").pack(side="left")

        # Botão Passo 1
        self.btn_analisar = tk.Button(
            self.root, text="1. ANALISAR E TRADUZIR VARIÁVEIS", font=("Segoe UI", 10, "bold"),
            bg="#2b7de9", fg="white", cursor="hand2", command=self._iniciar_analise
        )
        self.btn_analisar.pack(fill="x", ipady=5, pady=(0, 12))

        # Tabela Interativa
        tk.Label(self.root, text="Dicionário (Dê duplo clique na tradução para editar):", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        
        frame_tabela = tk.Frame(self.root)
        frame_tabela.pack(fill="both", expand=True, pady=(5, 12))

        scrollbar = ttk.Scrollbar(frame_tabela)
        scrollbar.pack(side="right", fill="y")

        self.tabela = ttk.Treeview(frame_tabela, columns=("original", "traduzido"), show="headings", yscrollcommand=scrollbar.set)
        self.tabela.heading("original", text="Original (GDScript)")
        self.tabela.heading("traduzido", text="Tradução (Editável)")
        self.tabela.column("original", width=290)
        self.tabela.column("traduzido", width=290)
        self.tabela.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=self.tabela.yview)

        self.tabela.bind("<Double-1>", self._editar_celula)

        # Botão Passo 2
        self.btn_salvar = tk.Button(
            self.root, text="2. SALVAR ARQUIVOS FINAIS", font=("Segoe UI", 10, "bold"),
            bg="#28a745", fg="white", state="disabled", cursor="hand2", command=self._salvar_arquivos
        )
        self.btn_salvar.pack(fill="x", ipady=6)

    def _selecionar_pasta(self):
        pasta = filedialog.askdirectory(title="Selecione a pasta do projeto Godot")
        if pasta:
            self.caminho_pasta.set(pasta)

    def _iniciar_analise(self):
        pasta = self.caminho_pasta.get().strip()
        if not pasta:
            messagebox.showwarning("Aviso", "Selecione uma pasta primeiro!")
            return

        self.btn_analisar.config(state="disabled", text="ANALISANDO... AGUARDE")
        self.btn_salvar.config(state="disabled")
        for item in self.tabela.get_children():
            self.tabela.delete(item)

        thread = threading.Thread(target=self._executar_analise, args=(pasta,))
        thread.daemon = True
        thread.start()

    def _executar_analise(self, pasta):
        try:
            self.tradutor_atual = TradutorPastaGDScript(idioma_destino=self.idioma_destino.get())
            mapa = self.tradutor_atual.preparar_traducao(pasta, incluir_subpastas=self.incluir_subpastas.get())
            self.root.after(0, lambda: self._preencher_tabela(mapa))
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Erro", str(e)))
        finally:
            self.root.after(0, lambda: self.btn_analisar.config(state="normal", text="1. ANALISAR E TRADUZIR VARIÁVEIS"))

    def _preencher_tabela(self, mapa):
        for orig, trad in mapa.items():
            self.tabela.insert("", tk.END, values=(orig, trad))
        self.btn_salvar.config(state="normal")

    def _editar_celula(self, event):
        item_id = self.tabela.identify_row(event.y)
        coluna = self.tabela.identify_column(event.x)
        if not item_id or coluna != "#2":
            return

        x, y, largura, altura = self.tabela.bbox(item_id, coluna)
        valor_atual = self.tabela.item(item_id, "values")[1]

        entrada = tk.Entry(self.tabela, font=("Segoe UI", 10))
        entrada.place(x=x, y=y, width=largura, height=altura)
        entrada.insert(0, valor_atual)
        entrada.focus()

        def confirmar_edicao(event=None):
            novo_valor = entrada.get().strip()
            if novo_valor:
                orig = self.tabela.item(item_id, "values")[0]
                self.tabela.item(item_id, values=(orig, novo_valor))
            entrada.destroy()

        entrada.bind("<Return>", confirmar_edicao)
        entrada.bind("<FocusOut>", confirmar_edicao)

    def _salvar_arquivos(self):
        if not self.tradutor_atual:
            return

        mapa_final = {}
        for item_id in self.tabela.get_children():
            orig, trad = self.tabela.item(item_id, "values")
            mapa_final[orig] = trad

        try:
            pasta_saida = self.tradutor_atual.salvar_arquivos_editados(self.caminho_pasta.get().strip(), mapa_final)
            messagebox.showinfo("Concluído", f"Arquivos salvos com sucesso em:\n{pasta_saida}")
        except Exception as e:
            messagebox.showerror("Erro ao salvar", str(e))

if __name__ == "__main__":
    janela = tk.Tk()
    app = AppTradutorGodot(janela)
    janela.mainloop()
