from banco import criar_tabelas
from login import Login


if __name__ == "__main__":
    criar_tabelas()
    app = Login()
    app.mainloop()
