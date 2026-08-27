from flask import Blueprint,request,jsonify,abort
from werkzeug.security import generate_password_hash,check_password_hash
from database import veritabani_baglantisi
from flask_jwt_extended import create_access_token

auth_bp = Blueprint("auth", __name__ )

@auth_bp.route('/register', methods=['POST'])
def register():
      
      veri= request.get_json()

      kullanici_adi = veri["kullanici_adi"]
      sifre = veri["sifre"]
      rol=veri["rol"]

      conn=veritabani_baglantisi()

      kullanici = conn.execute(
            "SELECT id FROM Kullanicilar WHERE kullanici_adi = ?",
        (kullanici_adi,)
    ).fetchone()
            
      if kullanici:
            conn.close()
            abort(409,description="Bu kullanıcı zaten mevcut.")

      hashed_sifre=generate_password_hash(sifre)

      kullanici = conn.execute(
            " INSERT INTO Kullanicilar (kullanici_adi, sifre, rol) VALUES (?, ?, ?)",
            (kullanici_adi,hashed_sifre,rol)
      )

      conn.commit()
      conn.close()

      return jsonify({
        "mesaj": "Kullanıcı başarıyla oluşturuldu.",
        "kullanici_adi": kullanici_adi,
        "rol": rol
    }), 201 

@auth_bp.route('/login', methods=['POST'])
def login():

      veri= request.get_json()

      kullanici_adi = veri["kullanici_adi"]
      sifre = veri["sifre"]

      conn=veritabani_baglantisi()

      kullanici =conn.execute(
           " SELECT id, kullanici_adi, sifre, rol FROM Kullanicilar WHERE kullanici_adi = ?",
           (kullanici_adi,)
      ).fetchone()

      conn.close()

      if not kullanici:
            abort(404,description="Kullanıcı bulunamadı.")

      if not check_password_hash(kullanici["sifre"],sifre):
            abort(401,description="Girilen şifre yanlış")

      is_admin = kullanici["rol"] == "admin"
      access_token = create_access_token(
       identity=str(kullanici["id"]),additional_claims={"is_admin": is_admin}
    )


      return jsonify({
        "mesaj": "Giriş başarılı.",
        "kullanici_adi": kullanici["kullanici_adi"],
        "rol": kullanici["rol"],
        "access_token": access_token,
    }), 200
