import customtkinter as ctk
from tkinter import messagebox

from banco import (
    cadastrar_profissional,
    listar_profissionais,
    atualizar_profissional,
    excluir_profissional
)

from utils.estilos import *


class TelaProfissionais(ctk.CTkToplevel):
    def __init__(self, master=None):
        super().__init__(master)

        self.title("Profissionais")
        self.geometry("1000x850")
        self.resizable(False, False)
        self.configure(fg_color=COR_FUNDO)

        self.profissional_selecionado = None

        self.criar_interface()
        self.carregar_profissionais()

    def criar_interface(self):
        titulo = ctk.CTkLabel(
            self,
            text="Profissionais",
            font=FONTE_TITULO,
            text_color=COR_TEXTO
        )
        titulo.pack(pady=(25, 5))

        subtitulo = ctk.CTkLabel(
            self,
            text="Cadastre e gerencie os profissionais da equipe",
            font=FONTE_SUBTITULO,
            text_color=COR_TEXTO_SECUNDARIO
        )
        subtitulo.pack(pady=(0, 20))

        card_formulario = ctk.CTkFrame(
            self,
            width=620,
            fg_color=COR_CARD,
            corner_radius=RAIO_CARD
        )
        card_formulario.pack(pady=(10, 5))

        self.entry_nome = self.criar_input(card_formulario, "Nome", 0, 0)
        self.entry_cpf = self.criar_input(card_formulario, "CPF", 0, 1)

        self.entry_email = self.criar_input(card_formulario, "Email", 1, 0)
        self.entry_telefone = self.criar_input(card_formulario, "Telefone", 1, 1)

        self.entry_cargo = self.criar_input(card_formulario, "Cargo", 2, 0)
        self.entry_especialidade = self.criar_input(card_formulario, "Especialidade", 2, 1)
        frame_botoes = ctk.CTkFrame(
            card_formulario,
            fg_color="transparent"
        )

        frame_botoes.grid(
            row=3,
            column=0,
            columnspan=2,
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
            text="Lista de Profissionais",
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
            width=350,
            height=ALTURA_INPUT,
            corner_radius=RAIO_INPUT,
            font=FONTE_TEXTO,
            fg_color=COR_INPUT,
            border_color=COR_BORDA,
            text_color=COR_TEXTO
        )

        entrada.grid(
            row=linha,
            column=coluna,
            padx=12,
            pady=8
        )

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
        nome = self.entry_nome.get().strip()
        cpf = self.entry_cpf.get().strip()
        email = self.entry_email.get().strip()
        telefone = self.entry_telefone.get().strip()
        cargo = self.entry_cargo.get().strip()
        especialidade = self.entry_especialidade.get().strip()

        if not nome or not cpf or not email or not telefone or not cargo or not especialidade:
            messagebox.showwarning(
                "Atenção",
                "Preencha todos os campos."
            )
            return

        cadastrar_profissional(
            nome,
            cpf,
            email,
            telefone,
            cargo,
            especialidade
        )

        self.limpar_campos()
        self.carregar_profissionais()

        messagebox.showinfo(
            "Sucesso",
            "Profissional cadastrado."
        )

    def carregar_profissionais(self):
        for widget in self.frame_lista.winfo_children():
            widget.destroy()

        profissionais = listar_profissionais()

        for profissional in profissionais:
            item = ctk.CTkFrame(
                self.frame_lista,
                fg_color=COR_INPUT,
                corner_radius=RAIO_BOTAO
            )
            item.pack(fill="x", pady=6, padx=8)

            texto = (
                f"{profissional[1]}  |  "
                f"CPF: {profissional[2]}  |  "
                f"Email: {profissional[3]}  |  "
                f"Tel: {profissional[4]}  |  "
                f"{profissional[5]}  |  "
                f"{profissional[6]}"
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
                command=lambda p=profissional: self.selecionar_profissional(p)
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
                command=lambda p=profissional: self.excluir_profissional_direto(p)
            )
            botao_excluir.pack(side="left", padx=(5, 10))

    def selecionar_profissional(self, profissional):
        self.profissional_selecionado = profissional

        self.entry_nome.delete(0, "end")
        self.entry_cpf.delete(0, "end")
        self.entry_email.delete(0, "end")
        self.entry_telefone.delete(0, "end")
        self.entry_cargo.delete(0, "end")
        self.entry_especialidade.delete(0, "end")

        self.entry_nome.insert(0, profissional[1])
        self.entry_cpf.insert(0, profissional[2])
        self.entry_email.insert(0, profissional[3])
        self.entry_telefone.insert(0, profissional[4])
        self.entry_cargo.insert(0, profissional[5])
        self.entry_especialidade.insert(0, profissional[6])

    def editar(self):
        if self.profissional_selecionado is None:
            messagebox.showwarning(
                "Atenção",
                "Selecione um profissional."
            )
            return

        nome = self.entry_nome.get().strip()
        cpf = self.entry_cpf.get().strip()
        email = self.entry_email.get().strip()
        telefone = self.entry_telefone.get().strip()
        cargo = self.entry_cargo.get().strip()
        especialidade = self.entry_especialidade.get().strip()

        atualizar_profissional(
            self.profissional_selecionado[0],
            nome,
            cpf,
            email,
            telefone,
            cargo,
            especialidade
        )

        self.limpar_campos()
        self.carregar_profissionais()

        messagebox.showinfo(
            "Sucesso",
            "Profissional atualizado."
        )

    def excluir(self):
        if self.profissional_selecionado is None:
            messagebox.showwarning(
                "Atenção",
                "Selecione um profissional."
            )
            return

        confirmar = messagebox.askyesno(
            "Excluir",
            "Deseja excluir este profissional?"
        )

        if confirmar:
            excluir_profissional(
                self.profissional_selecionado[0]
            )

            self.limpar_campos()
            self.carregar_profissionais()

            messagebox.showinfo(
                "Sucesso",
                "Profissional excluído."
            )

    def excluir_profissional_direto(self, profissional):
        confirmar = messagebox.askyesno(
            "Excluir",
            f"Deseja excluir o profissional '{profissional[1]}'?"
        )

        if confirmar:
            excluir_profissional(profissional[0])

            self.limpar_campos()
            self.carregar_profissionais()

            messagebox.showinfo(
                "Sucesso",
                "Profissional excluído."
            )

    def limpar_campos(self):
        self.profissional_selecionado = None

        self.entry_nome.delete(0, "end")
        self.entry_cpf.delete(0, "end")
        self.entry_email.delete(0, "end")
        self.entry_telefone.delete(0, "end")
        self.entry_cargo.delete(0, "end")
        self.entry_especialidade.delete(0, "end")