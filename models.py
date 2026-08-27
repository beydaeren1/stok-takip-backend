from sqlalchemy import create_engine, String,ForeignKey
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column,sessionmaker,relationship

#veritabanına bağlanma
engine = create_engine(
    "sqlite:////Users/beydaeren/Desktop/dosya.sqlite",
    #çalışan sql sorgularını terminalde gösterir.
    echo=True,
    connect_args={"timeout": 10}
)

#temel sınıf
class Base(DeclarativeBase):
    pass


class Kategori(Base):
    __tablename__ = "Kategoriler"

# id INTEGER PRIMARY KEY
    id: Mapped[int] = mapped_column(
        primary_key=True
    )

    kategori_adi: Mapped[str] = mapped_column(
        String(100),#en fazla 100 karakter
        nullable=False,#boş bırakılamaz
        unique=True
    )
    urunler: Mapped[list["Urun"]] = relationship(
        back_populates="kategori"
    )

class Urun(Base):
    __tablename__ = "Urunler"

    id: Mapped[int] = mapped_column(primary_key=True)

    urun_adi: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    kategori_id: Mapped[int | None] = mapped_column(
    ForeignKey("Kategoriler.id"),
    nullable=True
)

    kategori: Mapped["Kategori"] = relationship(
        back_populates="urunler"
    )

print("PRIMARY KEY:", Kategori.__table__.primary_key)

Session = sessionmaker(bind=engine)

#tabloları veritabanında oluşturur.
Base.metadata.create_all(engine)










