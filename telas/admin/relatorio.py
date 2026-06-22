from tkinter import messagebox
import banco


def abrir_relatorio_faturamento():
    total_pagamentos, faturamento, total_clientes, agendados, concluidos = banco.obter_relatorio_faturamento()
    messagebox.showinfo(
        "Relatório de Faturamento",
        f"Total de pagamentos: {total_pagamentos}\n"
        f"Faturamento total: R$ {faturamento:.2f}\n"
        f"Clientes ativos: {total_clientes}\n"
        f"Agendamentos pendentes: {agendados}\n"
        f"Atendimentos concluídos: {concluidos}"
    )
