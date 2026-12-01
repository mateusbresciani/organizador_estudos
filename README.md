# Organizador de Estudos

API para cadastrar disciplinas e organizar tarefas de estudo com prazo e situação.

Alunos: Mateus Bresciani e Igor Silva Martins  
Disciplina: Linguagem de Programação - ADS, 2º semestre

## Executar no Windows

É necessário ter Python 3.11 ou superior instalado. Abra o terminal na pasta do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m flask --app app run
```

A API fica em http://127.0.0.1:5000. Use Ctrl+C para encerrar.
O comando de execução é o do Flask acima; executar somente `python app.py` não inicia o servidor.
Na primeira execução são criados o banco `instance/estudos.db` e o arquivo `.secrets.toml`,
com uma chave aleatória para os tokens. Não envie esses arquivos ao GitHub.
Os dados continuam salvos quando a aplicação é encerrada.

## Módulos

- Usuários: cadastro, login, consulta do próprio perfil e atualização de nome e senha.
- Disciplinas: cadastro, listagem, consulta, alteração e exclusão.
- Tarefas: cadastro, listagem, consulta, alteração e exclusão, com filtros por disciplina e status.

Este projeto é uma API: os resultados são JSON e não existe uma tela de cadastro no navegador.
Os exemplos podem ser executados pelo Postman, importando `postman_collection.json`.

## Organização

```text
model/                 Tabelas do banco de dados
routes/                Rotas e validação dos dados
app.py                 Configuração e inicialização da aplicação
jwt.py                 Criação e validação dos tokens
settings.toml          Configuração do banco SQLite
requirements.txt       Bibliotecas necessárias
postman_collection.json Exemplos para testar a API
```

## Rotas

Todas as rotas protegidas recebem o cabeçalho `Authorization: Bearer TOKEN`.
O token é devolvido no login e vale por 30 minutos. Uma troca de senha não revoga
um token já emitido; ele continua válido até seu vencimento.

| Método | Rota | Operação | Token |
| --- | --- | --- | --- |
| GET | / | Mensagem inicial | Não |
| POST | /usuarios | Cadastrar usuário | Não |
| POST | /login | Fazer login | Não |
| GET | /usuarios/me | Consultar o próprio perfil | Sim |
| PUT | /usuarios/me | Alterar nome e, opcionalmente, senha | Sim |
| POST | /disciplinas | Cadastrar disciplina | Sim |
| GET | /disciplinas | Listar disciplinas | Sim |
| GET | /disciplinas/ID | Consultar disciplina | Sim |
| PUT | /disciplinas/ID | Alterar disciplina | Sim |
| DELETE | /disciplinas/ID | Excluir disciplina sem tarefas | Sim |
| POST | /tarefas | Cadastrar tarefa | Sim |
| GET | /tarefas | Listar tarefas por prazo | Sim |
| GET | /tarefas/ID | Consultar tarefa | Sim |
| PUT | /tarefas/ID | Alterar tarefa ou marcar como concluída | Sim |
| DELETE | /tarefas/ID | Excluir tarefa | Sim |

## Sequência de teste no Postman

1. Importe a coleção. A variável `base_url` já aponta para o endereço local.
2. Execute **Cadastrar usuário**. O exemplo usa dados fictícios de teste.
3. Execute **Login**. A coleção salva o token automaticamente.
4. Execute **Cadastrar disciplina**. A coleção salva o ID retornado.
5. Execute **Cadastrar tarefa**. A coleção também salva o ID dessa tarefa.
6. Consulte as tarefas e execute **Concluir tarefa**.
7. Consulte o filtro de concluídas. A tarefa deve aparecer na lista.
8. Tente excluir a disciplina com a tarefa ainda cadastrada: a API retorna 409.
9. Exclua a tarefa e depois a disciplina: ambas as exclusões retornam 200.

Se cadastrar o mesmo e-mail novamente, a API responde 409. Nesse caso,
use o login existente ou troque o e-mail do exemplo nas duas requisições.
Após 30 minutos, faça login novamente para obter outro token.

### Corpos JSON

Cadastro de usuário:

```json
{"nome": "Aluno Teste", "email": "aluno@example.com", "senha": "estudo123"}
```

Login:

```json
{"email": "aluno@example.com", "senha": "estudo123"}
```

Cadastro ou alteração de disciplina:

```json
{"nome": "Linguagem de Programação", "professor": "Yuri Gobatto"}
```

Cadastro ou alteração de tarefa (use o ID real da disciplina):

```json
{
  "titulo": "Revisar rotas Flask",
  "descricao": "Estudar GET, POST, PUT e DELETE",
  "prazo": "2026-12-10",
  "status": "pendente",
  "disciplina_id": 1
}
```

Para concluir, envie o mesmo corpo por PUT para `/tarefas/ID`, mudando `status` para
`concluida`. O PUT recebe os dados completos: título, prazo e disciplina são obrigatórios;
descrição omitida vira texto vazio e status omitido vira `pendente`.

Atualização do perfil:

```json
{"nome": "Aluno Teste Atualizado", "senha": "novaSenha123"}
```

O nome é obrigatório no PUT do perfil; a senha é opcional. O e-mail não é alterado.

Filtros de listagem:

```text
GET /tarefas?status=pendente
GET /tarefas?status=concluida
GET /tarefas?disciplina_id=1
GET /tarefas?disciplina_id=1&status=pendente
```

## Regras e respostas

- Cada usuário acessa apenas suas disciplinas e as tarefas dessas disciplinas.
- O e-mail é único, convertido para minúsculas e validado de forma básica.
- A senha tem de 6 a 128 caracteres e é armazenada como hash, sem aparecer nas respostas.
- O nome da disciplina não pode se repetir para o mesmo usuário, com a mesma grafia.
- O prazo deve ser uma data válida no formato `AAAA-MM-DD`. Datas passadas são aceitas.
- Os estados de uma tarefa são `pendente` e `concluida`.
- É necessário excluir as tarefas antes de excluir a disciplina.
- Não há exclusão de usuário, notificações, recuperação de senha nem interface gráfica nesta versão.

| Código | Significado neste projeto |
| --- | --- |
| 200 | Consulta, login, alteração ou exclusão realizada |
| 201 | Cadastro criado |
| 400 | Dados ou filtros inválidos |
| 401 | Login incorreto ou token ausente, inválido ou expirado |
| 404 | Rota ou registro não encontrado; inclui registro de outro usuário |
| 405 | Método HTTP não permitido |
| 409 | Cadastro duplicado ou disciplina com tarefas |

## Entender o código

Comece por `app.py`, que configura o Flask e cria as tabelas. Depois veja as classes em
`model/`: cada uma representa uma tabela. As funções em `routes/` recebem a requisição,
validam o JSON, consultam ou alteram o banco e devolvem uma resposta.

O `@login_obrigatorio` executa a validação do token antes da função da rota.
Ele coloca o usuário autenticado em `g.usuario`, disponível durante a requisição.
Uma disciplina guarda `usuario_id`, e uma tarefa guarda `disciplina_id`.
Assim, a tarefa pertence ao usuário que cadastrou sua disciplina.

O `db.session.add()` prepara a inclusão, `db.session.delete()` prepara a exclusão
e `db.session.commit()` salva a alteração. `jsonify()` monta a resposta JSON.

## Verificação realizada

Foram verificadas 67 requisições com o cliente de testes do Flask, incluindo o fluxo de
cadastro, login, disciplinas e tarefas; dados inválidos; token expirado; registros duplicados;
e tentativas de acessar, alterar ou excluir registros de outro usuário.
Também foi conferido que o banco mantém os dados ao abrir uma nova conexão.
Esses testes foram locais; não foi feita publicação em servidor externo.

## Referência e entrega

A organização do projeto segue o esqueleto indicado pelo professor:
https://github.com/YuriGobatto/lp-flask-python

Foi mantida a divisão entre `model`, `routes`, `app.py`, `jwt.py` e arquivos de configuração.
A validação JWT retorna o dicionário produzido por `decode`, sem desempacotá-lo em três partes.
O banco é inicializado antes da importação das rotas, evitando dependências circulares nos modelos.

O repositório dos alunos ainda precisa ser criado. O link do esqueleto acima é uma referência,
não substitui o endereço do repositório próprio exigido no trabalho. Após a publicação,
inclua o endereço real na documentação PDF.
