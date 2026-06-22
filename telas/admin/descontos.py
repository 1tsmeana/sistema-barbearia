import customtkinter as ctk
from tkinter import messagebox

from banco import (
    cadastrar_desconto,
    listar_descontos,
    atualizar_desconto,
    excluir_desconto
)

from utils.estilos import *


class TelaDescontos(ctk.CTkToplevel):
    def __init__(self, master=None):
        super().__init__(master)

        self.title("Descontos")
        self.geometry("1000x800")
        self.resizable(False, False)
        self.configure(fg_color=COR_FUNDO)

        self.desconto_selecionado = None

        self.criar_interface()
        self.carregar_descontos()

    def criar_interface(self):
        titulo = ctk.CTkLabel(
            self,
            text="Descontos",
            font=FONTE_TITULO,
            text_color=COR_TEXTO
        )
        titulo.pack(pady=(25, 5))

        subtitulo = ctk.CTkLabel(
            self,
            text="Cadastre e gerencie descontos da barbearia",
            font=FONTE_SUBTITULO,
            text_color=COR_TEXTO_SECUNDARIO
        )
        subtitulo.pack(pady=(0, 20))

        card_formulario = ctk.CTkFrame(
            self,
            fg_color=COR_CARD,
            corner_radius=RAIO_CARD
        )
        card_formulario.pack(padx=30, pady=(10, 5), fill="x")

        self.entry_codigo = self.criar_input(card_formulario, "Código", 0, 0)
        self.entry_porcentagem = self.criar_input(card_formulario, "Porcentagem", 0, 1)
        self.entry_descricao = self.criar_input(card_formulario, "Descrição", 0, 2)

        frame_botoes = ctk.CTkFrame(
            card_formulario,
            fg_color="transparent"
        )
        frame_botoes.grid(
            row=1,
            column=0,
            columnspan=3,
            pady=(15, 20)
        )

        self.criar_botao(
            frame_botoes,
            "Cadastrar",
            self.cadastrar,
            0,
            0,
            COR_PRIMARIA,
            COR_SECUNDARIA
        )

        self.criar_botao(
            frame_botoes,
            "Limpar",
            self.limpar_campos,
            0,
            1,
            COR_ALERTA,
            "#A86A00"
        )

        label_lista = ctk.CTkLabel(
            self,
            text="Lista de Descontos",
            font=FONTE_SUBTITULO,
            text_color=COR_TEXTO
        )
        label_lista.pack(pady=(18, 5))

        self.frame_lista = ctk.CTkScrollableFrame(
            self,
            fg_color=COR_CARD,
            corner_radius=RAIO_CARD
        )
        self.frame_lista.pack(
            fill="both",
            expand=True,
            padx=30,
            pady=(5, 15)
        )

        ctk.CTkButton(
            self,
            text="Voltar",
            width=LARGURA_BOTAO,
            height=ALTURA_BOTAO,
            corner_radius=RAIO_BOTAO,
            font=FONTE_BOTAO,
            fg_color=COR_PRIMARIA,
            hover_color=COR_SECUNDARIA,
            command=self.destroy
        ).pack(pady=(0, 20))

    def criar_input(self, local, placeholder, linha, coluna):
        entrada = ctk.CTkEntry(
            local,
            placeholder_text=placeholder,
            width=260,
            height=ALTURA_INPUT,
            corner_radius=RAIO_INPUT,
            font=FONTE_TEXTO,
            fg_color=COR_INPUT,
            border_color=COR_BORDA,
            text_color=COR_TEXTO
        )
        entrada.grid(row=linha, column=coluna, padx=10, pady=15)
        return entrada

    def criar_botao(self, local, texto, comando, linha, coluna, cor, hover):
        ctk.CTkButton(
            local,
            text=texto,
            width=140,
            height=40,
            corner_radius=RAIO_BOTAO,
            font=FONTE_BOTAO,
            fg_color=cor,
            hover_color=hover,
            command=comando
        ).grid(row=linha, column=coluna, padx=6)

    def cadastrar(self):
        codigo = self.entry_codigo.get().strip()
        porcentagem = self.entry_porcentagem.get().strip()
        descricao = self.entry_descricao.get().strip()

        if not codigo or not porcentagem:
            messagebox.showwarning(
                "Atenção",
                "Preencha código e porcentagem."
            )
            return

        try:
            porcentagem = float(porcentagem.replace(",", "."))
        except ValueError:
            messagebox.showerror(
                "Erro",
                "Porcentagem inválida."
            )
            return

        cadastrar_desconto(codigo, porcentagem, descricao)

        self.limpar_campos()
        self.carregar_descontos()

        messagebox.showinfo(
            "Sucesso",
            "Desconto cadastrado."
        )

    def carregar_descontos(self):
        for widget in self.frame_lista.winfo_children():
            widget.destroy()

        descontos = listar_descontos()

        for desconto in descontos:
            item = ctk.CTkFrame(
                self.frame_lista,
                fg_color=COR_INPUT,
                corner_radius=RAIO_BOTAO
            )
            item.pack(fill="x", pady=6, padx=8)

            texto = (
                f"Código: {desconto[1]}  |  "
                f"{desconto[2]:.2f}%  |  "
                f"{desconto[3]}"
            )

            label = ctk.CTkLabel(
                item,
                text=texto,
                font=FONTE_LISTA,
                text_color=COR_TEXTO,
                anchor="w"
            )
            label.pack(side="left", fill="x", expand=True, padx=15, pady=10)

            botao_editar = ctk.CTkButton(
                item,
                text="Editar",
                width=60,
                height=30,
                corner_radius=8,
                fg_color="transparent",
                border_width=1,
                border_color=COR_PRIMARIA,
                text_color=COR_PRIMARIA,
                hover_color=COR_SECUNDARIA,
                command=lambda d=desconto: self.selecionar_desconto(d)
            )
            botao_editar.pack(side="left", padx=5)

            botao_excluir = ctk.CTkButton(
                item,
                text="Excluir",
                width=60,
                height=30,
                corner_radius=8,
                fg_color="transparent",
                border_width=1,
                border_color=COR_ERRO,
                text_color=COR_ERRO,
                hover_color="#8B0000",
                command=lambda d=desconto: self.excluir_desconto_direto(d)
            )
            botao_excluir.pack(side="left", padx=(5, 10))

    def selecionar_desconto(self, desconto):
        self.desconto_selecionado = desconto

        self.entry_codigo.delete(0, "end")
        self.entry_porcentagem.delete(0, "end")
        self.entry_descricao.delete(0, "end")

        self.entry_codigo.insert(0, desconto[1])
        self.entry_porcentagem.insert(0, str(desconto[2]))

        if desconto[3]:
            self.entry_descricao.insert(0, desconto[3])

    def editar(self):
        if self.desconto_selecionado is None:
            messagebox.showwarning(
                "Atenção",
                "Selecione um desconto."
            )
            return

        codigo = self.entry_codigo.get().strip()
        porcentagem = self.entry_porcentagem.get().strip()
        descricao = self.entry_descricao.get().strip()

        if not codigo or not porcentagem:
            messagebox.showwarning(
                "Atenção",
                "Preencha código e porcentagem."
            )
            return

        try:
            porcentagem = float(porcentagem.replace(",", "."))
        except ValueError:
            messagebox.showerror(
                "Erro",
                "Porcentagem inválida."
            )
            return

        atualizar_desconto(
            self.desconto_selecionado[0],
            codigo,
            porcentagem,
            descricao
        )

        self.limpar_campos()
        self.carregar_descontos()

        messagebox.showinfo(
            "Sucesso",
            "Desconto atualizado."
        )

    def excluir(self):
        if self.desconto_selecionado is None:
            messagebox.showwarning(
                "Atenção",
                "Selecione um desconto."
            )
            return

        confirmar = messagebox.askyesno(
            "Excluir",
            "Deseja excluir este desconto?"
        )

        if confirmar:
            excluir_desconto(self.desconto_selecionado[0])
            self.limpar_campos()
            self.carregar_descontos()

            messagebox.showinfo(
                "Sucesso",
                "Desconto excluído."
            )

    def excluir_desconto_direto(self, desconto):
        confirmar = messagebox.askyesno(
            "Excluir",
            f"Deseja excluir o desconto '{desconto[1]}'?"
        )

        if confirmar:
            excluir_desconto(desconto[0])

            self.limpar_campos()
            self.carregar_descontos()

            messagebox.showinfo(
                "Sucesso",
                "Desconto excluído."
            )

    def limpar_campos(self):
        self.desconto_selecionado = None

        self.entry_codigo.delete(0, "end")
        self.entry_porcentagem.delete(0, "end")
        self.entry_descricao.delete(0, "end")