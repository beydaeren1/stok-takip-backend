from flask import Blueprint, request, jsonify, abort
from sqlalchemy import select

from models import Kategori, Session


kategoriler_bp = Blueprint("kategoriler", __name__)

#ürün görüntüleme
@kategoriler_bp.route("/kategoriler", methods=["GET"])
def kategorileri_getir():

    #orm nin veritabanıyla konuşması için session gerekiyor.
    session = Session()

    try:
        kategoriler = session.scalars(
            select(Kategori)
        ).all()

        return jsonify([
            {
                "id": kategori.id,
                "kategori_adi": kategori.kategori_adi
            }
            for kategori in kategoriler
        ]), 200

    finally:
        session.close()

#ürün ekleme
@kategoriler_bp.route("/kategoriler", methods=["POST"])
def kategori_ekle():

    veri = request.get_json()

    kategori_adi = veri["kategori_adi"]

    session = Session()

    try:
        mevcut = session.scalar(
            select(Kategori).where(
                Kategori.kategori_adi == kategori_adi
            )
        )

        if mevcut:
            abort(409, description="Bu kategori zaten mevcut.")

        kategori = Kategori(
            kategori_adi=kategori_adi
        )

        session.add(kategori)
        session.commit()

        return jsonify({
            "mesaj": "Kategori eklendi.",
            "id": kategori.id,
            "kategori_adi": kategori.kategori_adi
        }), 201

    finally:
        session.close()

#veri güncelleme
@kategoriler_bp.route("/kategoriler/<int:id>", methods=["PUT"])
def kategori_guncelle(id):

    veri = request.get_json()
    yeni_isim = veri["kategori_adi"]

    session = Session()

    try:
        kategori = session.get(Kategori, id)

        if not kategori:
            abort(404, description="Kategori bulunamadı.")

        mevcut = session.scalar(
            select(Kategori).where(
                Kategori.kategori_adi == yeni_isim,
                Kategori.id != id
            )
        )

        if mevcut:
            abort(409, description="Bu kategori adı zaten mevcut.")

        kategori.kategori_adi = yeni_isim

        session.commit()

        return jsonify({
            "mesaj": "Kategori güncellendi.",
            "id": kategori.id,
            "kategori_adi": kategori.kategori_adi
        }), 200

    finally:
        session.close()

#silme işlemi 
@kategoriler_bp.route("/kategoriler/<int:id>", methods=["DELETE"])
def kategori_sil(id):

    session = Session()

    try:
        kategori = session.get(Kategori, id)

        if not kategori:
            abort(404, description="Kategori bulunamadı.")

        session.delete(kategori)
        session.commit()

        return jsonify({
            "mesaj": "Kategori silindi.",
            "id": id
        }), 200

    finally:
        session.close()

