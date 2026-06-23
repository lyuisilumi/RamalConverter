import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from app.services.io_service import IOService


class MainWindow:
    """Janela principal da aplicação."""

    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("RamalConverter")
        root.geometry("1000x650")
        self.io = IOService()
        self.filepath = None
        self.df = None
        self.create_widgets()

    def create_widgets(self):
        frame = ttk.Frame(self.root, padding=10)
        frame.pack(fill="both", expand=True)

        top = ttk.Frame(frame)
        top.pack(fill="x")

        btn_select = ttk.Button(top, text="Selecionar Arquivo", command=self.select_file)
        btn_select.pack(side="left")

        self.lbl_filename = ttk.Label(top, text="Nenhum arquivo selecionado")
        self.lbl_filename.pack(side="left", padx=8)

        btn_preview = ttk.Button(top, text="Visualizar Dados", command=self.preview_data)
        btn_preview.pack(side="left", padx=5)

        btn_convert = ttk.Button(top, text="Converter", command=self.convert)
        btn_convert.pack(side="left", padx=5)

        btn_save_model = ttk.Button(top, text="Salvar Modelo", command=self.save_model)
        btn_save_model.pack(side="left", padx=5)

        btn_load_model = ttk.Button(top, text="Carregar Modelo", command=self.load_model)
        btn_load_model.pack(side="left", padx=5)

        # Área de pré-visualização (Treeview)
        self.tree = ttk.Treeview(frame)
        self.tree.pack(fill="both", expand=True, pady=10)

    def select_file(self):
        filepath = filedialog.askopenfilename(filetypes=[("Excel/CSV", "*.xlsx *.csv")])
        if not filepath:
            return
        self.filepath = filepath
        self.lbl_filename.config(text=os.path.basename(filepath))

    def preview_data(self):
        if not self.filepath:
            messagebox.showwarning("Aviso", "Selecione um arquivo primeiro.")
            return
        try:
            self.df = self.io.read_file(self.filepath)
        except Exception as e:
            messagebox.showerror("Erro", str(e))
            return

        # Popular Treeview com primeiras linhas
        self.tree.delete(*self.tree.get_children())
        cols = list(self.df.columns)
        self.tree["columns"] = cols
        self.tree["show"] = "headings"
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=140, anchor="w")

        for _, row in self.df.head(20).iterrows():
            self.tree.insert("", "end", values=list(row.values))

    def convert(self):
        messagebox.showinfo("Info", "Conversão ainda não implementada.")

    def save_model(self):
        messagebox.showinfo("Info", "Salvar modelo ainda não implementado.")

    def load_model(self):
        messagebox.showinfo("Info", "Carregar modelo ainda não implementado.")
