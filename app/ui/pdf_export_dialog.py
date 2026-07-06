import customtkinter as ctk


class PdfExportDialog(ctk.CTkToplevel):
    """Diálogo modal moderno para seleção do tipo de ordenação antes de exportar o PDF."""
    
    def __init__(self, parent):
        super().__init__(parent)
        self.title("Opções de Exportação PDF")
        self.geometry("380x220")
        self.resizable(False, False)
        
        # Garante foco no diálogo e o torna modal
        self.grab_set()
        
        self.result = None
        
        # Centralizar na janela pai
        self.update_idletasks()
        parent_x = parent.winfo_rootx()
        parent_y = parent.winfo_rooty()
        parent_width = parent.winfo_width()
        parent_height = parent.winfo_height()
        
        x = parent_x + (parent_width // 2) - (380 // 2)
        y = parent_y + (parent_height // 2) - (220 // 2)
        self.geometry(f"+{x}+{y}")
        
        self.create_widgets()
        
    def create_widgets(self):
        # Frame de fundo
        main_frame = ctk.CTkFrame(self, corner_radius=10)
        main_frame.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Título / Instrução
        lbl_instruction = ctk.CTkLabel(
            main_frame, 
            text="Como deseja organizar a lista no PDF?", 
            font=("Segoe UI", 13, "bold")
        )
        lbl_instruction.pack(pady=(15, 15))
        
        # Variável para o RadioButton
        self.sort_var = ctk.StringVar(value="alphabetical")
        
        # Opções
        self.rb_alpha = ctk.CTkRadioButton(
            main_frame, 
            text="Ordem Alfabética (por nome do colaborador)", 
            variable=self.sort_var, 
            value="alphabetical",
            font=("Segoe UI", 11)
        )
        self.rb_alpha.pack(anchor="w", padx=25, pady=5)
        
        self.rb_sector = ctk.CTkRadioButton(
            main_frame, 
            text="Por Setor (agrupando por departamento)", 
            variable=self.sort_var, 
            value="sector",
            font=("Segoe UI", 11)
        )
        self.rb_sector.pack(anchor="w", padx=25, pady=5)
        
        # Frame para os botões de ação
        btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
        btn_frame.pack(fill="x", side="bottom", pady=(0, 10), padx=15)
        
        # Botões
        self.btn_cancel = ctk.CTkButton(
            btn_frame, 
            text="Cancelar", 
            command=self.on_cancel, 
            width=100, 
            fg_color="#718096", 
            hover_color="#4A5568"
        )
        self.btn_cancel.pack(side="left", padx=(0, 10))
        
        self.btn_export = ctk.CTkButton(
            btn_frame, 
            text="Confirmar", 
            command=self.on_confirm, 
            width=100,
            fg_color="#1f538d",
            hover_color="#14365d"
        )
        self.btn_export.pack(side="right")
        
        # Bind do fechamento da janela
        self.protocol("WM_DELETE_WINDOW", self.on_cancel)
        
    def on_confirm(self):
        self.result = self.sort_var.get()
        self.grab_release()
        self.destroy()
        
    def on_cancel(self):
        self.result = None
        self.grab_release()
        self.destroy()
