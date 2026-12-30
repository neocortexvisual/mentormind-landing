"""Comandos locais: migrate e create-admin. Não há cadastro público."""
import argparse
import getpass
from uuid import uuid4

from .auth import passwords
from .db import connect, migrate


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['migrate', 'create-admin'])
    args = parser.parse_args()
    if args.command == 'migrate':
        migrate()
        print('Tabelas do blog criadas/verificadas.')
        return
    email = input('E-mail do gestor: ').strip().lower()
    password = getpass.getpass('Senha (mínimo 12 caracteres): ')
    confirmation = getpass.getpass('Confirme a senha: ')
    if '@' not in email or len(email) > 254 or len(password) < 12 or len(password) > 256 or password != confirmation:
        raise SystemExit('E-mail, senha ou confirmação inválidos.')
    with connect() as db:
        db.execute('INSERT INTO blog_users(id,email,password_hash) VALUES(%s,%s,%s)', (uuid4(), email, passwords.hash(password)))
    print('Gestor criado. Entre em /meublog.')


if __name__ == '__main__':
    main()
