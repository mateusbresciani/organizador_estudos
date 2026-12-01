from pathlib import Path
import secrets

from flask import Flask, jsonify
from dynaconf import FlaskDynaconf
from sqlalchemy.exc import IntegrityError

from model import db


app = Flask(__name__)
pasta = Path(__file__).parent
arquivo_secreto = pasta / '.secrets.toml'

# A chave fica apenas no computador que executa a API.
if not arquivo_secreto.exists():
    chave = secrets.token_hex(32)
    arquivo_secreto.write_text(f'[default]\nSECRET_KEY = "{chave}"\n', encoding='utf-8')

FlaskDynaconf(app, settings_files=[str(pasta / 'settings.toml'), str(arquivo_secreto)])
db.init_app(app)

from model.usuario import Usuario
from model.disciplina import Disciplina
from model.tarefa import Tarefa

with app.app_context():
    db.create_all()

from routes import usuario, disciplina, tarefa


@app.route('/')
def inicio():
    return jsonify({'mensagem': 'API Organizador de Estudos'})


@app.errorhandler(IntegrityError)
def conflito_banco(erro):
    db.session.rollback()
    return jsonify({'erro': 'Os dados entram em conflito com um cadastro existente.'}), 409


@app.errorhandler(404)
def rota_nao_encontrada(erro):
    return jsonify({'erro': 'Rota não encontrada.'}), 404


@app.errorhandler(405)
def metodo_incorreto(erro):
    return jsonify({'erro': 'Método HTTP não permitido nesta rota.'}), 405
