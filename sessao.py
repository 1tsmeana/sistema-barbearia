class SessaoUsuario:
    def __init__(self):
        self.limpar()

    def iniciar(self, pessoa_id, nome, email, perfil):
        self.pessoa_id = pessoa_id
        self.nome = nome
        self.email = email
        self.perfil = perfil
        self.autenticado = True

    def limpar(self):
        self.pessoa_id = None
        self.nome = None
        self.email = None
        self.perfil = None
        self.autenticado = False

    def possui_perfil(self, *perfis):
        return self.autenticado and self.perfil in perfis


sessao = SessaoUsuario()
