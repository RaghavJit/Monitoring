from flask import Flask
from routes import routes
from scheduler import start_scheduler

app = Flask(__name__)
app.register_blueprint(routes)

start_scheduler()

if __name__ == "__main__":
    app.run(debug=True)
