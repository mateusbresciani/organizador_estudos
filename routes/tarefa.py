from datetime import date

from flask import g, jsonify, request

from app import app
from model import db
from model.disciplina import Disciplina
from model.tarefa import Tarefa
from jwt import login_obrigatorio
from routes.validacao import ler_dados, texto_valido


def tarefas_usuario():
    return Tarefa.query.join(Disciplina).filter(Disciplina.usuario_id == g.usuario.id)


def validar_tarefa(dados):
    if dados is None or not texto_valido(dados.get('titulo'), 120):
        return 'Informe um título com até 120 caracteres.'
    descricao = dados.get('descricao', '')
    if not isinstance(descricao, str) or len(descricao) > 500:
        return 'A descrição deve ser um texto com até 500 caracteres.'
    if dados.get('status', 'pendente') not in ('pendente', 'concluida'):
        return 'O status deve ser pendente ou concluida.'
    prazo = dados.get('prazo')
    if not isinstance(prazo, str):
        return 'Informe o prazo no formato AAAA-MM-DD.'
    try:
        data = date.fromisoformat(prazo)
        if data.isoformat() != prazo:
            return 'Informe o prazo no formato AAAA-MM-DD.'
    except ValueError:
        return 'Informe uma data válida no formato AAAA-MM-DD.'
    if type(dados.get('disciplina_id')) is not int or dados['disciplina_id'] <= 0:
        return 'Informe um disciplina_id inteiro positivo.'
    return None


def preencher_tarefa(tarefa, dados):
    tarefa.titulo = dados['titulo'].strip()
    tarefa.descricao = dados.get('descricao', '').strip()
    tarefa.prazo = date.fromisoformat(dados['prazo'])
    tarefa.status = dados.get('status', 'pendente')
    tarefa.disciplina_id = dados['disciplina_id']


@app.route('/tarefas', methods=['POST'])
@login_obrigatorio
def cadastrar_tarefa():
    dados = ler_dados()
    erro = validar_tarefa(dados)
    if erro:
        return jsonify({'erro': erro}), 400
    disciplina = Disciplina.query.filter_by(id=dados['disciplina_id'], usuario_id=g.usuario.id).first()
    if disciplina is None:
        return jsonify({'erro': 'Disciplina não encontrada.'}), 404
    tarefa = Tarefa()
    preencher_tarefa(tarefa, dados)
    db.session.add(tarefa)
    db.session.commit()
    return jsonify(tarefa.to_dict()), 201


@app.route('/tarefas', methods=['GET'])
@login_obrigatorio
def listar_tarefas():
    consulta = tarefas_usuario()
    if 'status' in request.args:
        status = request.args['status']
        if status not in ('pendente', 'concluida'):
            return jsonify({'erro': 'Filtro de status inválido.'}), 400
        consulta = consulta.filter(Tarefa.status == status)
    if 'disciplina_id' in request.args:
        id_disciplina = request.args.get('disciplina_id', type=int)
        if id_disciplina is None or id_disciplina <= 0:
            return jsonify({'erro': 'Filtro de disciplina inválido.'}), 400
        consulta = consulta.filter(Tarefa.disciplina_id == id_disciplina)
    tarefas = consulta.order_by(Tarefa.prazo, Tarefa.id).all()
    return jsonify([tarefa.to_dict() for tarefa in tarefas]), 200


@app.route('/tarefas/<int:id>', methods=['GET'])
@login_obrigatorio
def consultar_tarefa(id):
    tarefa = tarefas_usuario().filter(Tarefa.id == id).first()
    if tarefa is None:
        return jsonify({'erro': 'Tarefa não encontrada.'}), 404
    return jsonify(tarefa.to_dict()), 200


@app.route('/tarefas/<int:id>', methods=['PUT'])
@login_obrigatorio
def atualizar_tarefa(id):
    tarefa = tarefas_usuario().filter(Tarefa.id == id).first()
    if tarefa is None:
        return jsonify({'erro': 'Tarefa não encontrada.'}), 404
    dados = ler_dados()
    erro = validar_tarefa(dados)
    if erro:
        return jsonify({'erro': erro}), 400
    disciplina = Disciplina.query.filter_by(id=dados['disciplina_id'], usuario_id=g.usuario.id).first()
    if disciplina is None:
        return jsonify({'erro': 'Disciplina não encontrada.'}), 404
    preencher_tarefa(tarefa, dados)
    db.session.commit()
    return jsonify(tarefa.to_dict()), 200


@app.route('/tarefas/<int:id>', methods=['DELETE'])
@login_obrigatorio
def excluir_tarefa(id):
    tarefa = tarefas_usuario().filter(Tarefa.id == id).first()
    if tarefa is None:
        return jsonify({'erro': 'Tarefa não encontrada.'}), 404
    db.session.delete(tarefa)
    db.session.commit()
    return jsonify({'mensagem': 'Tarefa excluída.'}), 200
