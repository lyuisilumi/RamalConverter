import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import unicodedata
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
        # Layout principal: topo com botões, depois um PanedWindow vertical
        top = ttk.Frame(self.root, padding=6)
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

        # Paned window vertical: top = preview (Treeview), bottom = mapping (scrollable)
        paned = ttk.Panedwindow(self.root, orient=tk.VERTICAL)
        paned.pack(fill="both", expand=True)

        # Treeview frame with scrollbars
        tree_frame = ttk.Frame(paned)
        self.tree = ttk.Treeview(tree_frame, show='headings')
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        hsb = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

        paned.add(tree_frame, weight=3)

        # Mapping scrollable frame
        map_container = ttk.Frame(paned)
        canvas = tk.Canvas(map_container, borderwidth=0)
        vsb_map = ttk.Scrollbar(map_container, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb_map.set)
        vsb_map.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)

        self.map_inner = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=self.map_inner, anchor='nw')

        def _on_map_config(event):
            canvas.configure(scrollregion=canvas.bbox('all'))

        self.map_inner.bind('<Configure>', _on_map_config)

        paned.add(map_container, weight=2)

        # propriedades iniciais de mapping
        self.map_inner_widgets_created = False

    def select_file(self):
        filepath = filedialog.askopenfilename(filetypes=[("Excel/CSV", "*.xlsx *.csv")])
        if not filepath:
            return
        self.filepath = filepath
        self.lbl_filename.config(text=os.path.basename(filepath))

    def build_mapping_ui(self):
        # Cria os widgets dentro de self.map_inner (scrollable)
        if self.map_inner_widgets_created:
            return
        # limpar
        for w in self.map_inner.winfo_children():
            w.destroy()

        cols = list(self.df.columns) if self.df is not None else []
        options = ['Nenhum'] + cols

        self.destination_fields = [
            'Name','Number','First Name','Last Name','Phone Number','Mobile Number','E-mail Address',
            'Address','City','State','Postal Code','Comment','Id','Info','Presence','Directory','Starred'
        ]

        self.mapping_vars = {}
        self.fixed_vars = {}

        # prefix/suffix
        row = 0
        ttk.Label(self.map_inner, text='Prefixo:').grid(column=0, row=row, sticky='w', padx=4, pady=4)
        self.prefix_var = tk.StringVar()
        ttk.Entry(self.map_inner, textvariable=self.prefix_var, width=40).grid(column=1, row=row, sticky='w', padx=4)
        ttk.Label(self.map_inner, text='Sufixo:').grid(column=2, row=row, sticky='w', padx=4)
        self.suffix_var = tk.StringVar()
        ttk.Entry(self.map_inner, textvariable=self.suffix_var, width=40).grid(column=3, row=row, sticky='w', padx=4)
        row += 1

        for field in self.destination_fields:
            ttk.Label(self.map_inner, text=field+':').grid(column=0, row=row, sticky='w', padx=4, pady=2)
            var = tk.StringVar(value='Nenhum')
            cb = ttk.Combobox(self.map_inner, values=options, textvariable=var, width=30)
            cb.grid(column=1, row=row, sticky='w', padx=4)
            self.mapping_vars[field] = var

            ttk.Label(self.map_inner, text='Valor fixo:').grid(column=2, row=row, sticky='w', padx=4)
            fv = tk.StringVar()
            ttk.Entry(self.map_inner, textvariable=fv, width=30).grid(column=3, row=row, sticky='w', padx=4)
            self.fixed_vars[field] = fv
            row += 1

        btn_auto = ttk.Button(self.map_inner, text='Auto-mapear', command=self.auto_map)
        btn_auto.grid(column=0, row=row, pady=8)

        self.map_inner_widgets_created = True

    def auto_map(self):
        if self.df is None:
            return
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
        self.tree['columns'] = cols
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=140, anchor='w')

        for _, row in self.df.head(200).iterrows():
            # preencher com strings para evitar problemas de tipo e normalizar unicode
            vals = []
            for x in list(row.values):
                s = '' if x is None else str(x)
                try:
                    s = unicodedata.normalize('NFC', s)
                except Exception:
                    pass
                vals.append(s)
            self.tree.insert('', 'end', values=vals)

        # construir UI de mapeamento quando houver dados
        self.build_mapping_ui()

    def convert(self):
        if self.df is None:
            messagebox.showwarning("Aviso", "Carregue e visualize os dados antes de converter.")
            return

        mappings = {}
        for k, v in self.mapping_vars.items():
            val = v.get()
            if val and val != 'Nenhum':
                mappings[k] = val

        fixed = {k: v.get() for k, v in self.fixed_vars.items() if v.get()}

        model = ConversionModel(name='temp', mappings=mappings, prefix=self.prefix_var.get(), suffix=self.suffix_var.get(), fixed_values=fixed)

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

        if not hasattr(self, 'mapping_vars') or not self.map_inner_widgets_created:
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
