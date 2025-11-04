from flask import Flask, request, redirect, url_for, render_template, jsonify, make_response
import requests

# /workspaces/FlaskFrontend/app.py

app = Flask(__name__, template_folder="frontend")

API_BASE = "https://flaskapiexample-production.up.railway.app"

@app.route("/", methods=["GET"])
def index():
        return render_template("register.html", result=None)

@app.route('/register', methods=['GET'])
def register_page():
    return render_template("register.html", result=None)

@app.route("/login", methods=["POST"])
def do_login():
        username = request.form.get("username", "")
        password = request.form.get("password", "")
        login_url = f"{API_BASE}/users/login"

        payload = {"username": username, "password": password}
        headers = {"Content-Type": "application/json"}

        try:
                resp = requests.post(login_url, json=payload, headers=headers, timeout=10)
        except requests.RequestException as e:
                result = {"success": False, "message": f"Error de conexión: {e}"}
                return render_template("register.html", result=result)

        # Intenta extraer token de varias claves comunes
        token = None
        if resp.ok:
                try:
                        data = resp.json()
                except ValueError:
                        data = {}
                # Buscar token en claves comunes
                for key in ("token", "access_token", "accessToken", "auth_token"):
                        if isinstance(data, dict) and key in data:
                                token = data[key]
                                break
                # si la API devuelve el token anidado
                if not token and isinstance(data, dict):
                        for v in data.values():
                                if isinstance(v, str) and len(v) > 10:
                                        token = v
                                        break

                if token:
                        result = {"success": True, "token": token}
                        return render_template("register.html", result=result)

        # Si no ok o no token
        message = f"Respuesta del servidor: {resp.status_code}"
        try:
                txt = resp.text
                if txt:
                        message += f" - {txt[:200]}"
        except Exception:
                pass

        result = {"success": False, "message": message}
        return render_template("register.html", result=result)

@app.route("/users/register", methods=["POST"])
def users_register():
    # Espera JSON desde el frontend y lo reenvía al API externo
    try:
        payload = request.get_json(force=True)
    except Exception:
        return jsonify({"error": "JSON inválido"}), 400

    register_url = f"{API_BASE}/users/register"
    headers = {"Content-Type": "application/json"}
    try:
        resp = requests.post(register_url, json=payload, headers=headers, timeout=10)
    except requests.RequestException as e:
        return jsonify({"error": f"Error de conexión: {e}"}), 502

    # Intentar devolver JSON del backend remoto, si no devuelve JSON retorna texto
    try:
        content = resp.json()
    except ValueError:
        content = {"message": resp.text}

    return make_response(jsonify(content), resp.status_code)

if __name__ == "__main__":
        app.run(host="0.0.0.0", port=5000, debug=True)

