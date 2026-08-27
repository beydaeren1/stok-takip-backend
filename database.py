import sqlite3
import os
from flask import abort

DATABASE = "/Users/beydaeren/Desktop/dosya.sqlite"

def veritabani_baglantisi():

    if not os.path.exists(DATABASE):
        abort(500, description="Veritabanı bulunamadı.")

    try:
        conn = sqlite3.connect(DATABASE,timeout=10)

        #Row sonucu sütun şeklinde getirdiği için eşleştirmeyi kolaylaştırır.(urun["id"] ...)
        conn.row_factory = sqlite3.Row

        #LIMIT 1 tablonun var olup olmadığını kontrol etmek için tablodan 1 tane kayıt getirmeyi sağlayan sınır.
        conn.execute("SELECT * FROM Urunler LIMIT 1")
        conn.execute("SELECT * FROM Stoklar LIMIT 1")
        conn.execute("SELECT * FROM Loglar LIMIT 1")
        conn.execute("SELECT * FROM Kullanicilar LIMIT 1")


        #Tabloların var olup olmadığını kontrol ettikten sonra bağlantıya geri döner.  
        return conn


    except sqlite3.Error as e:
     print("DATABASE HATASI:", e)
     abort(500, description="Veritabanı tablolarına ulaşılamadı.")