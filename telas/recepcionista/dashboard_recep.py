import customtkinter as ctk
from tkinter import filedialog, messagebox
import os
import shutil
import sqlite3

import banco
from utils.estilos import *


class DashboardRecep(ctk.CTk):
    def __init__(self):
        super().__init__()
        banco.criar_tabelas()
        self.title("Barbearia Imperial - Recepção")
        self.geometry("1120x840")
        self.minsize(1050, 780)
        self.configure(fg_color=COR_FUNDO)

        self.montar_cabecalho()
        self.montar_indicadores()

        self.abas = ctk.CTkTabview(
            self,
            width=1040,
            height=620,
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
        self.abas.pack(pady=(8, 24), padx=28, fill="both", expand=True)

        self.aba_clientes = self.abas.add("Clientes")
        self.aba_agendar = self.abas.add("Agendamentos")
        self.aba_fila = self.abas.add("Fila do Dia")
        self.aba_caixa = self.abas.add("Pagamentos")
        self.aba_historico = self.abas.add("Histórico")

        self.cliente_editando = None
        self.montar_aba_clientes()
        self.montar_aba_agendar()
        self.montar_aba_fila()
        self.montar_aba_caixa()
        self.montar_aba_historico()

    def montar_cabecalho(self):
        cabecalho = ctk.CTkFrame(self, fg_color="transparent")
        cabecalho.pack(fill="x", padx=30, pady=(24, 8))

        texto = ctk.CTkFrame(cabecalho, fg_color="transparent")
        texto.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            texto,
            text="Controle da Recepção",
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
        if hasattr(self, "frame_indicadores") and self.frame_indicadores.winfo_exists():
            self.frame_indicadores.destroy()

        try:
            clientes = len(banco.listar_clientes())
            agendados = banco.contar_agendamentos("Agendado")
            fila = len(banco.listar_fila_agendamentos())
            caixa = len(banco.listar_caixa_pendente())
        except Exception:
            clientes, agendados, fila, caixa = 0, 0, 0, 0

        self.frame_indicadores = ctk.CTkFrame(self, fg_color="transparent")
        if hasattr(self, "abas"):
            self.frame_indicadores.pack(fill="x", padx=24, pady=(4, 4), before=self.abas)
        else:
            self.frame_indicadores.pack(fill="x", padx=24, pady=(4, 4))
        self.montar_card_indicador(self.frame_indicadores, "Clientes", clientes, "cadastros ativos")
        self.montar_card_indicador(self.frame_indicadores, "Agendados", agendados, "na agenda")
        self.montar_card_indicador(self.frame_indicadores, "Fila", fila, "aguardando início")
        self.montar_card_indicador(self.frame_indicadores, "Caixa", caixa, "pagamentos pendentes")

    def criar_entrada(self, master, placeholder, largura=320):
        return ctk.CTkEntry(
            master,
            placeholder_text=placeholder,
            width=largura,
            height=ALTURA_INPUT,
            corner_radius=RAIO_INPUT,
            font=FONTE_TEXTO,
            fg_color=COR_INPUT,
            border_color=COR_BORDA,
            text_color=COR_TEXTO
        )

    def criar_combo(self, master, largura=320):
        return ctk.CTkComboBox(
            master,
            width=largura,
            height=ALTURA_INPUT,
            corner_radius=RAIO_INPUT,
            font=FONTE_TEXTO,
            fg_color=COR_INPUT,
            border_color=COR_BORDA,
            button_color=COR_PRIMARIA,
            button_hover_color=COR_SECUNDARIA,
            text_color=COR_TEXTO,
            dropdown_fg_color=COR_CARD,
            dropdown_hover_color=COR_CARD_CLARO,
            dropdown_text_color=COR_TEXTO,
            values=[]
        )

    def criar_botao(self, master, texto, comando, cor=COR_PRIMARIA, hover=COR_SECUNDARIA, largura=180):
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

    def preparar_aba_dupla(self, aba, largura_form=360):
        aba.grid_columnconfigure(1, weight=1)
        aba.grid_rowconfigure(0, weight=1)

        frame_form = ctk.CTkScrollableFrame(
            aba,
            width=largura_form,
            fg_color=COR_CARD_CLARO,
            corner_radius=RAIO_CARD,
            border_width=1,
            border_color=COR_BORDA
        )
        frame_form.grid(row=0, column=0, sticky="ns", padx=(18, 10), pady=18)

        frame_lista = ctk.CTkScrollableFrame(
            aba,
            fg_color=COR_INPUT,
            corner_radius=RAIO_CARD,
            border_width=1,
            border_color=COR_BORDA
        )
        frame_lista.grid(row=0, column=1, sticky="nsew", padx=(10, 18), pady=18)
        return frame_form, frame_lista

    def criar_card_lista(self, master):
        card = ctk.CTkFrame(master, fg_color=COR_CARD_CLARO, corner_radius=RAIO_CARD, border_width=1, border_color=COR_BORDA)
        card.pack(fill="x", pady=7, padx=8)
        return card

    def mensagem_vazia(self, master, texto):
        ctk.CTkLabel(master, text=texto, font=FONTE_TEXTO, text_color=COR_TEXTO_SECUNDARIO).pack(pady=30)

    def montar_aba_clientes(self):
        frame_form, self.frame_lista_clientes = self.preparar_aba_dupla(self.aba_clientes, 360)

        ctk.CTkLabel(frame_form, text="Cadastro de Cliente", font=FONTE_TITULO_MENOR, text_color=COR_TEXTO).pack(anchor="w", padx=20, pady=(22, 4))
        ctk.CTkLabel(frame_form, text="Preencha os dados principais", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO).pack(anchor="w", padx=20, pady=(0, 18))

        self.txt_nome_cli = self.criar_entrada(frame_form, "Nome")
        self.txt_nome_cli.pack(pady=6)
        self.txt_cpf_cli = self.criar_entrada(frame_form, "CPF")
        self.txt_cpf_cli.pack(pady=6)
        self.txt_tel_cli = self.criar_entrada(frame_form, "Telefone")
        self.txt_tel_cli.pack(pady=6)
        self.txt_email_cli = self.criar_entrada(frame_form, "E-mail")
        self.txt_email_cli.pack(pady=6)

        self.criar_botao(frame_form, "Cadastrar", self.salvar_cliente, COR_SUCESSO, COR_SUCESSO_HOVER, 320).pack(pady=(16, 6))
        self.criar_botao(frame_form, "Atualizar Selecionado", self.atualizar_cliente, COR_PRIMARIA, COR_SECUNDARIA, 320).pack(pady=6)
        self.criar_botao(frame_form, "Limpar", self.limpar_cliente, COR_ALERTA, COR_ALERTA_HOVER, 320).pack(pady=6)

        self.atualizar_lista_clientes()

    def salvar_cliente(self):
        try:
            cpf = self.txt_cpf_cli.get().strip()
            if banco.cpf_cliente_existe(cpf):
                messagebox.showerror("CPF já cadastrado", "Já existe um cliente ativo com esse CPF.")
                return

            banco.cadastrar_cliente(self.txt_nome_cli.get(), cpf, self.txt_tel_cli.get(), self.txt_email_cli.get())
            messagebox.showinfo("Sucesso", "Cliente cadastrado.")
            self.limpar_cliente()
            self.atualizar_lista_clientes()
            self.atualizar_comboboxes()
            self.montar_indicadores()
        except sqlite3.IntegrityError:
            messagebox.showerror("Erro", "CPF já cadastrado.")
        except Exception as e:
            messagebox.showerror("Erro", str(e))

    def selecionar_cliente(self, cliente):
        self.cliente_editando = cliente[0]
        self.limpar_cliente(apagar_id=False)
        self.txt_nome_cli.insert(0, cliente[1])
        self.txt_cpf_cli.insert(0, cliente[2])
        self.txt_tel_cli.insert(0, cliente[3])
        self.txt_email_cli.insert(0, cliente[4] or "")

    def atualizar_cliente(self):
        if not self.cliente_editando:
            messagebox.showwarning("Atenção", "Selecione um cliente para atualizar.")
            return
        try:
            cpf = self.txt_cpf_cli.get().strip()
            if banco.cpf_cliente_existe(cpf, ignorar_id=self.cliente_editando):
                messagebox.showerror("CPF já cadastrado", "Já existe outro cliente ativo com esse CPF.")
                return

            banco.atualizar_cliente(self.cliente_editando, self.txt_nome_cli.get(), cpf, self.txt_tel_cli.get(), self.txt_email_cli.get())
            messagebox.showinfo("Sucesso", "Cliente atualizado.")
            self.limpar_cliente()
            self.atualizar_lista_clientes()
            self.atualizar_comboboxes()
            self.montar_indicadores()
        except sqlite3.IntegrityError:
            messagebox.showerror("Erro", "CPF já cadastrado em outro cliente.")

    def excluir_cliente(self, id_cliente):
        banco.excluir_cliente(id_cliente)
        self.atualizar_lista_clientes()
        self.atualizar_comboboxes()
        self.montar_indicadores()

    def limpar_cliente(self, apagar_id=True):
        if apagar_id:
            self.cliente_editando = None
        for campo in [self.txt_nome_cli, self.txt_cpf_cli, self.txt_tel_cli, self.txt_email_cli]:
            campo.delete(0, "end")

    def atualizar_lista_clientes(self):
        for w in self.frame_lista_clientes.winfo_children():
            w.destroy()
        clientes = banco.listar_clientes()
        if not clientes:
            self.mensagem_vazia(self.frame_lista_clientes, "Nenhum cliente cadastrado ainda.")
            return
        for cli in clientes:
            card = self.criar_card_lista(self.frame_lista_clientes)
            info = ctk.CTkFrame(card, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True, padx=16, pady=12)
            ctk.CTkLabel(info, text=cli[1], font=FONTE_LISTA_DESTAQUE, text_color=COR_TEXTO, anchor="w").pack(anchor="w")
            ctk.CTkLabel(info, text=f"CPF: {cli[2]}  |  Tel: {cli[3]}  |  E-mail: {cli[4] or '-'}", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO, anchor="w").pack(anchor="w", pady=(3, 0))
            ctk.CTkButton(card, text="Excluir", width=76, height=34, corner_radius=RAIO_BOTAO, fg_color=COR_ERRO, hover_color=COR_ERRO_HOVER, command=lambda i=cli[0]: self.excluir_cliente(i)).pack(side="right", padx=(4, 14))
            ctk.CTkButton(card, text="Editar", width=76, height=34, corner_radius=RAIO_BOTAO, fg_color=COR_PRIMARIA, hover_color=COR_SECUNDARIA, command=lambda c=cli: self.selecionar_cliente(c)).pack(side="right", padx=4)

    def aplicar_mascara_data(self, event=None):
        self._aplicar_mascara(self.txt_data, (2, 4), 8, "/")

    def aplicar_mascara_hora(self, event=None):
        self._aplicar_mascara(self.txt_hora, (2,), 4, ":")

    def _aplicar_mascara(self, campo, cortes, limite, separador):
        numeros = "".join(ch for ch in campo.get() if ch.isdigit())[:limite]
        partes = []
        inicio = 0
        for corte in cortes:
            if len(numeros) > inicio:
                partes.append(numeros[inicio:corte])
            inicio = corte
        if len(numeros) > inicio:
            partes.append(numeros[inicio:])
        formatado = separador.join(partes)
        if campo.get() != formatado:
            campo.delete(0, "end")
            campo.insert(0, formatado)
            campo.icursor("end")

    def montar_aba_agendar(self):
        frame_form, self.frame_agendamentos = self.preparar_aba_dupla(self.aba_agendar, 380)
        self.filtro_status_agendamentos = "Todos"

        ctk.CTkLabel(frame_form, text="Novo Agendamento", font=FONTE_TITULO_MENOR, text_color=COR_TEXTO).pack(anchor="w", padx=20, pady=(22, 4))
        ctk.CTkLabel(frame_form, text="Selecione cliente, profissional e serviço", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO).pack(anchor="w", padx=20, pady=(0, 18))

        self.busca_cli = self.criar_entrada(frame_form, "Buscar cliente por nome ou CPF")
        self.busca_cli.pack(pady=(0, 6))
        self.busca_cli.bind("<KeyRelease>", lambda event: self.filtrar_comboboxes())
        self.cb_cli = self.criar_combo(frame_form)
        self.cb_cli.set("Cliente")
        self.cb_cli.pack(pady=6)
        self.busca_prof = self.criar_entrada(frame_form, "Buscar profissional")
        self.busca_prof.pack(pady=(6, 6))
        self.busca_prof.bind("<KeyRelease>", lambda event: self.filtrar_comboboxes())
        self.cb_prof = self.criar_combo(frame_form)
        self.cb_prof.set("Profissional")
        self.cb_prof.pack(pady=6)
        self.busca_serv = self.criar_entrada(frame_form, "Buscar servico")
        self.busca_serv.pack(pady=(6, 6))
        self.busca_serv.bind("<KeyRelease>", lambda event: self.filtrar_comboboxes())
        self.cb_serv = self.criar_combo(frame_form)
        self.cb_serv.set("Serviço")
        self.cb_serv.pack(pady=6)
        self.txt_data = self.criar_entrada(frame_form, "Data (DD/MM/AAAA)")
        self.txt_data.pack(pady=6)
        self.txt_data.bind("<KeyRelease>", self.aplicar_mascara_data)
        self.txt_hora = self.criar_entrada(frame_form, "Hora (HH:MM)")
        self.txt_hora.pack(pady=6)
        self.txt_hora.bind("<KeyRelease>", self.aplicar_mascara_hora)
        self.txt_obs_ag = self.criar_entrada(frame_form, "Observações")
        self.txt_obs_ag.pack(pady=6)

        self.criar_botao(frame_form, "Agendar", self.salvar_agendamento, COR_PRIMARIA, COR_SECUNDARIA, 320).pack(pady=(16, 6))
        self.criar_botao(frame_form, "Atualizar listas", self.atualizar_comboboxes, COR_CARD, COR_BORDA, 320).pack(pady=6)

        self.atualizar_comboboxes()
        self.atualizar_agendamentos()

    def atualizar_comboboxes(self):
        self.lista_c = banco.listar_clientes()
        self.lista_p = banco.listar_profissionais()
        self.lista_s = banco.listar_servicos()
        if hasattr(self, "cb_cli"):
            self.filtrar_comboboxes()

    def filtrar_comboboxes(self):
        def normalizar(texto):
            import unicodedata
            texto = "" if texto is None else str(texto)
            texto = unicodedata.normalize("NFKD", texto)
            texto = "".join(c for c in texto if not unicodedata.combining(c))
            return texto.lower()

        busca_cli = normalizar(self.busca_cli.get()) if hasattr(self, "busca_cli") else ""
        busca_prof = normalizar(self.busca_prof.get()) if hasattr(self, "busca_prof") else ""
        busca_serv = normalizar(self.busca_serv.get()) if hasattr(self, "busca_serv") else ""

        clientes = [
            f"{c[0]} - {c[1]} ({c[2]})"
            for c in self.lista_c
            if not busca_cli or busca_cli in normalizar(f"{c[1]} {c[2]} {c[4] or ''}")
        ]
        profissionais = [
            f"{p[0]} - {p[1]}"
            for p in self.lista_p
            if not busca_prof or busca_prof in normalizar(f"{p[1]} {p[3]} {p[5]} {p[6]}")
        ]
        servicos = [
            f"{s[0]} - {s[1]} (R$ {s[3]:.2f})"
            for s in self.lista_s
            if not busca_serv or busca_serv in normalizar(f"{s[1]} {s[2] or ''}")
        ]

        self.cb_cli.configure(values=clientes)
        self.cb_prof.configure(values=profissionais)
        self.cb_serv.configure(values=servicos)

    def salvar_agendamento(self):
        def parse_id_from_combo(value, lista, fields_to_match=()):
            try:
                return int(value.split(" - ")[0])
            except Exception:
                import unicodedata

                def norm(s):
                    if s is None:
                        return ""
                    s = str(s)
                    s = unicodedata.normalize('NFKD', s)
                    s = ''.join(c for c in s if not unicodedata.combining(c))
                    return s.lower()

                if isinstance(value, str) and "@" in value:
                    try:
                        pid = banco.get_or_create_profissional_by_email(value)
                        if pid:
                            return pid
                    except Exception:
                        pass

                nv = norm(value)
                for item in lista:
                    try:
                        if str(item[0]) == value:
                            return item[0]
                        if len(item) > 1 and item[1] and norm(item[1]) in nv:
                            return item[0]
                        for f in fields_to_match:
                            if f < len(item) and item[f] and norm(item[f]) in nv:
                                return item[0]
                        if len(item) > 3 and item[3] and norm(item[3]) in nv:
                            return item[0]
                    except Exception:
                        continue
                raise ValueError(f"Valor inválido para seleção: {value}")

        try:
            id_cli = parse_id_from_combo(self.cb_cli.get(), self.lista_c, fields_to_match=(2,))
            id_prof = parse_id_from_combo(self.cb_prof.get(), self.lista_p, fields_to_match=(3,))
            id_serv = parse_id_from_combo(self.cb_serv.get(), self.lista_s, fields_to_match=(3,))
            data_agendamento = self.txt_data.get().strip()
            hora_agendamento = self.txt_hora.get().strip()

            if not data_agendamento or not hora_agendamento:
                raise ValueError("Data e hora são obrigatórias")

            if banco.profissional_tem_agendamento(id_prof, data_agendamento, hora_agendamento):
                messagebox.showerror(
                    "Horário indisponível",
                    "Esse profissional já possui um agendamento ativo nessa data e horário."
                )
                return

            banco.cadastrar_agendamento(id_cli, id_prof, id_serv, data_agendamento, hora_agendamento, self.txt_obs_ag.get())
            messagebox.showinfo("Sucesso", "Agendamento cadastrado.")
            self.txt_data.delete(0, "end")
            self.txt_hora.delete(0, "end")
            self.txt_obs_ag.delete(0, "end")
            self.atualizar_agendamentos()
            self.atualizar_fila()
            self.montar_indicadores()
        except ValueError as ve:
            messagebox.showerror("Erro", str(ve))
        except Exception as e:
            import traceback
            tb = traceback.format_exc()
            print("Erro em salvar_agendamento:\n", tb)
            vals = f"cb_cli={self.cb_cli.get()} | cb_prof={self.cb_prof.get()} | cb_serv={self.cb_serv.get()} | data={self.txt_data.get()} | hora={self.txt_hora.get()}"
            messagebox.showerror("Erro", f"Erro ao salvar agendamento: {e}\n{vals}")

    def atualizar_agendamentos(self):
        for w in self.frame_agendamentos.winfo_children():
            w.destroy()
        self.montar_filtro_agendamentos()
        status = None if self.filtro_status_agendamentos == "Todos" else self.filtro_status_agendamentos
        agendamentos = banco.listar_agendamentos(status)
        if not agendamentos:
            self.mensagem_vazia(self.frame_agendamentos, "Nenhum agendamento encontrado para esse filtro.")
            return
        for a in agendamentos:
            id_ag, cli, prof, serv, data, hora, status, id_s, id_p, id_c = a
            card = self.criar_card_lista(self.frame_agendamentos)
            info = ctk.CTkFrame(card, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True, padx=16, pady=12)
            ctk.CTkLabel(info, text=f"{data} às {hora}  •  {status}", font=FONTE_LISTA_DESTAQUE, text_color=COR_DESTAQUE, anchor="w").pack(anchor="w")
            ctk.CTkLabel(info, text=f"Cliente: {cli}  |  Profissional: {prof}  |  Serviço: {serv}", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO, anchor="w").pack(anchor="w", pady=(3, 0))
            if status == "Agendado":
                ctk.CTkButton(card, text="Cancelar", width=86, height=34, corner_radius=RAIO_BOTAO, fg_color=COR_ERRO, hover_color=COR_ERRO_HOVER, command=lambda i=id_ag: self.cancelar_ag(i)).pack(side="right", padx=14)

    def montar_filtro_agendamentos(self):
        topo = ctk.CTkFrame(self.frame_agendamentos, fg_color=COR_CARD_CLARO, corner_radius=RAIO_CARD, border_width=1, border_color=COR_BORDA)
        topo.pack(fill="x", pady=(0, 10), padx=8)

        ctk.CTkLabel(topo, text="Filtrar por status", font=FONTE_LABEL, text_color=COR_TEXTO).pack(side="left", padx=14, pady=12)

        filtro = ctk.CTkComboBox(
            topo,
            width=190,
            height=ALTURA_BOTAO_PEQUENO,
            values=["Todos", "Agendado", "Em Andamento", "Concluído", "Cancelado"],
            fg_color=COR_INPUT,
            border_color=COR_BORDA,
            button_color=COR_PRIMARIA,
            button_hover_color=COR_SECUNDARIA,
            dropdown_fg_color=COR_CARD,
            dropdown_hover_color=COR_CARD_CLARO,
            dropdown_text_color=COR_TEXTO,
            text_color=COR_TEXTO,
            command=self.alterar_filtro_agendamentos
        )
        filtro.set(self.filtro_status_agendamentos)
        filtro.pack(side="right", padx=14, pady=10)

    def alterar_filtro_agendamentos(self, valor):
        self.filtro_status_agendamentos = valor
        self.atualizar_agendamentos()

    def montar_aba_fila(self):
        topo = ctk.CTkFrame(self.aba_fila, fg_color="transparent")
        topo.pack(fill="x", padx=20, pady=(18, 4))
        ctk.CTkLabel(topo, text="Fila do Dia", font=FONTE_TITULO_MENOR, text_color=COR_TEXTO).pack(side="left")
        self.criar_botao(topo, "Atualizar Fila", self.atualizar_fila, COR_PRIMARIA, COR_SECUNDARIA, 150).pack(side="right")

        self.frame_fila = ctk.CTkScrollableFrame(self.aba_fila, fg_color=COR_INPUT, corner_radius=RAIO_CARD, border_width=1, border_color=COR_BORDA)
        self.frame_fila.pack(fill="both", expand=True, padx=20, pady=(10, 18))
        self.atualizar_fila()

    def atualizar_fila(self):
        for w in self.frame_fila.winfo_children():
            w.destroy()
        fila = banco.listar_fila_agendamentos()
        if not fila:
            self.mensagem_vazia(self.frame_fila, "Nenhum agendamento pendente.")
            return
        for f in fila:
            id_ag, cli, prof, serv, data, hora, status, id_s, id_p, id_c = f
            card = self.criar_card_lista(self.frame_fila)
            info = ctk.CTkFrame(card, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True, padx=16, pady=12)
            ctk.CTkLabel(info, text=f"{data} {hora}  •  {serv}", font=FONTE_LISTA_DESTAQUE, text_color=COR_DESTAQUE, anchor="w").pack(anchor="w")
            ctk.CTkLabel(info, text=f"Cliente: {cli}  |  Barbeiro: {prof}", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO, anchor="w").pack(anchor="w", pady=(3, 0))
            ctk.CTkButton(card, text="Cancelar", width=86, height=34, corner_radius=RAIO_BOTAO, fg_color=COR_ERRO, hover_color=COR_ERRO_HOVER, command=lambda i=id_ag: self.cancelar_ag(i)).pack(side="right", padx=(4, 14))
            ctk.CTkButton(card, text="Iniciar", width=86, height=34, corner_radius=RAIO_BOTAO, fg_color=COR_SUCESSO, hover_color=COR_SUCESSO_HOVER, command=lambda i=id_ag, s=id_s, p=id_p: self.iniciar_ag(i, s, p)).pack(side="right", padx=4)

    def cancelar_ag(self, id_ag):
        banco.cancelar_agendamento(id_ag)
        self.atualizar_fila()
        self.atualizar_agendamentos()
        self.montar_indicadores()

    def iniciar_ag(self, id_ag, id_s, id_p):
        banco.iniciar_atendimento_recepcao(id_ag, id_s, id_p)
        messagebox.showinfo("Atendimento iniciado", "O profissional já pode visualizar o cliente.")
        self.atualizar_fila()
        self.atualizar_agendamentos()

        self.montar_indicadores()

    def montar_aba_caixa(self):
        self.filtro_pagamentos = "Pendentes"
        topo = ctk.CTkFrame(self.aba_caixa, fg_color="transparent")
        topo.pack(fill="x", padx=20, pady=(18, 4))
        ctk.CTkLabel(topo, text="Pagamentos", font=FONTE_TITULO_MENOR, text_color=COR_TEXTO).pack(side="left")
        filtro = ctk.CTkComboBox(
            topo,
            width=150,
            height=ALTURA_BOTAO_PEQUENO,
            values=["Pendentes", "Pagos", "Todos"],
            fg_color=COR_INPUT,
            border_color=COR_BORDA,
            button_color=COR_PRIMARIA,
            button_hover_color=COR_SECUNDARIA,
            dropdown_fg_color=COR_CARD,
            dropdown_hover_color=COR_CARD_CLARO,
            dropdown_text_color=COR_TEXTO,
            text_color=COR_TEXTO,
            command=self.alterar_filtro_pagamentos
        )
        filtro.set(self.filtro_pagamentos)
        filtro.pack(side="right", padx=(8, 0))
        self.criar_botao(topo, "Atualizar Caixa", self.atualizar_caixa, COR_PRIMARIA, COR_SECUNDARIA, 160).pack(side="right")

        self.frame_caixa = ctk.CTkScrollableFrame(self.aba_caixa, fg_color=COR_INPUT, corner_radius=RAIO_CARD, border_width=1, border_color=COR_BORDA)
        self.frame_caixa.pack(fill="both", expand=True, padx=20, pady=(10, 18))
        self.atualizar_caixa()

    def atualizar_caixa(self):
        for w in self.frame_caixa.winfo_children():
            w.destroy()
        pendentes = banco.listar_caixa_pendente()
        if not pendentes:
            self.mensagem_vazia(self.frame_caixa, "Nenhum pagamento pendente.")
            return
        for p in pendentes:
            id_at, cli, serv, valor, prof = p
            card = self.criar_card_lista(self.frame_caixa)
            info = ctk.CTkFrame(card, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True, padx=16, pady=12)
            ctk.CTkLabel(info, text=f"Cliente: {cli}  •  R$ {valor:.2f}", font=FONTE_LISTA_DESTAQUE, text_color=COR_DESTAQUE, anchor="w").pack(anchor="w")
            ctk.CTkLabel(info, text=f"Serviço: {serv}  |  Profissional: {prof}", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO, anchor="w").pack(anchor="w", pady=(3, 0))
            ctk.CTkButton(card, text="Receber", width=100, height=36, corner_radius=RAIO_BOTAO, fg_color=COR_SUCESSO, hover_color=COR_SUCESSO_HOVER, command=lambda i=id_at, v=valor: self.abrir_pagamento(i, v)).pack(side="right", padx=14)

    def alterar_filtro_pagamentos(self, valor):
        self.filtro_pagamentos = valor
        self.atualizar_caixa()

    def atualizar_caixa(self):
        for w in self.frame_caixa.winfo_children():
            w.destroy()

        encontrou_item = False

        if self.filtro_pagamentos in ("Pendentes", "Todos"):
            pendentes = banco.listar_caixa_pendente()
            if pendentes:
                encontrou_item = True
                self.montar_titulo_caixa("A receber")
                for pagamento in pendentes:
                    self.montar_card_pagamento_pendente(pagamento)

        if self.filtro_pagamentos in ("Pagos", "Todos"):
            pagos = banco.listar_pagamentos_com_recibos()
            if pagos:
                encontrou_item = True
                self.montar_titulo_caixa("Pagos")
                for pagamento in pagos:
                    self.montar_card_pagamento_pago(pagamento)

        if not encontrou_item:
            self.mensagem_vazia(self.frame_caixa, "Nenhum pagamento encontrado para esse filtro.")

    def montar_titulo_caixa(self, texto):
        ctk.CTkLabel(self.frame_caixa, text=texto, font=FONTE_LABEL, text_color=COR_TEXTO).pack(anchor="w", padx=10, pady=(10, 4))

    def montar_card_pagamento_pendente(self, pagamento):
        id_at, cli, serv, valor, prof = pagamento
        card = self.criar_card_lista(self.frame_caixa)
        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(side="left", fill="x", expand=True, padx=16, pady=12)
        ctk.CTkLabel(info, text=f"Cliente: {cli}  |  R$ {valor:.2f}", font=FONTE_LISTA_DESTAQUE, text_color=COR_DESTAQUE, anchor="w").pack(anchor="w")
        ctk.CTkLabel(info, text=f"Serviço: {serv}  |  Profissional: {prof}", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO, anchor="w").pack(anchor="w", pady=(3, 0))
        ctk.CTkButton(card, text="Receber", width=100, height=36, corner_radius=RAIO_BOTAO, fg_color=COR_SUCESSO, hover_color=COR_SUCESSO_HOVER, command=lambda i=id_at, v=valor: self.abrir_pagamento(i, v)).pack(side="right", padx=14)

    def montar_card_pagamento_pago(self, pagamento):
        id_pag, cli, serv, prof, valor, forma, data_pagamento, desconto, caminho_recibo = pagamento
        card = self.criar_card_lista(self.frame_caixa)
        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(side="left", fill="x", expand=True, padx=16, pady=12)
        ctk.CTkLabel(info, text=f"Cliente: {cli}  |  R$ {valor:.2f}", font=FONTE_LISTA_DESTAQUE, text_color=COR_DESTAQUE, anchor="w").pack(anchor="w")
        detalhe_desconto = f"  |  Cupom: {desconto}" if desconto else ""
        ctk.CTkLabel(info, text=f"{data_pagamento}  |  {serv} com {prof}  |  {forma}{detalhe_desconto}", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO, anchor="w").pack(anchor="w", pady=(3, 0))

        botoes = ctk.CTkFrame(card, fg_color="transparent")
        botoes.pack(side="right", padx=12, pady=10)
        ctk.CTkButton(botoes, text="Ver Recibo", width=100, height=34, corner_radius=RAIO_BOTAO, fg_color=COR_PRIMARIA, hover_color=COR_SECUNDARIA, command=lambda c=caminho_recibo: self.visualizar_recibo(c)).pack(pady=3)
        ctk.CTkButton(botoes, text="Baixar", width=100, height=34, corner_radius=RAIO_BOTAO, fg_color=COR_CARD, hover_color=COR_BORDA, border_width=1, border_color=COR_BORDA, command=lambda c=caminho_recibo: self.baixar_recibo(c)).pack(pady=3)

    def visualizar_recibo(self, caminho_recibo):
        if not caminho_recibo or not os.path.exists(caminho_recibo):
            messagebox.showerror("Recibo não encontrado", "O arquivo de recibo não foi encontrado.")
            return
        with open(caminho_recibo, "r", encoding="utf-8") as arquivo:
            conteudo = arquivo.read()

        janela = ctk.CTkToplevel(self)
        janela.title("Recibo")
        janela.geometry("560x520")
        janela.configure(fg_color=COR_FUNDO)
        janela.grab_set()

        texto = ctk.CTkTextbox(janela, font=("Consolas", 13), fg_color=COR_CARD, border_color=COR_BORDA, text_color=COR_TEXTO)
        texto.pack(fill="both", expand=True, padx=20, pady=20)
        texto.insert("1.0", conteudo)
        texto.configure(state="disabled")

    def baixar_recibo(self, caminho_recibo):
        if not caminho_recibo or not os.path.exists(caminho_recibo):
            messagebox.showerror("Recibo não encontrado", "O arquivo de recibo não foi encontrado.")
            return

        destino = filedialog.asksaveasfilename(
            title="Salvar recibo",
            defaultextension=".txt",
            filetypes=[("Arquivo de texto", "*.txt")],
            initialfile=os.path.basename(caminho_recibo)
        )
        if not destino:
            return

        try:
            shutil.copyfile(caminho_recibo, destino)
            messagebox.showinfo("Recibo salvo", f"Recibo salvo com sucesso!\nSalvo em: {destino}")
        except Exception as e:
            messagebox.showerror("Erro ao salvar", str(e))

    def abrir_pagamento(self, id_at, valor):
        janela = ctk.CTkToplevel(self)
        janela.title("Registrar Pagamento")
        janela.geometry("430x360")
        janela.configure(fg_color=COR_FUNDO)
        janela.grab_set()

        card = ctk.CTkFrame(janela, fg_color=COR_CARD, corner_radius=RAIO_CARD, border_width=1, border_color=COR_BORDA)
        card.pack(fill="both", expand=True, padx=24, pady=24)
        ctk.CTkLabel(card, text="Registrar Pagamento", font=FONTE_TITULO_MENOR, text_color=COR_TEXTO).pack(pady=(22, 4))
        ctk.CTkLabel(card, text=f"Valor base: R$ {valor:.2f}", font=FONTE_LABEL, text_color=COR_DESTAQUE).pack(pady=(0, 14))

        cb_forma = ctk.CTkComboBox(card, width=280, height=ALTURA_INPUT, values=["Dinheiro", "PIX", "Cartão de Débito", "Cartão de Crédito"], fg_color=COR_INPUT, border_color=COR_BORDA, button_color=COR_PRIMARIA, button_hover_color=COR_SECUNDARIA)
        cb_forma.set("PIX")
        cb_forma.pack(pady=8)
        txt_desc = self.criar_entrada(card, "Cupom de desconto (opcional)", 280)
        txt_desc.pack(pady=8)

        def confirmar():
            try:
                codigo_desconto = txt_desc.get().strip()
                if codigo_desconto and not banco.buscar_desconto_por_codigo(codigo_desconto):
                    messagebox.showerror("Cupom inválido", "O cupom informado não existe ou está inativo.")
                    return

                caminho = banco.registrar_pagamento(id_at, valor, cb_forma.get(), codigo_desconto)
                messagebox.showinfo("Pagamento aprovado", f"Pagamento registrado.\nRecibo salvo em:\n{caminho}")
                janela.destroy()
                self.atualizar_caixa()
                self.montar_indicadores()
                self.buscar_hist()
            except sqlite3.IntegrityError:
                messagebox.showerror("Erro", "Este atendimento já foi pago.")
            except Exception as e:
                messagebox.showerror("Erro", str(e))

        ctk.CTkButton(
            card,
            text="Confirmar Pagamento",
            width=280,
            height=ALTURA_BOTAO,
            corner_radius=RAIO_BOTAO,
            font=FONTE_BOTAO,
            fg_color=COR_SUCESSO,
            hover_color=COR_SUCESSO_HOVER,
            command=confirmar
        ).pack(pady=(16, 20))

    def montar_aba_historico(self):
        topo = ctk.CTkFrame(self.aba_historico, fg_color=COR_CARD_CLARO, corner_radius=RAIO_CARD, border_width=1, border_color=COR_BORDA)
        topo.pack(fill="x", padx=20, pady=(18, 10))
        ctk.CTkLabel(topo, text="Histórico", font=FONTE_TITULO_MENOR, text_color=COR_TEXTO).pack(side="left", padx=18, pady=16)
        self.txt_busca_cpf = self.criar_entrada(topo, "CPF do Cliente", 220)
        self.txt_busca_cpf.pack(side="left", padx=8, pady=14)
        self.criar_botao(topo, "Buscar por CPF", self.buscar_hist, COR_PRIMARIA, COR_SECUNDARIA, 135).pack(side="left", padx=5)
        self.criar_botao(topo, "Listar Tudo", self.listar_hist_geral, COR_CARD, COR_BORDA, 120).pack(side="left", padx=5)

        self.frame_hist = ctk.CTkScrollableFrame(self.aba_historico, fg_color=COR_INPUT, corner_radius=RAIO_CARD, border_width=1, border_color=COR_BORDA)
        self.frame_hist.pack(fill="both", expand=True, padx=20, pady=(0, 18))

    def buscar_hist(self):
        if not hasattr(self, "frame_hist"):
            return
        for w in self.frame_hist.winfo_children():
            w.destroy()
        cpf = self.txt_busca_cpf.get()
        registros = banco.buscar_historico_cliente(cpf)
        if not registros:
            self.mensagem_vazia(self.frame_hist, "Nenhum registro encontrado.")
            return
        for data, serv, prof, status, valor in registros:
            card = self.criar_card_lista(self.frame_hist)
            ctk.CTkLabel(card, text=f"{data}  •  {serv}", font=FONTE_LISTA_DESTAQUE, text_color=COR_DESTAQUE, anchor="w").pack(anchor="w", padx=16, pady=(12, 2))
            ctk.CTkLabel(card, text=f"Profissional: {prof}  |  Status: {status}  |  R$ {valor:.2f}", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO, anchor="w").pack(anchor="w", padx=16, pady=(0, 12))

    def listar_hist_geral(self):
        for w in self.frame_hist.winfo_children():
            w.destroy()
        registros = banco.listar_historico_geral()
        if not registros:
            self.mensagem_vazia(self.frame_hist, "Nenhum histórico cadastrado.")
            return
        for cli, cpf, serv, prof, data, hora, status, valor in registros:
            card = self.criar_card_lista(self.frame_hist)
            ctk.CTkLabel(card, text=f"{data} {hora}  •  {cli}", font=FONTE_LISTA_DESTAQUE, text_color=COR_DESTAQUE, anchor="w").pack(anchor="w", padx=16, pady=(12, 2))
            ctk.CTkLabel(card, text=f"CPF: {cpf}  |  {serv} com {prof}  |  {status}  |  R$ {valor:.2f}", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO, anchor="w").pack(anchor="w", padx=16, pady=(0, 12))
