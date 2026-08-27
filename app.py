from flask import Flask,jsonify
from flask_cors import CORS
from routes.urunler import urunler_bp
from routes.auth import auth_bp
from routes.kategoriler import kategoriler_bp
from database import veritabani_baglantisi
from flask_jwt_extended import JWTManager
from datetime import timedelta


# Flask uygulamasını oluşturur.
app = Flask(__name__)

CORS(app)

app.config["JWT_SECRET_KEY"] = "gizli-key"
app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(minutes=5)

jwt = JWTManager(app)

#urunler.py içindeki routeları kullanmayı sağlar.
app.register_blueprint(urunler_bp)

app.register_blueprint(auth_bp)

app.register_blueprint(kategoriler_bp)

#ana sayfa fonksiyonu
@app.route("/")
def ana_sayfa():
    return "<h1>Stok Takip Sistemine Hoş Geldiniz!</h1>"

@app.route("/stok")
def stok():
    return '<h1>Stok Takip Sistemi</h1>'

@app.route("/help", methods=["GET"])
def help():
    return jsonify({
        "status":"Program çalışıyor.",
        "endpoints":{
            "GET /urunler": "Tüm ürünleri listeler",
            "POST /urunler": "Yeni ürün ekler",
            "PUT /urunler": "Ürün adedini günceller",
            "DELETE /urunler/<urun_adi>": "Ürünü siler",
            "GET /urun/<urun_adi>":"Belirli bir ürünü gösterir"

        }}
    ),200 

# debug =True hata ayıklamayı kolaylaştırır, hata varsa terminalde gösterir.
if __name__ == "__main__":
    app.run(debug=True,port=5000)

