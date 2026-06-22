import banco


def popular_usuarios():
    banco.criar_tabelas()
    print("✅ Usuários padrão verificados/criados com sucesso!")
    print("Login Admin: admin@barbearia.com | Senha: 123")
    print("Login Recepção: recepcao@barbearia.com | Senha: 123")
    print("Login Profissional: barbeiro@barbearia.com | Senha: 123")


if __name__ == "__main__":
    popular_usuarios()
