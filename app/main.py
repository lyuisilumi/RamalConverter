import customtkinter as ctk
from app.ui.main_window import MainWindow

def main():
    ctk.set_appearance_mode("System")  # Opções: "System", "Light", "Dark"
    ctk.set_default_color_theme("blue")  # Opções: "blue", "green", "dark-blue"
    
    root = ctk.CTk()
    app = MainWindow(root)
    root.mainloop()


if __name__ == '__main__':
    main()
