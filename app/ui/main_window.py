import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import unicodedata
import customtkinter as ctk
from PIL import Image, ImageTk, ImageDraw
from app.services.io_service import IOService
from app.services.conversion_service import ConversionService
from app.services.model_service import ModelService
from app.services.pdf_service import PDFService
from app.ui.pdf_export_dialog import PdfExportDialog
from app.models.model import ConversionModel


def add_rounded_corners(im, radius):
    mask = Image.new('L', im.size, 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle((0, 0) + im.size, radius, fill=255)
    
    im = im.convert("RGBA")
    output = Image.new('RGBA', im.size, (0, 0, 0, 0))
    output.paste(im, (0, 0), mask=mask)
    return output


class MainWindow:
    def __init__(self, root: ctk.CTk):
        self.root = root
        root.title("RamalConverter")
        root.geometry("1000x680")
        
        try:
            import ctypes
            myappid = 'lyuis.ramalconverter.app.1.0'
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(myappid)
        except Exception as e:
            print(f"Erro ao configurar AppUserModelID da barra de tarefas: {e}")
        
        try:
            current_dir = os.path.dirname(os.path.abspath(__file__))
            ico_path = os.path.join(current_dir, "logo.ico")
            if os.path.exists(ico_path):
                root.iconbitmap(ico_path)
        except Exception as e:
            print(f"Erro ao definir ícone da janela: {e}")

        self.io = IOService()
        self.converter = ConversionService()
        self.model_service = ModelService()
        self.pdf_service = PDFService()
        self.filepath = None
        self.df = None
        self.mode_var = tk.StringVar(value="custom")
        self.prefix_var = tk.StringVar()
        self.suffix_var = tk.StringVar()
        self.create_widgets()

    def configure_treeview_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        
        is_dark = ctk.get_appearance_mode() == "Dark"
        
        bg_color = "#2b2b2b" if is_dark else "#f9f9f9"
        fg_color = "#ffffff" if is_dark else "#000000"
        header_bg = "#212121" if is_dark else "#d3d3d3"
        header_fg = "#ffffff" if is_dark else "#000000"
        select_bg = "#1f538d" if is_dark else "#1f77b4"
        
        style.configure("Treeview",
            background=bg_color,
            foreground=fg_color,
            rowheight=25,
            fieldbackground=bg_color,
            bordercolor=bg_color,
            borderwidth=0
        )
        style.map('Treeview', background=[('selected', select_bg)], foreground=[('selected', 'white')])
        
        style.configure("Treeview.Heading",
            background=header_bg,
            foreground=header_fg,
            relief="flat",
            font=("Segoe UI", 9, "bold")
        )
        style.map("Treeview.Heading",
            background=[('active', select_bg)],
            foreground=[('active', 'white')]
        )

    def create_widgets(self):
        # Configurar estilo moderno para o Treeview
        self.configure_treeview_style()

        # Layout principal: topo com botões 
        top = ctk.CTkFrame(self.root, corner_radius=0)
        top.pack(fill="x", padx=0, pady=0)


        btn_select = ctk.CTkButton(top, text="Selecionar Arquivo", command=self.select_file, width=130)
        btn_select.pack(side="left", padx=8, pady=10)

        self.lbl_filename = ctk.CTkLabel(top, text="Nenhum arquivo selecionado", font=("Segoe UI", 11, "italic"))
        self.lbl_filename.pack(side="left", padx=8, pady=10)

        # Seletor de Modo de Conversão
        ctk.CTkLabel(top, text="Modo:", font=("Segoe UI", 11, "bold")).pack(side="left", padx=5, pady=10)
        self.cb_mode = ctk.CTkComboBox(top, values=["MicroSIP", "IntraNet"], command=self.on_mode_change, width=190)
        self.cb_mode.pack(side="left", padx=5, pady=10)
        self.cb_mode.set("MicroSIP")

        btn_preview = ctk.CTkButton(top, text="Visualizar Dados", command=self.preview_data, width=130)
        btn_preview.pack(side="left", padx=5, pady=10)

        btn_convert = ctk.CTkButton(top, text="Converter", command=self.convert, width=100, fg_color="#2b7337", hover_color="#1e5226")
        btn_convert.pack(side="left", padx=5, pady=10)

        btn_pdf = ctk.CTkButton(top, text="Exportar PDF", command=self.export_pdf, width=110, fg_color="#b32424", hover_color="#8c1c1c")
        btn_pdf.pack(side="left", padx=5, pady=10)

        btn_save_model = ctk.CTkButton(top, text="Salvar Modelo", command=self.save_model, width=120)
        btn_save_model.pack(side="left", padx=5, pady=10)

        btn_load_model = ctk.CTkButton(top, text="Carregar Modelo", command=self.load_model, width=120)
        btn_load_model.pack(side="left", padx=5, pady=10)

        # Paned window vertical (mantemos para redimensionamento flexível da tabela e mapeamentos)
        paned = ttk.Panedwindow(self.root, orient=tk.VERTICAL)
        paned.pack(fill="both", expand=True, padx=10, pady=10)
        tree_pane = ttk.Frame(paned)
        paned.add(tree_pane, weight=3)

        tree_frame = ctk.CTkFrame(tree_pane, corner_radius=6)
        tree_frame.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(tree_frame, show='headings')
        
        vsb = ctk.CTkScrollbar(tree_frame, orientation="vertical", command=self.tree.yview)
        hsb = ctk.CTkScrollbar(tree_frame, orientation="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        
        self.tree.grid(row=0, column=0, sticky='nsew')
        vsb.grid(row=0, column=1, sticky='ns')
        hsb.grid(row=1, column=0, sticky='ew')
        tree_frame.rowconfigure(0, weight=1)
        tree_frame.columnconfigure(0, weight=1)

        map_pane = ttk.Frame(paned)
        paned.add(map_pane, weight=2)
        self.map_container = ctk.CTkScrollableFrame(map_pane, label_text="Configuração de Mapeamento de Campos", corner_radius=6)
        self.map_container.pack(fill="both", expand=True)
        self.map_inner = ctk.CTkFrame(self.map_container, fg_color="transparent")
        self.map_inner.pack(fill="both", expand=True)

        # Propriedades iniciais de mapping
        self.map_inner_widgets_created = False

    def select_file(self):
        filepath = filedialog.askopenfilename(filetypes=[("Excel/CSV", "*.xlsx *.csv")])
        if not filepath:
            return
        self.filepath = filepath
        self.lbl_filename.configure(text=os.path.basename(filepath))

    def on_mode_change(self, value):
        if value == "IntraNet":
            self.mode_var.set("simplified")
        else:
            self.mode_var.set("custom")
        if self.df is not None:
            self.build_mapping_ui()

    def build_mapping_ui(self):
        # Limpar widgets antigos
        for w in self.map_inner.winfo_children():
            w.destroy()

        cols = list(self.df.columns) if self.df is not None else []
        options = ['Nenhum'] + cols

        self.mapping_vars = {}
        self.fixed_vars = {}

        mode = self.mode_var.get()

        if mode == "simplified":
            # Novo Padrão de 4 colunas
            row = 0
            
            ctk.CTkLabel(self.map_inner, text='Coluna do Número (Ramal):', font=("Segoe UI", 11)).grid(column=0, row=row, sticky='w', padx=10, pady=5)
            var_num = tk.StringVar(value='Nenhum')
            cb_num = ctk.CTkComboBox(self.map_inner, values=options, variable=var_num, width=180)
            cb_num.grid(column=1, row=row, sticky='w', padx=10, pady=5)
            self.mapping_vars['Numero'] = var_num
            row += 1

            # Campo Nome/Descrição
            ctk.CTkLabel(self.map_inner, text='Coluna do Nome/Descrição:', font=("Segoe UI", 11)).grid(column=0, row=row, sticky='w', padx=10, pady=5)
            var_name = tk.StringVar(value='Nenhum')
            cb_name = ctk.CTkComboBox(self.map_inner, values=options, variable=var_name, width=180)
            cb_name.grid(column=1, row=row, sticky='w', padx=10, pady=5)
            self.mapping_vars['Nome/Descricao'] = var_name
            row += 1

            # Campo Unidade 
            ctk.CTkLabel(self.map_inner, text='Unidade Padrão:', font=("Segoe UI", 11)).grid(column=0, row=row, sticky='w', padx=10, pady=5)
            fv_unit = tk.StringVar(value='Pirapozinho')
            entry_unit = ctk.CTkEntry(self.map_inner, textvariable=fv_unit, width=180)
            entry_unit.grid(column=1, row=row, sticky='w', padx=10, pady=5)
            self.fixed_vars['Unidade'] = fv_unit
            row += 1
        else:
            # Modo clássico customizado
            self.destination_fields = [
                'Name','Number','First Name','Last Name','Phone Number','Mobile Number','E-mail Address',
                'Address','City','State','Postal Code','Comment','Id','Info','Presence','Directory','Starred'
            ]

            # prefix/suffix
            row = 0
            ctk.CTkLabel(self.map_inner, text='Prefixo:', font=("Segoe UI", 11, "bold")).grid(column=0, row=row, sticky='w', padx=10, pady=10)
            ctk.CTkEntry(self.map_inner, textvariable=self.prefix_var, width=180).grid(column=1, row=row, sticky='w', padx=10, pady=10)
            
            ctk.CTkLabel(self.map_inner, text='Sufixo:', font=("Segoe UI", 11, "bold")).grid(column=2, row=row, sticky='w', padx=10, pady=10)
            ctk.CTkEntry(self.map_inner, textvariable=self.suffix_var, width=180).grid(column=3, row=row, sticky='w', padx=10, pady=10)
            row += 1

            for field in self.destination_fields:
                ctk.CTkLabel(self.map_inner, text=field+':', font=("Segoe UI", 11)).grid(column=0, row=row, sticky='w', padx=10, pady=5)
                var = tk.StringVar(value='Nenhum')
                cb = ctk.CTkComboBox(self.map_inner, values=options, variable=var, width=180)
                cb.grid(column=1, row=row, sticky='w', padx=10, pady=5)
                self.mapping_vars[field] = var

                ctk.CTkLabel(self.map_inner, text='Valor fixo:', font=("Segoe UI", 11)).grid(column=2, row=row, sticky='w', padx=10, pady=5)
                fv = tk.StringVar()
                ctk.CTkEntry(self.map_inner, textvariable=fv, width=180).grid(column=3, row=row, sticky='w', padx=10, pady=5)
                self.fixed_vars[field] = fv
                row += 1

    def auto_map(self):
        if self.df is None:
            return
            
        mode = self.mode_var.get()
        if mode == "simplified":
            # 1. Numero
            best_num = 'Nenhum'
            for c in self.df.columns:
                cl = c.lower()
                if 'extension' in cl or 'numero' in cl or 'num' in cl or 'ramal' in cl:
                    best_num = c
                    break
            if 'Numero' in self.mapping_vars:
                self.mapping_vars['Numero'].set(best_num)

            # 2. Nome/Descrição
            best_name = 'Nenhum'
            for c in self.df.columns:
                cl = c.lower()
                if 'display' in cl or 'name' in cl or 'nome' in cl or 'desc' in cl:
                    best_name = c
                    break
            if 'Nome/Descricao' in self.mapping_vars:
                self.mapping_vars['Nome/Descricao'].set(best_name)
        else:
            # Modo clássico customizado
            for dest in self.destination_fields:
                best = 'Nenhum'
                dlow = dest.lower()
                for c in self.df.columns:
                    cl = c.lower()
                    if dlow in cl or cl in dlow:
                        best = c
                        break
                if dest in self.mapping_vars:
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
            vals = []
            for x in list(row.values):
                s = '' if x is None else str(x)
                try:
                    s = unicodedata.normalize('NFC', s)
                except Exception:
                    pass
                vals.append(s)
            self.tree.insert('', 'end', values=vals)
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

        model = ConversionModel(
            name='temp',
            mappings=mappings,
            prefix=self.prefix_var.get(),
            suffix=self.suffix_var.get(),
            fixed_values=fixed,
            mode=self.mode_var.get()
        )

        outdir = filedialog.askdirectory()
        if not outdir:
            return

        try:
            outpath = self.converter.convert_dataframe(self.df, model, outdir, mode=model.mode)
        except Exception as e:
            messagebox.showerror('Erro', str(e))
            return

        messagebox.showinfo('Sucesso', f'Arquivo exportado:\n{outpath}')

    def export_pdf(self):
        if self.df is None:
            messagebox.showwarning("Aviso", "Carregue e visualize os dados antes de exportar.")
            return

        dialog = PdfExportDialog(self.root)
        self.root.wait_window(dialog)
        
        if not dialog.result:
            return

        output_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")],
            title="Salvar Lista de Ramais como PDF"
        )
        if not output_path:
            return

        mappings = {}
        for k, v in self.mapping_vars.items():
            val = v.get()
            if val and val != 'Nenhum':
                mappings[k] = val

        fixed = {k: v.get() for k, v in self.fixed_vars.items() if v.get()}

        model = ConversionModel(
            name='temp',
            mappings=mappings,
            prefix=self.prefix_var.get(),
            suffix=self.suffix_var.get(),
            fixed_values=fixed,
            mode=self.mode_var.get()
        )

        try:
            self.pdf_service.generate_pdf(
                df=self.df,
                model=model,
                sort_by=dialog.result,
                output_path=output_path
            )
            messagebox.showinfo("Sucesso", f"Lista de ramais exportada com sucesso em:\n{output_path}")
        except Exception as e:
            messagebox.showerror("Erro ao exportar PDF", str(e))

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
        model = ConversionModel(
            name=os.path.basename(name),
            mappings=mappings,
            prefix=self.prefix_var.get(),
            suffix=self.suffix_var.get(),
            fixed_values=fixed,
            mode=self.mode_var.get()
        )
        try:
            self.model_service.save(model, name)
            messagebox.showinfo('Sucesso', f'Modelo salvo com sucesso em:\n{name}')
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

        # Ajustar a UI para o modo carregado
        mode = getattr(model, 'mode', 'custom')
        self.mode_var.set(mode)
        
        if mode == "simplified":
            self.cb_mode.set("IntraNet")
        else:
            self.cb_mode.set("MicroSIP")

        self.build_mapping_ui()
        for var in self.mapping_vars.values():
            var.set('Nenhum')
        for var in self.fixed_vars.values():
            var.set('')
        self.prefix_var.set('')
        self.suffix_var.set('')

        for k, v in model.mappings.items():
            if k in self.mapping_vars:
                self.mapping_vars[k].set(v)
        for k, v in model.fixed_values.items():
            if k in self.fixed_vars:
                self.fixed_vars[k].set(v)
        self.prefix_var.set(model.prefix or '')
        self.suffix_var.set(model.suffix or '')
        messagebox.showinfo('Sucesso', 'Modelo carregado com sucesso!')
