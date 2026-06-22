import customtkinter as ctk
from tkinter import messagebox

from banco import verificar_login
from utils.estilos import *

from telas.admin.dashboard_admin import DashboardAdmin
from telas.recepcionista.dashboard_recep import DashboardRecep
from telas.profissional.dashboard_prof import DashboardProf


class Login(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Sistema Barbearia - Login")
        self.geometry("640x700")
        self.resizable(False, False)
        self.configure(fg_color=COR_FUNDO)

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")

        self.criar_interface()

    def criar_interface(self):
        fundo = ctk.CTkFrame(self, fg_color=COR_FUNDO)
        fundo.pack(fill="both", expand=True, padx=34, pady=34)

        card = ctk.CTkFrame(
            fundo,
            width=500,
            height=590,
            corner_radius=RAIO_CARD,
            fg_color=COR_CARD,
            border_width=1,
            border_color=COR_BORDA
        )
        card.place(relx=0.5, rely=0.5, anchor="center")
        card.pack_propagate(False)

        criar_logo_barbearia(card, modo="vertical").pack(pady=(38, 14))

        subtitulo = ctk.CTkLabel(
            card,
            text="Acesse o painel do sistema",
            font=FONTE_SUBTITULO,
            text_color=COR_TEXTO_SECUNDARIO
        )
        subtitulo.pack(pady=(0, 28))

        ctk.CTkLabel(card, text="E-mail", font=FONTE_LABEL, text_color=COR_TEXTO).pack(anchor="w", padx=92, pady=(0, 6))
        self.email_entry = ctk.CTkEntry(
            card,
            width=LARGURA_INPUT,
            height=ALTURA_INPUT,
            placeholder_text="seuemail@exemplo.com",
            font=FONTE_TEXTO,
            fg_color=COR_INPUT,
            border_color=COR_BORDA,
            corner_radius=RAIO_INPUT,
            text_color=COR_TEXTO
        )
        self.email_entry.pack(pady=(0, 14))

        ctk.CTkLabel(card, text="Senha", font=FONTE_LABEL, text_color=COR_TEXTO).pack(anchor="w", padx=92, pady=(0, 6))
        self.senha_entry = ctk.CTkEntry(
            card,
            width=LARGURA_INPUT,
            height=ALTURA_INPUT,
            placeholder_text="Digite sua senha",
            show="*",
            font=FONTE_TEXTO,
            fg_color=COR_INPUT,
            border_color=COR_BORDA,
            corner_radius=RAIO_INPUT,
            text_color=COR_TEXTO
        )
        self.senha_entry.pack(pady=(0, 8))

        botao_entrar = ctk.CTkButton(
            card,
            text="Entrar no sistema",
            width=LARGURA_BOTAO,
            height=ALTURA_BOTAO,
            corner_radius=RAIO_BOTAO,
            font=FONTE_BOTAO,
            fg_color=COR_PRIMARIA,
            hover_color=COR_SECUNDARIA,
            text_color="#1B120B",
            command=self.fazer_login
        )
        botao_entrar.pack(pady=(24, 18))

        ctk.CTkFrame(card, height=1, fg_color=COR_LINHA).pack(fill="x", padx=78, pady=(6, 18))

    def fazer_login(self):
        email = self.email_entry.get()
        senha = self.senha_entry.get()

        if email.strip() == "" or senha.strip() == "":
            messagebox.showwarning("Atenção", "Preencha e-mail e senha.")
            return

        usuario = verificar_login(email, senha)

        if usuario:
            id_usuario, email_usuario, perfil = usuario
            self.destroy()

            if perfil in ("admin", "administrador"):
                app = DashboardAdmin()
            elif perfil == "recepcionista":
                app = DashboardRecep()
            elif perfil in ("profissional", "barbeiro"):
                app = DashboardProf()
            else:
                messagebox.showerror("Erro", "Perfil de usuário não reconhecido.")
                return

            app.mainloop()
        else:
            messagebox.showerror("Erro", "E-mail ou senha incorretos.")
