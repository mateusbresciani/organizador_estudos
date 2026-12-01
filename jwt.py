from datetime import datetime, timedelta, timezone
from functools import wraps

from flask import current_app, g, jsonify, request
from jose import JWTError, jwt

from model import db
from model.usuario import Usuario


def gerar_token(usuario_id):
    agora = datetime.now(timezone.utc)
    dados = {'sub': str(usuario_id), 'iat': agora, 'exp': agora + timedelta(minutes=30)}
    return jwt.encode(dados, current_app.config['SECRET_KEY'], algorithm='HS256')


def verificar_token(token):
    try:
        return jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'],
                          options={'require_exp': True, 'require_sub': True})
    except JWTError:
        return None


def login_obrigatorio(funcao):
    @wraps(funcao)
    def validar(*args, **kwargs):
        partes = request.headers.get('Authorization', '').split()
        if len(partes) != 2 or partes[0].lower() != 'bearer':
            return jsonify({'erro': 'Informe o token no formato Bearer TOKEN.'}), 401

        dados = verificar_token(partes[1])
        if dados is None or not dados.get('sub', '').isdigit():
            return jsonify({'erro': 'Token inválido ou expirado.'}), 401

        g.usuario = db.session.get(Usuario, int(dados['sub']))
        if g.usuario is None:
            return jsonify({'erro': 'Usuário não encontrado para este token.'}), 401
        return funcao(*args, **kwargs)
    return validar
