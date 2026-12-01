from model import db


class Disciplina(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    professor = db.Column(db.String(100), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)
    __table_args__ = (db.UniqueConstraint('usuario_id', 'nome'),)

    def to_dict(self):
        return {'id': self.id, 'nome': self.nome, 'professor': self.professor}
