from flask import Blueprint, jsonify,request,abort
from database import veritabani_baglantisi
from flask_jwt_extended import jwt_required
from decorators import admin_required

urunler_bp = Blueprint("urunler", __name__)

@urunler_bp.route("/urunler", methods=["GET"])
@jwt_required()
def urunleri_getir():

    conn = veritabani_baglantisi()

    urunler = conn.execute("""
        SELECT
            Urunler.id,
            Urunler.urun_adi,
            Urunler.kategori_id,
            Kategoriler.kategori_adi,
            Stoklar.adet
        FROM Urunler
        LEFT JOIN Stoklar
            ON Urunler.id = Stoklar.urun_id
        LEFT JOIN Kategoriler
            ON Urunler.kategori_id = Kategoriler.id
    """).fetchall()

    conn.close()

    return jsonify([
        {
            "id": urun["id"],
            "urun_adi": urun["urun_adi"],
            "kategori_id": urun["kategori_id"],
            "kategori_adi": urun["kategori_adi"],
            "adet": urun["adet"]
        }
        for urun in urunler
    ]), 200

@urunler_bp.route("/urunler", methods=["POST"])
@admin_required()
def urun_ekle():

    veri = request.get_json()

    urun_adi = veri["urun_adi"]
    adet = veri["adet"]
    kategori_id = veri["kategori_id"]

    conn = veritabani_baglantisi()

    # Ürün zaten var mı?
    urun = conn.execute(
        "SELECT id FROM Urunler WHERE urun_adi = ?",
        (urun_adi,)
    ).fetchone()

    if urun:
        conn.close()
        abort(409, description="Bu ürün zaten mevcut.")

    # Kategori gerçekten var mı?
    kategori = conn.execute(
        "SELECT id FROM Kategoriler WHERE id = ?",
        (kategori_id,)
    ).fetchone()

    if not kategori:
        conn.close()
        abort(404, description="Kategori bulunamadı.")

    # Ürünü ekle
    conn.execute(
        """
        INSERT INTO Urunler (urun_adi, kategori_id)
        VALUES (?, ?)
        """,
        (urun_adi, kategori_id)
    )

    # Eklenen ürünün id'sini al
    urun_id = conn.execute(
        "SELECT id FROM Urunler WHERE urun_adi = ?",
        (urun_adi,)
    ).fetchone()["id"]

    # Stok kaydı ekle
    conn.execute(
        "INSERT INTO Stoklar (urun_id, adet) VALUES (?, ?)",
        (urun_id, adet)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "mesaj": "Ürün eklendi.",
        "urun_adi": urun_adi,
        "adet": adet,
        "kategori_id": kategori_id
    }), 201

@urunler_bp.route("/urunler", methods=["PUT"])
@admin_required()
def urun_guncelle():
    
    veri = request.get_json()
    
    urun_adi = veri["urun_adi"]
    yeni_adet = veri["adet"]

    conn = veritabani_baglantisi()

    urun = conn.execute(
        "SELECT id FROM Urunler WHERE urun_adi = ?",
        (urun_adi,)
    ).fetchone()

    if not urun:
        conn.close()
        abort(404, description="Ürün bulunamadı.")

    conn.execute(
        "UPDATE Stoklar SET adet = ? WHERE urun_id = ?",
        (yeni_adet, urun["id"])
    )

    conn.commit()
    conn.close()

    return jsonify({
        "mesaj": "Ürün stoğu güncellendi.",
        "urun_adi": urun_adi,
        "adet": yeni_adet
    }), 200

@urunler_bp.route("/urunler/<urun_adi>", methods=["DELETE"])
@admin_required()
def urun_sil(urun_adi):

    conn = veritabani_baglantisi()

    #ürünün id si bulunur.
    urun = conn.execute(
        "SELECT id FROM Urunler WHERE urun_adi = ?",
        (urun_adi,)
    ).fetchone()

    #ürün yoksa burası çalışır.
    if not urun:
        conn.close()
        abort(404, description="Ürün bulunamadı.")

    #önce stok silinir.
    conn.execute(
        "DELETE FROM Stoklar WHERE urun_id = ?",
        (urun["id"],)
    )
    #sonra ürün silinir.
    conn.execute(
        "DELETE FROM Urunler WHERE id = ?",
        (urun["id"],)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "mesaj": "Ürün silindi.",
        "urun_adi": urun_adi
    }), 200

@urunler_bp.route("/urun/<urun_adi>", methods=["GET"])
@jwt_required()
def urun_goster(urun_adi):

    conn = veritabani_baglantisi()

    urun = conn.execute("""
        SELECT
            Urunler.id,
            Urunler.urun_adi,
            Stoklar.adet
        FROM Urunler
        LEFT JOIN Stoklar
        ON Urunler.id = Stoklar.urun_id
        WHERE Urunler.urun_adi = ?
    """, (urun_adi,)).fetchone()

    conn.close()

    if not urun:
        abort(404, description="Ürün bulunamadı.")

    return jsonify({
        "id": urun["id"],
        "urun_adi": urun["urun_adi"],
        "adet": urun["adet"]
    }), 200