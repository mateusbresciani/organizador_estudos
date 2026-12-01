from model import db


class Tarefa(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(120), nullable=False)
    descricao = db.Column(db.String(500), nullable=False, default='')
    prazo = db.Column(db.Date, nullable=False)
    status = db.Column(db.String(20), nullable=False, default='pendente')
    disciplina_id = db.Column(db.Integer, db.ForeignKey('disciplina.id'), nullable=False)

    def to_dict(self):
        return {
            'id': self.id, 'titulo': self.titulo, 'descricao': self.descricao,
            'prazo': self.prazo.isoformat(), 'status': self.status,
            'disciplina_id': self.disciplina_id
        }
