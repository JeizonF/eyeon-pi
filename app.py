from flask import Flask
from blueprints.resumo import resumo_bp
from blueprints.usuario import usuario_bp
from blueprints.avaliacao import avaliacao_bp
from database import criar_banco


app = Flask(__name__)
app.secret_key = "roro"

criar_banco()

app.register_blueprint(resumo_bp)
app.register_blueprint(usuario_bp)
app.register_blueprint(avaliacao_bp)

if __name__ == "__main__":
    app.run(debug=True)
