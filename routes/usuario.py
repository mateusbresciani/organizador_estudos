from flask import g, jsonify
from werkzeug.security import check_password_hash, generate_password_hash

from app import app
from model import db
from model.usuario import Usuario
from jwt import gerar_token, login_obrigatorio
from routes.validacao import ler_dados, texto_valido


@app.route('/usuarios', methods=['POST'])
def cadastrar_usuario():
    dados = ler_dados()
    if dados is None or not texto_valido(dados.get('nome'), 80):
        return jsonify({'erro': 'Informe um nome com até 80 caracteres.'}), 400
    if not texto_valido(dados.get('email'), 120):
        return jsonify({'erro': 'Informe um e-mail com até 120 caracteres.'}), 400
    email = dados['email'].strip().lower()
    if email.count('@') != 1 or not all(email.split('@')) or any(c.isspace() for c in email):
        return jsonify({'erro': 'E-mail inválido.'}), 400
    senha = dados.get('senha')
    if not isinstance(senha, str) or not 6 <= len(senha) <= 128 or not senha.strip():
        return jsonify({'erro': 'A senha deve ter entre 6 e 128 caracteres.'}), 400
    if Usuario.query.filter_by(email=email).first():
        return jsonify({'erro': 'Este e-mail já está cadastrado.'}), 409

    usuario = Usuario(nome=dados['nome'].strip(), email=email,
                      senha=generate_password_hash(senha))
    db.session.add(usuario)
    db.session.commit()
    return jsonify(usuario.to_dict()), 201


@app.route('/login', methods=['POST'])
def login():
    dados = ler_dados()
    if dados is None or not texto_valido(dados.get('email'), 120):
        return jsonify({'erro': 'Informe e-mail e senha.'}), 400
    if not isinstance(dados.get('senha'), str) or not 1 <= len(dados['senha']) <= 128:
        return jsonify({'erro': 'Informe e-mail e senha.'}), 400
    usuario = Usuario.query.filter_by(email=dados['email'].strip().lower()).first()
    if usuario is None or not check_password_hash(usuario.senha, dados['senha']):
        return jsonify({'erro': 'E-mail ou senha incorretos.'}), 401
    return jsonify({'token': gerar_token(usuario.id), 'usuario': usuario.to_dict()}), 200


@app.route('/usuarios/me', methods=['GET'])
@login_obrigatorio
def consultar_usuario():
    return jsonify(g.usuario.to_dict()), 200


@app.route('/usuarios/me', methods=['PUT'])
@login_obrigatorio
def atualizar_usuario():
    dados = ler_dados()
    if dados is None or not texto_valido(dados.get('nome'), 80):
        return jsonify({'erro': 'Informe um nome com até 80 caracteres.'}), 400
    senha = dados.get('senha')
    if 'senha' in dados:
        if not isinstance(senha, str) or not 6 <= len(senha) <= 128 or not senha.strip():
            return jsonify({'erro': 'A senha deve ter entre 6 e 128 caracteres.'}), 400
        g.usuario.senha = generate_password_hash(senha)
    g.usuario.nome = dados['nome'].strip()
    db.session.commit()
    return jsonify(g.usuario.to_dict()), 200
