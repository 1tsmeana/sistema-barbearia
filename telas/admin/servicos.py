import customtkinter as ctk
from tkinter import messagebox

from banco import (
    cadastrar_servico,
    listar_servicos,
    atualizar_servico,
    excluir_servico
)

from utils.estilos import *


class TelaServicos(ctk.CTkToplevel):
    def __init__(self, master=None):
        super().__init__(master)

        self.title("Serviços")
        self.geometry("1000x850")
        self.resizable(False, False)
        self.configure(fg_color=COR_FUNDO)

        self.servico_selecionado = None

        self.criar_interface()
        self.carregar_servicos()

    def criar_interface(self):

        titulo = ctk.CTkLabel(
            self,
            text="Serviços",
            font=FONTE_TITULO,
            text_color=COR_TEXTO
        )
        titulo.pack(pady=(25, 5))

        subtitulo = ctk.CTkLabel(
            self,
            text="Gerenciamento de serviços da barbearia",
            font=FONTE_SUBTITULO,
            text_color=COR_TEXTO_SECUNDARIO
        )
        subtitulo.pack(pady=(0, 20))

        card_formulario = ctk.CTkFrame(
            self,
            fg_color=COR_CARD,
            corner_radius=RAIO_CARD
        )
        card_formulario.pack(padx=30, pady=10, fill="x")

        self.entry_nome = ctk.CTkEntry(
            card_formulario,
            placeholder_text="Nome",
            width=LARGURA_INPUT,
            height=ALTURA_INPUT,
            corner_radius=RAIO_INPUT,
            font=FONTE_TEXTO,
            fg_color=COR_INPUT,
            border_color=COR_BORDA,
            text_color=COR_TEXTO
        )
        self.entry_nome.pack(pady=(20, 8))

        self.entry_descricao = ctk.CTkEntry(
            card_formulario,
            placeholder_text="Descrição",
            width=LARGURA_INPUT,
            height=ALTURA_INPUT,
            corner_radius=RAIO_INPUT,
            font=FONTE_TEXTO,
            fg_color=COR_INPUT,
            border_color=COR_BORDA,
            text_color=COR_TEXTO
        )
        self.entry_descricao.pack(pady=8)

        self.entry_valor = ctk.CTkEntry(
            card_formulario,
            placeholder_text="Valor",
            width=LARGURA_INPUT,
            height=ALTURA_INPUT,
            corner_radius=RAIO_INPUT,
            font=FONTE_TEXTO,
            fg_color=COR_INPUT,
            border_color=COR_BORDA,
            text_color=COR_TEXTO
        )
        self.entry_valor.pack(pady=8)

        frame_botoes = ctk.CTkFrame(
            card_formulario,
            fg_color="transparent"
        )
        frame_botoes.pack(pady=(12, 20))

        self.criar_botao(frame_botoes, "Cadastrar", self.cadastrar, 0, 0, COR_PRIMARIA, COR_SECUNDARIA)
        self.criar_botao(frame_botoes, "Limpar", self.limpar_campos, 0, 1, COR_ALERTA, "#A86A00")

        label_lista = ctk.CTkLabel(
            self,
            text="Lista de Serviços",
            font=FONTE_SUBTITULO,
            text_color=COR_TEXTO
        )
        label_lista.pack(pady=(15, 5))

        self.frame_lista = ctk.CTkScrollableFrame(
            self,
            fg_color=COR_CARD,
            corner_radius=RAIO_CARD
        )
        self.frame_lista.pack(fill="both", expand=True, padx=30, pady=10)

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
        ).pack(pady=(5, 20))

    def criar_botao(self, local, texto, comando, linha, coluna, cor, hover):
        ctk.CTkButton(
            local,
            text=texto,
            width=120,
            height=40,
            corner_radius=RAIO_BOTAO,
            font=FONTE_BOTAO,
            fg_color=cor,
            hover_color=hover,
            command=comando
        ).grid(row=linha, column=coluna, padx=6)

    def cadastrar(self):
        nome = self.entry_nome.get().strip()
        descricao = self.entry_descricao.get().strip()
        valor = self.entry_valor.get().strip()

        if not nome or not valor:
            messagebox.showwarning("Atenção", "Preencha nome e valor.")
            return

        try:
            valor = float(valor.replace(",", "."))
        except ValueError:
            messagebox.showerror("Erro", "Valor inválido.")
            return

        cadastrar_servico(nome, descricao, valor)

        self.limpar_campos()
        self.carregar_servicos()

        messagebox.showinfo("Sucesso", "Serviço cadastrado.")

    def carregar_servicos(self):

        for widget in self.frame_lista.winfo_children():
            widget.destroy()

        servicos = listar_servicos()

        for servico in servicos:

            item = ctk.CTkFrame(
                self.frame_lista,
                fg_color=COR_INPUT,
                corner_radius=RAIO_BOTAO
            )
            item.pack(fill="x", pady=6, padx=8)

            texto = (
                f"{servico[1]}  |  "
                f"{servico[2]}  |  "
                f"R$ {servico[3]:.2f}"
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
                command=lambda s=servico: self.selecionar_servico(s)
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
                command=lambda s=servico: self.excluir_servico_direto(s)
            )
            botao_excluir.pack(side="left", padx=(5, 10))
    def editar(self):

        if self.servico_selecionado is None:
            messagebox.showwarning("Atenção", "Selecione um serviço.")
            return

        nome = self.entry_nome.get().strip()
        descricao = self.entry_descricao.get().strip()

        try:
            valor = float(self.entry_valor.get().replace(",", "."))
        except ValueError:
            messagebox.showerror("Erro", "Valor inválido.")
            return

        atualizar_servico(
            self.servico_selecionado[0],
            nome,
            descricao,
            valor
        )

        self.limpar_campos()
        self.carregar_servicos()

        messagebox.showinfo("Sucesso", "Serviço atualizado.")

    def excluir(self):

        if self.servico_selecionado is None:
            messagebox.showwarning("Atenção", "Selecione um serviço.")
            return

        confirmar = messagebox.askyesno(
            "Excluir",
            "Deseja excluir este serviço?"
        )

        if confirmar:
            excluir_servico(self.servico_selecionado[0])

            self.limpar_campos()
            self.carregar_servicos()

            messagebox.showinfo("Sucesso", "Serviço excluído.")

    def excluir_servico_direto(self, servico):

        confirmar = messagebox.askyesno(
            "Excluir",
            f"Deseja excluir o serviço '{servico[1]}'?"
        )

        if confirmar:
            excluir_servico(servico[0])

            self.limpar_campos()
            self.carregar_servicos()

            messagebox.showinfo(
                "Sucesso",
                "Serviço excluído."
            )

    def limpar_campos(self):

        self.servico_selecionado = None

        self.entry_nome.delete(0, "end")
        self.entry_descricao.delete(0, "end")
        self.entry_valor.delete(0, "end")