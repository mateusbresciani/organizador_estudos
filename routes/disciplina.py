from flask import g, jsonify

from app import app
from model import db
from model.disciplina import Disciplina
from model.tarefa import Tarefa
from jwt import login_obrigatorio
from routes.validacao import ler_dados, texto_valido


def validar_disciplina(dados):
    if dados is None or not texto_valido(dados.get('nome'), 100):
        return 'Informe o nome da disciplina com até 100 caracteres.'
    if not texto_valido(dados.get('professor'), 100):
        return 'Informe o nome do professor com até 100 caracteres.'
    return None


@app.route('/disciplinas', methods=['POST'])
@login_obrigatorio
def cadastrar_disciplina():
    dados = ler_dados()
    erro = validar_disciplina(dados)
    if erro:
        return jsonify({'erro': erro}), 400
    disciplina = Disciplina(nome=dados['nome'].strip(), professor=dados['professor'].strip(),
                            usuario_id=g.usuario.id)
    db.session.add(disciplina)
    db.session.commit()
    return jsonify(disciplina.to_dict()), 201


@app.route('/disciplinas', methods=['GET'])
@login_obrigatorio
def listar_disciplinas():
    disciplinas = Disciplina.query.filter_by(usuario_id=g.usuario.id).order_by(Disciplina.nome).all()
    return jsonify([disciplina.to_dict() for disciplina in disciplinas]), 200


@app.route('/disciplinas/<int:id>', methods=['GET'])
@login_obrigatorio
def consultar_disciplina(id):
    disciplina = Disciplina.query.filter_by(id=id, usuario_id=g.usuario.id).first()
    if disciplina is None:
        return jsonify({'erro': 'Disciplina não encontrada.'}), 404
    return jsonify(disciplina.to_dict()), 200


@app.route('/disciplinas/<int:id>', methods=['PUT'])
@login_obrigatorio
def atualizar_disciplina(id):
    disciplina = Disciplina.query.filter_by(id=id, usuario_id=g.usuario.id).first()
    if disciplina is None:
        return jsonify({'erro': 'Disciplina não encontrada.'}), 404
    dados = ler_dados()
    erro = validar_disciplina(dados)
    if erro:
        return jsonify({'erro': erro}), 400
    disciplina.nome = dados['nome'].strip()
    disciplina.professor = dados['professor'].strip()
    db.session.commit()
    return jsonify(disciplina.to_dict()), 200


@app.route('/disciplinas/<int:id>', methods=['DELETE'])
@login_obrigatorio
def excluir_disciplina(id):
    disciplina = Disciplina.query.filter_by(id=id, usuario_id=g.usuario.id).first()
    if disciplina is None:
        return jsonify({'erro': 'Disciplina não encontrada.'}), 404
    if Tarefa.query.filter_by(disciplina_id=id).first():
        return jsonify({'erro': 'Exclua as tarefas desta disciplina primeiro.'}), 409
    db.session.delete(disciplina)
    db.session.commit()
    return jsonify({'mensagem': 'Disciplina excluída.'}), 200
