import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import sys
from motor_tradutor import TradutorPastaGDScript

class RedirecionadorLog:
    def __init__(self, widget_texto):
        self.widget_texto = widget_texto

    def write(self, mensagem):
        self.widget_texto.configure(state='normal')
        self.widget_texto.insert(tk.END, mensagem)
        self.widget_texto.see(tk.END)
        self.widget_texto.configure(state='disabled')

    def flush(self):
        pass

class AppTradutorGodot:
    def __init__(self, root):
        self.root = root
        self.root.title("Tradutor de GDScript (Godot)")
        self.root.geometry("620x480")
        self.root.resizable(False, False)
        self.root.configure(padx=20, pady=20)

        self.caminho_pasta = tk.StringVar()
        self.incluir_subpastas = tk.BooleanVar(value=True)
        self.idioma_destino = tk.StringVar(value="en")

        self._criar_widgets()

    def _criar_widgets(self):
        # Título
        lbl_titulo = tk.Label(self.root, text="Tradutor de Scripts GDScript", font=("Segoe UI", 14, "bold"))
        lbl_titulo.pack(anchor="w", pady=(0, 15))

        # Seleção de Pasta
        frame_pasta = tk.Frame(self.root)
        frame_pasta.pack(fill="x", pady=(0, 10))

        tk.Label(frame_pasta, text="Pasta dos scripts (.gd):", font=("Segoe UI", 10)).pack(anchor="w")
        
        entrada_pasta = tk.Entry(frame_pasta, textvariable=self.caminho_pasta, font=("Segoe UI", 10), width=58)
        entrada_pasta.pack(side="left", pady=(5, 0), ipady=3)

        btn_procurar = tk.Button(frame_pasta, text="Procurar...", font=("Segoe UI", 9, "bold"), command=self._selecionar_pasta)
        btn_procurar.pack(side="right", pady=(5, 0), padx=(5, 0), ipady=2)

        # Opções (Subpastas e Idioma)
        frame_opcoes = tk.Frame(self.root)
        frame_opcoes.pack(fill="x", pady=(5, 15))

        chk_subpastas = tk.Checkbutton(
            frame_opcoes,
            text="Incluir subpastas do projeto",
            variable=self.incluir_subpastas,
            font=("Segoe UI", 10)
        )
        chk_subpastas.pack(side="left")

        frame_idioma = tk.Frame(frame_opcoes)
        frame_idioma.pack(side="right")
        tk.Label(frame_idioma, text="Traduzir para:", font=("Segoe UI", 10)).pack(side="left", padx=(0, 5))
        
        menu_idioma = tk.OptionMenu(frame_idioma, self.idioma_destino, "en", "pt", "es")
        menu_idioma.config(font=("Segoe UI", 9))
        menu_idioma.pack(side="left")

        # Botão Principal
        self.btn_traduzir = tk.Button(
            self.root,
            text="TRADUZIR SCRIPTS",
            font=("Segoe UI", 11, "bold"),
            bg="#2b7de9",
            fg="white",
            cursor="hand2",
            command=self._iniciar_traducao
        )
        self.btn_traduzir.pack(fill="x", ipady=6, pady=(0, 15))

        # Área de Log (Terminal embutido)
        tk.Label(self.root, text="Progresso e Dicionário:", font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.area_log = scrolledtext.ScrolledText(self.root, height=13, font=("Consolas", 9), state='disabled', bg="#1e1e1e", fg="#d4d4d4")
        self.area_log.pack(fill="both", expand=True, pady=(5, 0))

        # Redireciona os prints do motor para a janela
        sys.stdout = RedirecionadorLog(self.area_log)

    def _selecionar_pasta(self):
        pasta = filedialog.askdirectory(title="Selecione a pasta do seu projeto Godot")
        if pasta:
            self.caminho_pasta.set(pasta)

    def _iniciar_traducao(self):
        pasta = self.caminho_pasta.get().strip()
        if not pasta:
            messagebox.showwarning("Aviso", "Por favor, selecione uma pasta primeiro!")
            return

        self.btn_traduzir.config(state="disabled", text="TRADUZINDO... AGUARDE")
        self.area_log.configure(state='normal')
        self.area_log.delete(1.0, tk.END)
        self.area_log.configure(state='disabled')

        # Roda em segundo plano para a janela não travar enquanto traduz
        thread = threading.Thread(target=self._executar_em_segundo_plano, args=(pasta,))
        thread.daemon = True
        thread.start()

    def _executar_em_segundo_plano(self, pasta):
        try:
            tradutor = TradutorPastaGDScript(idioma_destino=self.idioma_destino.get())
            tradutor.traduzir_pasta(pasta, incluir_subpastas=self.incluir_subpastas.get())
            self.root.after(0, lambda: messagebox.showinfo("Sucesso", "Tradução concluída! Confira a pasta 'traduzidos_en'."))
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Erro", f"Ocorreu um erro: {e}"))
        finally:
            self.root.after(0, lambda: self.btn_traduzir.config(state="normal", text="TRADUZIR SCRIPTS"))

if __name__ == "__main__":
    janela = tk.Tk()
    app = AppTradutorGodot(janela)
    janela.mainloop()
