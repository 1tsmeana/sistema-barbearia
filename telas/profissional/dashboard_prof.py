import customtkinter as ctk
from tkinter import messagebox

import banco
from utils.estilos import *


class DashboardProf(ctk.CTk):
    def __init__(self):
        super().__init__()
        banco.criar_tabelas()
        self.title("Barbearia Imperial - Terminal do Profissional")
        self.geometry("940x720")
        self.minsize(880, 660)
        self.configure(fg_color=COR_FUNDO)

        self.montar_cabecalho()
        self.montar_indicadores()

        self.abas = ctk.CTkTabview(
            self,
            width=860,
            height=500,
            fg_color=COR_CARD,
            segmented_button_fg_color=COR_INPUT,
            segmented_button_selected_color=COR_PRIMARIA,
            segmented_button_selected_hover_color=COR_SECUNDARIA,
            segmented_button_unselected_color=COR_CARD_CLARO,
            segmented_button_unselected_hover_color=COR_BORDA,
            text_color=COR_TEXTO,
            corner_radius=RAIO_CARD,
            border_width=1,
            border_color=COR_BORDA
        )
        self.abas.pack(padx=28, pady=(8, 24), fill="both", expand=True)
        self.aba_fila = self.abas.add("Atendimentos")
        self.aba_hist = self.abas.add("Histórico")

        self.montar_atendimentos()
        self.montar_historico()

    def montar_cabecalho(self):
        cabecalho = ctk.CTkFrame(self, fg_color="transparent")
        cabecalho.pack(fill="x", padx=30, pady=(24, 8))

        texto = ctk.CTkFrame(cabecalho, fg_color="transparent")
        texto.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            texto,
            text="Área do Profissional",
            font=FONTE_TITULO,
            text_color=COR_TEXTO
        ).pack(anchor="w")

        acoes = ctk.CTkFrame(cabecalho, fg_color="transparent")
        acoes.pack(side="right", padx=(20, 0))

        criar_logo_barbearia(acoes).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            acoes,
            text="Sair",
            width=90,
            height=40,
            corner_radius=RAIO_BOTAO,
            font=FONTE_BOTAO,
            fg_color=COR_CARD,
            hover_color=COR_BORDA,
            border_width=1,
            border_color=COR_BORDA,
            command=self.voltar_login
        ).pack(side="left")

    def voltar_login(self):
        try:
            from sessao import sessao
            sessao.limpar()
        except Exception:
            pass
        self.destroy()
        from login import Login
        app = Login()
        app.mainloop()

    def montar_card_indicador(self, master, titulo, valor, legenda):
        card = ctk.CTkFrame(master, fg_color=COR_CARD, corner_radius=RAIO_CARD, border_width=1, border_color=COR_BORDA)
        card.pack(side="left", fill="x", expand=True, padx=6)
        ctk.CTkLabel(card, text=titulo, font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO).pack(anchor="w", padx=16, pady=(12, 0))
        ctk.CTkLabel(card, text=str(valor), font=FONTE_TITULO_MENOR, text_color=COR_DESTAQUE).pack(anchor="w", padx=16)
        ctk.CTkLabel(card, text=legenda, font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO).pack(anchor="w", padx=16, pady=(0, 12))

    def montar_indicadores(self):
        try:
            ativos = len(banco.listar_atendimentos_barbeiro())
            concluidos = len(banco.listar_atendimentos_concluidos())
        except Exception:
            ativos, concluidos = 0, 0

        indicadores = ctk.CTkFrame(self, fg_color="transparent")
        indicadores.pack(fill="x", padx=24, pady=(4, 4))
        self.montar_card_indicador(indicadores, "Ativos", ativos, "em atendimento")
        self.montar_card_indicador(indicadores, "Histórico", concluidos, "serviços concluídos")

    def criar_botao(self, master, texto, comando, cor=COR_PRIMARIA, hover=COR_SECUNDARIA, largura=160):
        return ctk.CTkButton(
            master,
            text=texto,
            width=largura,
            height=ALTURA_BOTAO_PEQUENO,
            corner_radius=RAIO_BOTAO,
            font=FONTE_BOTAO,
            fg_color=cor,
            hover_color=hover,
            command=comando
        )

    def criar_card_lista(self, master):
        card = ctk.CTkFrame(master, fg_color=COR_CARD_CLARO, corner_radius=RAIO_CARD, border_width=1, border_color=COR_BORDA)
        card.pack(fill="x", pady=8, padx=8)
        return card

    def mensagem_vazia(self, master, texto):
        ctk.CTkLabel(master, text=texto, font=FONTE_TEXTO, text_color=COR_TEXTO_SECUNDARIO).pack(pady=30)

    def montar_atendimentos(self):
        topo = ctk.CTkFrame(self.aba_fila, fg_color="transparent")
        topo.pack(fill="x", padx=20, pady=(18, 4))
        ctk.CTkLabel(topo, text="Atendimentos em andamento", font=FONTE_TITULO_MENOR, text_color=COR_TEXTO).pack(side="left")
        self.criar_botao(topo, "Atualizar Fila", self.atualizar_atendimentos, COR_PRIMARIA, COR_SECUNDARIA, 150).pack(side="right")

        self.frame_atendimentos = ctk.CTkScrollableFrame(
            self.aba_fila,
            fg_color=COR_INPUT,
            corner_radius=RAIO_CARD,
            border_width=1,
            border_color=COR_BORDA
        )
        self.frame_atendimentos.pack(fill="both", expand=True, padx=20, pady=(10, 18))
        self.atualizar_atendimentos()

    def atualizar_atendimentos(self):
        for w in self.frame_atendimentos.winfo_children():
            w.destroy()
        atendimentos = banco.listar_atendimentos_barbeiro()
        if not atendimentos:
            self.mensagem_vazia(self.frame_atendimentos, "Nenhum cliente em atendimento no momento.")
            return
        for at in atendimentos:
            id_at, cli, serv, hora, valor, prof = at
            card = self.criar_card_lista(self.frame_atendimentos)
            info = ctk.CTkFrame(card, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True, padx=16, pady=12)
            ctk.CTkLabel(info, text=f"Cliente: {cli}", font=FONTE_LISTA_DESTAQUE, text_color=COR_TEXTO, anchor="w").pack(anchor="w")
            ctk.CTkLabel(info, text=f"{serv}  |  Hora: {hora}  |  Valor: R$ {valor:.2f}", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO, anchor="w").pack(anchor="w", pady=(3, 0))
            self.criar_botao(card, "Concluir Serviço", lambda i=id_at, v=valor: self.finalizar(i, v), COR_SUCESSO, COR_SUCESSO_HOVER, 160).pack(side="right", padx=16)

    def finalizar(self, id_at, valor_padrao):
        janela = ctk.CTkToplevel(self)
        janela.title("Finalizar Atendimento")
        janela.geometry("500x470")
        janela.configure(fg_color=COR_FUNDO)
        janela.grab_set()

        card = ctk.CTkScrollableFrame(janela, fg_color=COR_CARD, corner_radius=RAIO_CARD, border_width=1, border_color=COR_BORDA)
        card.pack(fill="both", expand=True, padx=24, pady=24)

        ctk.CTkLabel(card, text="Finalização do Atendimento", font=FONTE_TITULO_MENOR, text_color=COR_TEXTO).pack(pady=(22, 6))
        ctk.CTkLabel(card, text="Confirme o valor e registre observações", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO).pack(pady=(0, 14))

        txt_valor = ctk.CTkEntry(
            card,
            placeholder_text="Valor final",
            width=300,
            height=ALTURA_INPUT,
            corner_radius=RAIO_INPUT,
            font=FONTE_TEXTO,
            fg_color=COR_INPUT,
            border_color=COR_BORDA,
            text_color=COR_TEXTO
        )
        txt_valor.insert(0, f"{valor_padrao:.2f}")
        txt_valor.pack(pady=8)

        txt_obs = ctk.CTkTextbox(
            card,
            width=320,
            height=100,
            corner_radius=RAIO_INPUT,
            font=FONTE_TEXTO,
            fg_color=COR_INPUT,
            border_color=COR_BORDA,
            text_color=COR_TEXTO
        )
        txt_obs.insert("1.0", "Observações do atendimento")
        txt_obs.pack(pady=8)

        def confirmar():
            try:
                valor = float(txt_valor.get().replace(",", "."))
                obs = txt_obs.get("1.0", "end").strip()
                banco.finalizar_atendimento_barbeiro(id_at, valor, obs)
                messagebox.showinfo("Sucesso", "Atendimento finalizado e enviado para pagamento.")
                janela.destroy()
                self.atualizar_atendimentos()
                self.atualizar_historico()
            except ValueError:
                messagebox.showerror("Erro", "Informe um valor válido.")

        ctk.CTkButton(
            card,
            text="Confirmar",
            width=300,
            height=ALTURA_BOTAO,
            corner_radius=RAIO_BOTAO,
            font=FONTE_BOTAO,
            fg_color=COR_SUCESSO,
            hover_color=COR_SUCESSO_HOVER,
            command=confirmar
        ).pack(pady=(14, 20))

    def montar_historico(self):
        topo = ctk.CTkFrame(self.aba_hist, fg_color="transparent")
        topo.pack(fill="x", padx=20, pady=(18, 4))
        ctk.CTkLabel(topo, text="Histórico de atendimentos", font=FONTE_TITULO_MENOR, text_color=COR_TEXTO).pack(side="left")
        self.criar_botao(topo, "Atualizar Histórico", self.atualizar_historico, COR_PRIMARIA, COR_SECUNDARIA, 170).pack(side="right")

        self.frame_hist_prof = ctk.CTkScrollableFrame(
            self.aba_hist,
            fg_color=COR_INPUT,
            corner_radius=RAIO_CARD,
            border_width=1,
            border_color=COR_BORDA
        )
        self.frame_hist_prof.pack(fill="both", expand=True, padx=20, pady=(10, 18))
        self.atualizar_historico()

    def atualizar_historico(self):
        for w in self.frame_hist_prof.winfo_children():
            w.destroy()
        dados = banco.listar_atendimentos_concluidos()
        if not dados:
            self.mensagem_vazia(self.frame_hist_prof, "Nenhum atendimento concluído.")
            return
        for id_at, cli, serv, prof, valor, data, obs in dados:
            card = self.criar_card_lista(self.frame_hist_prof)
            ctk.CTkLabel(card, text=f"{data or '-'}  •  {cli}", font=FONTE_LISTA_DESTAQUE, text_color=COR_DESTAQUE, anchor="w").pack(anchor="w", padx=16, pady=(12, 2))
            ctk.CTkLabel(card, text=f"{serv} com {prof}  |  R$ {valor:.2f}", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO, anchor="w").pack(anchor="w", padx=16)
            ctk.CTkLabel(card, text=f"Obs: {obs or '-'}", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO, anchor="w").pack(anchor="w", padx=16, pady=(2, 12))
