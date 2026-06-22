from tkinter import messagebox
import banco


def executar_backup():
    sucesso, resultado = banco.realizar_backup_seguranca()
    if sucesso:
        messagebox.showinfo("Backup concluído", f"Backup gerado em:\n{resultado}")
    else:
        messagebox.showerror("Erro no backup", resultado)
