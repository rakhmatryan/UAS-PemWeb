from werkzeug.security import generate_password_hash
from app import create_app
from app.models import Homestay, PaketWisata, User, db


def run_seed():
    app = create_app()
    with app.app_context():
        admin_email = "admin@desawisata.local"
        if not User.query.filter_by(email=admin_email).first():
            admin = User(
                nama="Admin Desa Wisata",
                email=admin_email,
                password_hash=generate_password_hash("Admin123!", method="pbkdf2:sha256"),
                no_telepon="081234567890",
                role="admin",
            )
            db.session.add(admin)

        user_email = "wisatawan@desawisata.local"
        if not User.query.filter_by(email=user_email).first():
            user = User(
                nama="Budi Santoso",
                email=user_email,
                password_hash=generate_password_hash("User123!", method="pbkdf2:sha256"),
                no_telepon="081298765432",
                role="user",
            )
            db.session.add(user)

        if Homestay.query.count() == 0:
            db.session.add_all([
                Homestay(
                    nama_homestay="Griya Asri Pereng",
                    deskripsi="Rumah singgah bernuansa pedesaan dengan halaman asri, 2 kamar tidur, dan sarapan lokal.",
                    kapasitas=4,
                    harga_per_malam=250000,
                    foto_url="/images/homestay-asri.jpg",
                    is_aktif=True,
                ),
                Homestay(
                    nama_homestay="Pondok Lembah Hijau",
                    deskripsi="Homestay dekat area persawahan dengan teras santai dan akses mudah ke jalur wisata desa.",
                    kapasitas=6,
                    harga_per_malam=350000,
                    foto_url="/images/homestay-lembah.jpg",
                    is_aktif=True,
                ),
            ])

        if PaketWisata.query.count() == 0:
            db.session.add_all([
                PaketWisata(
                    nama_paket="Jelajah Sawah & Kuliner Desa",
                    deskripsi="Jalan pagi menyusuri pematang sawah ditemani pemandu lokal, ditutup mencicipi kuliner tradisional.",
                    durasi_hari=1,
                    harga_per_orang=85000,
                    kuota_maksimal=15,
                    foto_url="/images/paket-jelajah.jpg",
                    is_aktif=True,
                ),
                PaketWisata(
                    nama_paket="Workshop Kerajinan & Edukasi Tani",
                    deskripsi="Belajar langsung proses pembuatan kerajinan lokal dan pengenalan budidaya tanaman desa.",
                    durasi_hari=1,
                    harga_per_orang=110000,
                    kuota_maksimal=12,
                    foto_url="/images/paket-edukasi.jpg",
                    is_aktif=True,
                ),
            ])

        db.session.commit()
        print("Seed data berhasil dijalankan.")


if __name__ == "__main__":
    run_seed()