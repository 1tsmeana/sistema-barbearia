import customtkinter as ctk
from utils.estilos import *
import banco
from tkinter import filedialog, messagebox


class DashboardAdmin(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Barbearia Imperial - Painel Administrativo")
        self.geometry("1060x820")
        self.minsize(1000, 760)
        self.configure(fg_color=COR_FUNDO)

        self.montar_cabecalho()
        self.montar_indicadores()

        self.abas = ctk.CTkTabview(
            self,
            width=980,
            height=545,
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
        self.abas.pack(pady=(8, 10), padx=26, fill="both", expand=True)

        self.aba_servicos = self.abas.add("Serviços")
        self.aba_profissionais = self.abas.add("Profissionais")
        self.aba_descontos = self.abas.add("Descontos")
        self.aba_ferramentas = self.abas.add("Ferramentas")

        self.montar_aba_servicos()
        self.montar_aba_profissionais()
        self.montar_aba_descontos()
        self.montar_aba_ferramentas()

    def montar_cabecalho(self):
        cabecalho = ctk.CTkFrame(self, fg_color="transparent")
        cabecalho.pack(fill="x", padx=30, pady=(24, 8))

        bloco_texto = ctk.CTkFrame(cabecalho, fg_color="transparent")
        bloco_texto.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            bloco_texto,
            text="Painel do Administrador",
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
        ctk.CTkLabel(card, text=str(valor), font=FONTE_TITULO_MENOR, text_color=COR_DESTAQUE).pack(anchor="w", padx=16, pady=(0, 0))
        ctk.CTkLabel(card, text=legenda, font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO).pack(anchor="w", padx=16, pady=(0, 12))

    def montar_indicadores(self):
        try:
            total_pagamentos, faturamento, total_clientes, agendados, concluidos = banco.obter_relatorio_faturamento()
        except Exception:
            total_pagamentos, faturamento, total_clientes, agendados, concluidos = 0, 0.0, 0, 0, 0

        indicadores = ctk.CTkFrame(self, fg_color="transparent")
        indicadores.pack(fill="x", padx=24, pady=(4, 4))
        self.montar_card_indicador(indicadores, "Faturamento", f"R$ {faturamento:.2f}", "valor registrado no caixa")
        self.montar_card_indicador(indicadores, "Pagamentos", total_pagamentos, "atendimentos pagos")
        self.montar_card_indicador(indicadores, "Clientes", total_clientes, "cadastros ativos")
        self.montar_card_indicador(indicadores, "Agendados", agendados, "pendentes na agenda")
        self.montar_card_indicador(indicadores, "Concluídos", concluidos, "aguardando/pagos")

    def criar_entrada(self, master, placeholder, largura=270):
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

    def criar_botao_padrao(self, master, texto, comando, cor=COR_PRIMARIA, hover=COR_SECUNDARIA, largura=270, altura=ALTURA_BOTAO_PEQUENO):
        return ctk.CTkButton(
            master,
            text=texto,
            width=largura,
            height=altura,
            corner_radius=RAIO_BOTAO,
            font=FONTE_BOTAO,
            fg_color=cor,
            hover_color=hover,
            command=comando
        )

    def preparar_aba(self, aba):
        aba.grid_columnconfigure(1, weight=1)
        aba.grid_rowconfigure(0, weight=1)

        frame_form = ctk.CTkScrollableFrame(
            aba,
            width=310,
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


    def montar_aba_ferramentas(self):
        conteudo = ctk.CTkFrame(self.aba_ferramentas, fg_color="transparent")
        conteudo.pack(fill="both", expand=True, padx=28, pady=28)

        frame_relatorio = ctk.CTkFrame(
            self.aba_ferramentas,
            fg_color=COR_CARD,
            corner_radius=RAIO_CARD,
            border_width=1,
            border_color=COR_BORDA
        )
        frame_relatorio.pack(in_=conteudo, fill="x", pady=(0, 16))

        texto_relatorio = ctk.CTkFrame(frame_relatorio, fg_color="transparent")
        texto_relatorio.pack(side="left", padx=22, pady=22, fill="x", expand=True)

        ctk.CTkLabel(texto_relatorio, text="Relatório Financeiro", font=FONTE_LABEL, text_color=COR_TEXTO).pack(anchor="w")
        ctk.CTkLabel(texto_relatorio, text="Baixe um arquivo com resumo de faturamento e pagamentos", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO).pack(anchor="w", pady=(2, 0))

        acoes_relatorio = ctk.CTkFrame(frame_relatorio, fg_color="transparent")
        acoes_relatorio.pack(side="right", padx=18, pady=20)

        ctk.CTkButton(
            acoes_relatorio,
            text="Baixar Relatório",
            fg_color=COR_PRIMARIA,
            hover_color=COR_SECUNDARIA,
            width=150,
            height=40,
            corner_radius=RAIO_BOTAO,
            font=FONTE_BOTAO,
            command=self.exibir_relatorio
        ).pack(side="left", padx=6)

        frame_backup = ctk.CTkFrame(
            self.aba_ferramentas,
            fg_color=COR_CARD,
            corner_radius=RAIO_CARD,
            border_width=1,
            border_color=COR_BORDA
        )
        frame_backup.pack(in_=conteudo, fill="x")

        texto_backup = ctk.CTkFrame(frame_backup, fg_color="transparent")
        texto_backup.pack(side="left", padx=22, pady=22, fill="x", expand=True)

        ctk.CTkLabel(texto_backup, text="Backup do Sistema", font=FONTE_LABEL, text_color=COR_TEXTO).pack(anchor="w")
        ctk.CTkLabel(texto_backup, text="Salve uma cópia do banco de dados para segurança", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO).pack(anchor="w", pady=(2, 0))

        acoes_backup = ctk.CTkFrame(frame_backup, fg_color="transparent")
        acoes_backup.pack(side="right", padx=18, pady=20)

        ctk.CTkButton(
            acoes_backup,
            text="Fazer Backup",
            fg_color=COR_SUCESSO,
            hover_color=COR_SUCESSO_HOVER,
            width=150,
            height=40,
            corner_radius=RAIO_BOTAO,
            font=FONTE_BOTAO,
            command=self.executar_backup
        ).pack(side="left", padx=6)

    def exibir_relatorio(self):
        caminho = filedialog.asksaveasfilename(
            title="Salvar relatório",
            defaultextension=".txt",
            filetypes=[("Arquivo de texto", "*.txt")],
            initialfile="relatorio_faturamento.txt"
        )
        if not caminho:
            return

        sucesso, resultado = banco.gerar_relatorio_faturamento(caminho)
        if sucesso:
            messagebox.showinfo("Relatório salvo", f"Relatório gerado com sucesso!\nSalvo em: {resultado}")
        else:
            messagebox.showerror("Erro no relatório", f"Falha ao gerar relatório:\n{resultado}")

    def executar_backup(self):
        caminho = filedialog.asksaveasfilename(
            title="Salvar backup",
            defaultextension=".db",
            filetypes=[("Banco SQLite", "*.db"), ("Todos os arquivos", "*.*")],
            initialfile="backup_barbearia.db"
        )
        if not caminho:
            return

        sucesso, resultado = banco.realizar_backup_seguranca(caminho)
        if sucesso:
            messagebox.showinfo("Backup concluído", f"Cópia de segurança gerada com sucesso!\nSalvo em: {resultado}")
        else:
            messagebox.showerror("Erro no backup", f"Falha ao tentar duplicar banco de dados:\n{resultado}")

    def montar_aba_servicos(self):
        frame_form, self.frame_lista_serv = self.preparar_aba(self.aba_servicos)

        ctk.CTkLabel(frame_form, text="Novo Serviço", font=FONTE_TITULO_MENOR, text_color=COR_TEXTO).pack(anchor="w", padx=20, pady=(22, 4))
        ctk.CTkLabel(frame_form, text="Cadastre os serviços oferecidos", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO).pack(anchor="w", padx=20, pady=(0, 18))

        self.txt_nome_serv = self.criar_entrada(frame_form, "Nome do serviço")
        self.txt_nome_serv.pack(pady=7)
        self.txt_desc_serv = self.criar_entrada(frame_form, "Descrição")
        self.txt_desc_serv.pack(pady=7)
        self.txt_val_serv = self.criar_entrada(frame_form, "Valor (Ex: 45.00)")
        self.txt_val_serv.pack(pady=7)

        self.criar_botao_padrao(frame_form, "Cadastrar Serviço", self.salvar_servico, COR_SUCESSO, COR_SUCESSO_HOVER).pack(pady=(18, 6))
        self.atualizar_lista_servicos()

    def atualizar_lista_servicos(self):
        for widget in self.frame_lista_serv.winfo_children():
            widget.destroy()
        servicos = banco.listar_servicos()
        if not servicos:
            ctk.CTkLabel(self.frame_lista_serv, text="Nenhum serviço cadastrado ainda.", font=FONTE_TEXTO, text_color=COR_TEXTO_SECUNDARIO).pack(pady=30)
            return
        for serv in servicos:
            id_serv, nome, desc, valor = serv
            card = ctk.CTkFrame(self.frame_lista_serv, fg_color=COR_CARD_CLARO, corner_radius=RAIO_CARD, border_width=1, border_color=COR_BORDA)
            card.pack(fill="x", pady=7, padx=8)

            info = ctk.CTkFrame(card, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True, padx=16, pady=12)
            ctk.CTkLabel(info, text=nome, font=FONTE_LISTA_DESTAQUE, text_color=COR_TEXTO, anchor="w").pack(anchor="w")
            ctk.CTkLabel(info, text=desc if desc else "Sem descrição", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO, anchor="w").pack(anchor="w", pady=(3, 0))

            ctk.CTkLabel(card, text=f"R$ {valor:.2f}", font=FONTE_LABEL, text_color=COR_DESTAQUE).pack(side="left", padx=12)
            ctk.CTkButton(card, text="Excluir", width=82, height=34, corner_radius=RAIO_BOTAO, fg_color=COR_ERRO, hover_color=COR_ERRO_HOVER, command=lambda id_s=id_serv: self.deletar_servico(id_s)).pack(side="right", padx=14)

    def salvar_servico(self):
        nome = self.txt_nome_serv.get()
        desc = self.txt_desc_serv.get()
        valor = self.txt_val_serv.get()
        if nome and valor:
            try:
                banco.cadastrar_servico(nome, desc, float(valor))
                self.txt_nome_serv.delete(0, 'end')
                self.txt_desc_serv.delete(0, 'end')
                self.txt_val_serv.delete(0, 'end')
                self.atualizar_lista_servicos()
            except ValueError:
                messagebox.showerror("Erro", "Informe um valor válido.")

    def deletar_servico(self, id_servico):
        banco.excluir_servico(id_servico)
        self.atualizar_lista_servicos()

    def montar_aba_profissionais(self):
        frame_form, self.frame_lista_prof = self.preparar_aba(self.aba_profissionais)

        ctk.CTkLabel(frame_form, text="Novo Profissional", font=FONTE_TITULO_MENOR, text_color=COR_TEXTO).pack(anchor="w", padx=20, pady=(22, 4))
        ctk.CTkLabel(frame_form, text="Inclua barbeiros e equipe", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO).pack(anchor="w", padx=20, pady=(0, 18))

        self.txt_nome_prof = self.criar_entrada(frame_form, "Nome completo")
        self.txt_nome_prof.pack(pady=5)
        self.txt_cpf_prof = self.criar_entrada(frame_form, "CPF")
        self.txt_cpf_prof.pack(pady=5)
        self.txt_email_prof = self.criar_entrada(frame_form, "E-mail")
        self.txt_email_prof.pack(pady=5)
        self.txt_tel_prof = self.criar_entrada(frame_form, "Telefone")
        self.txt_tel_prof.pack(pady=5)
        self.txt_cargo_prof = self.criar_entrada(frame_form, "Cargo")
        self.txt_cargo_prof.pack(pady=5)
        self.txt_esp_prof = self.criar_entrada(frame_form, "Especialidade")
        self.txt_esp_prof.pack(pady=5)

        self.criar_botao_padrao(
            frame_form,
            "Cadastrar Profissional",
            self.salvar_profissional,
            COR_SUCESSO,
            COR_SUCESSO_HOVER,
            largura=270,
            altura=ALTURA_BOTAO
        ).pack(pady=(18, 8))
        self.atualizar_lista_profissionais()

    def atualizar_lista_profissionais(self):
        for widget in self.frame_lista_prof.winfo_children():
            widget.destroy()
        profissionais = banco.listar_profissionais()
        if not profissionais:
            ctk.CTkLabel(self.frame_lista_prof, text="Nenhum profissional cadastrado ainda.", font=FONTE_TEXTO, text_color=COR_TEXTO_SECUNDARIO).pack(pady=30)
            return
        for prof in profissionais:
            id_prof, nome, cpf, email, tel, cargo, esp = prof
            card = ctk.CTkFrame(self.frame_lista_prof, fg_color=COR_CARD_CLARO, corner_radius=RAIO_CARD, border_width=1, border_color=COR_BORDA)
            card.pack(fill="x", pady=7, padx=8)

            avatar = ctk.CTkFrame(card, width=44, height=44, corner_radius=15, fg_color=COR_INPUT)
            avatar.pack(side="left", padx=(14, 10), pady=12)
            avatar.pack_propagate(False)
            iniciais = "".join([parte[0] for parte in nome.split()[:2]]).upper() or "P"
            ctk.CTkLabel(avatar, text=iniciais, font=FONTE_LABEL, text_color=COR_DESTAQUE).place(relx=0.5, rely=0.5, anchor="center")

            info = ctk.CTkFrame(card, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True, pady=12)
            ctk.CTkLabel(info, text=f"{nome}  •  {cargo or 'Equipe'}", font=FONTE_LISTA_DESTAQUE, text_color=COR_TEXTO, anchor="w").pack(anchor="w")
            ctk.CTkLabel(info, text=f"Tel: {tel or '-'}  |  Esp: {esp or '-'}", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO, anchor="w").pack(anchor="w", pady=(3, 0))

            ctk.CTkButton(card, text="Excluir", width=82, height=34, corner_radius=RAIO_BOTAO, fg_color=COR_ERRO, hover_color=COR_ERRO_HOVER, command=lambda id_p=id_prof: self.deletar_profissional(id_p)).pack(side="right", padx=14)

    def salvar_profissional(self):
        nome = self.txt_nome_prof.get()
        cpf = self.txt_cpf_prof.get()
        email = self.txt_email_prof.get()
        tel = self.txt_tel_prof.get()
        cargo = self.txt_cargo_prof.get()
        esp = self.txt_esp_prof.get()
        if nome and cpf and email:
            banco.cadastrar_profissional(nome, cpf, email, tel, cargo, esp)
            self.txt_nome_prof.delete(0, 'end')
            self.txt_cpf_prof.delete(0, 'end')
            self.txt_email_prof.delete(0, 'end')
            self.txt_tel_prof.delete(0, 'end')
            self.txt_cargo_prof.delete(0, 'end')
            self.txt_esp_prof.delete(0, 'end')
            self.atualizar_lista_profissionais()

    def deletar_profissional(self, id_prof):
        banco.excluir_profissional(id_prof)
        self.atualizar_lista_profissionais()

    def montar_aba_descontos(self):
        frame_form, self.frame_lista_desc = self.preparar_aba(self.aba_descontos)

        ctk.CTkLabel(frame_form, text="Novo Cupom", font=FONTE_TITULO_MENOR, text_color=COR_TEXTO).pack(anchor="w", padx=20, pady=(22, 4))
        ctk.CTkLabel(frame_form, text="Crie descontos para o caixa", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO).pack(anchor="w", padx=20, pady=(0, 18))

        self.txt_cod_desc = self.criar_entrada(frame_form, "Código (Ex: PROMO10)")
        self.txt_cod_desc.pack(pady=7)
        self.txt_porc_desc = self.criar_entrada(frame_form, "Porcentagem (Ex: 10.0)")
        self.txt_porc_desc.pack(pady=7)
        self.txt_desc_desc = self.criar_entrada(frame_form, "Descrição do cupom")
        self.txt_desc_desc.pack(pady=7)

        self.criar_botao_padrao(frame_form, "Criar Cupom", self.salvar_desconto, COR_SUCESSO, COR_SUCESSO_HOVER).pack(pady=(18, 6))
        self.atualizar_lista_descontos()

    def atualizar_lista_descontos(self):
        for widget in self.frame_lista_desc.winfo_children():
            widget.destroy()
        descontos = banco.listar_descontos()
        if not descontos:
            ctk.CTkLabel(self.frame_lista_desc, text="Nenhum cupom cadastrado ainda.", font=FONTE_TEXTO, text_color=COR_TEXTO_SECUNDARIO).pack(pady=30)
            return
        for desc in descontos:
            id_desc, codigo, porcentagem, descricao = desc
            card = ctk.CTkFrame(self.frame_lista_desc, fg_color=COR_CARD_CLARO, corner_radius=RAIO_CARD, border_width=1, border_color=COR_BORDA)
            card.pack(fill="x", pady=7, padx=8)

            info = ctk.CTkFrame(card, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True, padx=16, pady=12)
            ctk.CTkLabel(info, text=f"Cupom {codigo}", font=FONTE_LISTA_DESTAQUE, text_color=COR_TEXTO, anchor="w").pack(anchor="w")
            ctk.CTkLabel(info, text=descricao if descricao else "Sem descrição", font=FONTE_TEXTO_PEQUENO, text_color=COR_TEXTO_SECUNDARIO, anchor="w").pack(anchor="w", pady=(3, 0))

            ctk.CTkLabel(card, text=f"{porcentagem}% OFF", font=FONTE_LABEL, text_color=COR_DESTAQUE).pack(side="left", padx=12)
            ctk.CTkButton(card, text="Excluir", width=82, height=34, corner_radius=RAIO_BOTAO, fg_color=COR_ERRO, hover_color=COR_ERRO_HOVER, command=lambda id_d=id_desc: self.deletar_desconto(id_d)).pack(side="right", padx=14)

    def salvar_desconto(self):
        codigo = self.txt_cod_desc.get().upper()
        porc = self.txt_porc_desc.get()
        desc = self.txt_desc_desc.get()

        if codigo and porc:
            try:
                sucesso = banco.cadastrar_desconto(codigo, float(porc), desc)

                if sucesso:
                    self.txt_cod_desc.delete(0, 'end')
                    self.txt_porc_desc.delete(0, 'end')
                    self.txt_desc_desc.delete(0, 'end')
                    self.atualizar_lista_descontos()
                else:
                    messagebox.showwarning("Atenção", f"O cupom {codigo} já existe no sistema!")

            except ValueError:
                messagebox.showerror("Erro", "A porcentagem deve ser um número (Ex: 10.0)")
        else:
            messagebox.showwarning("Atenção", "Preencha o Código e a Porcentagem antes de salvar.")

    def deletar_desconto(self, id_desc):
        banco.excluir_desconto(id_desc)
        self.atualizar_lista_descontos()
