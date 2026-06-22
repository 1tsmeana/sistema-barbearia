COR_PRIMARIA = "#C98A3A"
COR_SECUNDARIA = "#8A5625"
COR_FUNDO = "#12100E"
COR_CARD = "#211A16"
COR_CARD_CLARO = "#2C231E"
COR_TEXTO = "#F8F2EA"
COR_TEXTO_SECUNDARIO = "#B9ACA0"
COR_INPUT = "#171411"
COR_BORDA = "#3E3129"
COR_SUCESSO = "#2E8B57"
COR_SUCESSO_HOVER = "#246B45"
COR_ERRO = "#B64A3A"
COR_ERRO_HOVER = "#8F352A"
COR_ALERTA = "#D9952F"
COR_ALERTA_HOVER = "#A96E1F"
COR_DESTAQUE = "#F2C078"
COR_LINHA = "#47372D"

FONTE_TITULO = ("Segoe UI", 34, "bold")
FONTE_TITULO_MENOR = ("Segoe UI", 24, "bold")
FONTE_SUBTITULO = ("Segoe UI", 17)
FONTE_LABEL = ("Segoe UI", 14, "bold")
FONTE_TEXTO = ("Segoe UI", 14)
FONTE_TEXTO_PEQUENO = ("Segoe UI", 12)
FONTE_BOTAO = ("Segoe UI", 14, "bold")
FONTE_LISTA = ("Segoe UI", 13)
FONTE_LISTA_DESTAQUE = ("Segoe UI", 14, "bold")
FONTE_MARCA = ("Segoe UI", 18, "bold")
FONTE_MARCA_PEQUENA = ("Segoe UI", 11)

LARGURA_INPUT = 300
ALTURA_INPUT = 46
LARGURA_BOTAO = 300
ALTURA_BOTAO = 46

LARGURA_BOTAO_PEQUENO = 140
ALTURA_BOTAO_PEQUENO = 38

RAIO_CARD = 22
RAIO_INPUT = 12
RAIO_BOTAO = 12
RAIO_PILL = 999

PADDING_TELA = 30
ESPACAMENTO_PADRAO = 12


def criar_logo_barbearia(master, modo="horizontal"):
    import customtkinter as ctk

    if modo == "vertical":
        logo = ctk.CTkFrame(master, fg_color="transparent")

        emblema = ctk.CTkFrame(
            logo,
            width=88,
            height=88,
            corner_radius=44,
            fg_color=COR_INPUT,
            border_width=2,
            border_color=COR_PRIMARIA
        )
        emblema.pack(pady=(0, 12))
        emblema.pack_propagate(False)

        ctk.CTkLabel(
            emblema,
            text="BI",
            font=("Segoe UI", 30, "bold"),
            text_color=COR_DESTAQUE
        ).place(relx=0.5, rely=0.5, anchor="center")

        ctk.CTkLabel(
            logo,
            text="Barbearia Imperial",
            font=FONTE_TITULO,
            text_color=COR_TEXTO
        ).pack()

        ctk.CTkFrame(logo, height=2, width=150, fg_color=COR_PRIMARIA).pack(pady=(8, 0))
        return logo

    logo = ctk.CTkFrame(master, fg_color="transparent")

    ctk.CTkLabel(
        logo,
        text="Barbearia Imperial",
        font=FONTE_MARCA,
        text_color=COR_DESTAQUE
    ).pack(padx=6, pady=10)

    return logo
