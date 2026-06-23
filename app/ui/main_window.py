import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
from app.services.io_service import IOService
from app.services.conversion_service import ConversionService
from app.services.model_service import ModelService
from app.models.model import ConversionModel


class MainWindow:
    """Janela principal da aplicação."""

    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("RamalConverter")
        root.geometry("1000x650")
        self.io = IOService()
        self.converter = ConversionService()
        self.model_service = ModelService()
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

        # Área de mapeamento (inicialmente vazia)
        self.map_frame = None

    def select_file(self):
        filepath = filedialog.askopenfilename(filetypes=[("Excel/CSV", "*.xlsx *.csv")])
        if not filepath:
            return
        self.filepath = filepath
        self.lbl_filename.config(text=os.path.basename(filepath))

    def ensure_map_frame(self):
        if self.map_frame:
            return
        self.map_frame = ttk.Frame(self.root, padding=8, relief="groove")
        self.map_frame.pack(fill="x")

    def build_mapping_ui(self):
        self.ensure_map_frame()
        for w in self.map_frame.winfo_children():
            w.destroy()

        cols = list(self.df.columns) if self.df is not None else []
        options = ['Nenhum'] + cols

        self.destination_fields = [
            'Name','Number','First Name','Last Name','Phone Number','Mobile Number','E-mail Address',
            'Address','City','State','Postal Code','Comment','Id','Info','Presence','Directory','Starred'
        ]

        self.mapping_vars = {}
        self.fixed_vars = {}

        row = 0
        # prefix/suffix inputs
        ttk.Label(self.map_frame, text='Prefixo:').grid(column=0, row=row, sticky='w')
        self.prefix_var = tk.StringVar()
        ttk.Entry(self.map_frame, textvariable=self.prefix_var, width=40).grid(column=1, row=row, sticky='w')
        ttk.Label(self.map_frame, text='Sufixo:').grid(column=2, row=row, sticky='w')
        self.suffix_var = tk.StringVar()
        ttk.Entry(self.map_frame, textvariable=self.suffix_var, width=40).grid(column=3, row=row, sticky='w')
        row += 1

        for field in self.destination_fields:
            lbl = ttk.Label(self.map_frame, text=field+':')
            lbl.grid(column=0, row=row, sticky='w')
            var = tk.StringVar(value='Nenhum')
            cb = ttk.Combobox(self.map_frame, values=options, textvariable=var, width=30)
            cb.grid(column=1, row=row, sticky='w')
            self.mapping_vars[field] = var

            ttk.Label(self.map_frame, text='Valor fixo:').grid(column=2, row=row, sticky='w')
            fv = tk.StringVar()
            ttk.Entry(self.map_frame, textvariable=fv, width=30).grid(column=3, row=row, sticky='w')
            self.fixed_vars[field] = fv
            row += 1

        # botão rápido para aplicar mapeamento automático por heurística
        btn_auto = ttk.Button(self.map_frame, text='Auto-mapear', command=self.auto_map)
        btn_auto.grid(column=0, row=row, pady=6)

    def auto_map(self):
        if self.df is None:
            return
        cols = [c.lower() for c in self.df.columns]
        for dest in self.destination_fields:
            best = 'Nenhum'
            dlow = dest.lower()
            for c in self.df.columns:
                cl = c.lower()
                if dlow in cl or cl in dlow:
                    best = c
                    break
            self.mapping_vars[dest].set(best)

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

        # construir UI de mapeamento quando houver dados
        self.build_mapping_ui()

    def convert(self):
        if self.df is None:
            messagebox.showwarning("Aviso", "Carregue e visualize os dados antes de converter.")
            return

        # coletar mapeamentos
        mappings = {}
        for k, v in self.mapping_vars.items():
            val = v.get()
            if val and val != 'Nenhum':
                mappings[k] = val

        fixed = {k: v.get() for k, v in self.fixed_vars.items() if v.get()}

        model = ConversionModel(name='temp', mappings=mappings, prefix=self.prefix_var.get(), suffix=self.suffix_var.get(), fixed_values=fixed)

        # pedir pasta de destino
        outdir = filedialog.askdirectory()
        if not outdir:
            return

        try:
            outpath = self.converter.convert_dataframe(self.df, model, outdir)
        except Exception as e:
            messagebox.showerror('Erro', str(e))
            return

        messagebox.showinfo('Sucesso', f'Arquivo exportado: {outpath}')

    def save_model(self):
        # coleta do estado atual e salva JSON
        if not hasattr(self, 'mapping_vars'):
            messagebox.showwarning('Aviso', 'Nenhum mapeamento configurado.')
            return
        name = filedialog.asksaveasfilename(defaultextension='.json', filetypes=[('JSON','*.json')])
        if not name:
            return

        mappings = {}
        for k, v in self.mapping_vars.items():
            val = v.get()
            if val and val != 'Nenhum':
                mappings[k] = val

        fixed = {k: v.get() for k, v in self.fixed_vars.items() if v.get()}
        model = ConversionModel(name=os.path.basename(name), mappings=mappings, prefix=self.prefix_var.get(), suffix=self.suffix_var.get(), fixed_values=fixed)
        try:
            self.model_service.save(model, name)
            messagebox.showinfo('Sucesso', f'Modelo salvo em {name}')
        except Exception as e:
            messagebox.showerror('Erro', str(e))

    def load_model(self):
        path = filedialog.askopenfilename(filetypes=[('JSON','*.json')])
        if not path:
            return
        try:
            model = self.model_service.load(path)
        except Exception as e:
            messagebox.showerror('Erro', str(e))
            return

        # aplicar ao UI
        if not hasattr(self, 'mapping_vars'):
            self.build_mapping_ui()
        for k, v in model.mappings.items():
            if k in self.mapping_vars:
                self.mapping_vars[k].set(v)
        for k, v in model.fixed_values.items():
            if k in self.fixed_vars:
                self.fixed_vars[k].set(v)
        self.prefix_var.set(model.prefix)
        self.suffix_var.set(model.suffix)
        messagebox.showinfo('Sucesso', 'Modelo carregado.')
