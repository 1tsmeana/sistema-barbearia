import banco


def popular_desconto_padrao():
    banco.criar_tabelas()
    sucesso = banco.cadastrar_desconto('PROMO10', 10.0, 'Dez por cento')
    if sucesso:
        print('✅ Cupom PROMO10 cadastrado com sucesso no sistema!')
    else:
        print('⚠️ O cupom PROMO10 já existe no banco de dados!')


if __name__ == '__main__':
    popular_desconto_padrao()
