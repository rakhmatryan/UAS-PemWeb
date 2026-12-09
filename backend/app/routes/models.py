from datetime import datetime, timezone
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import CheckConstraint

db = SQLAlchemy()

ALLOWED_ROLES = ("user", "admin")
ALLOWED_ITEM_TYPES = ("homestay", "paket")
ALLOWED_BOOKING_STATUSES = (
    "Menunggu Konfirmasi",
    "Dikonfirmasi",
    "Ditolak",
    "Selesai",
)


def utc_now():
    return datetime.now(timezone.utc)


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    nama = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    no_telepon = db.Column(db.String(30), nullable=True)
    role = db.Column(db.String(20), nullable=False, default="user")
    created_at = db.Column(db.DateTime(timezone=True), default=utc_now, nullable=False)

    bookings = db.relationship(
        "Booking",
        back_populates="user",
        lazy=True,
        cascade="all, delete-orphan",
    )

    __table_args__ = (
        CheckConstraint(f"role IN {ALLOWED_ROLES}", name="ck_users_role"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "nama": self.nama,
            "email": self.email,
            "no_telepon": self.no_telepon,
            "role": self.role,
        }


class Homestay(db.Model):
    __tablename__ = "homestays"

    id = db.Column(db.Integer, primary_key=True)
    nama_homestay = db.Column(db.String(150), nullable=False)
    deskripsi = db.Column(db.Text, nullable=False)
    kapasitas = db.Column(db.Integer, nullable=False)
    harga_per_malam = db.Column(db.Integer, nullable=False)
    foto_url = db.Column(db.String(500), nullable=True)
    is_aktif = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = db.Column(
        db.DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    bookings = db.relationship("Booking", back_populates="homestay", lazy=True)

    __table_args__ = (
        CheckConstraint("kapasitas > 0", name="ck_homestays_kapasitas_positif"),
        CheckConstraint("harga_per_malam >= 0", name="ck_homestays_harga_nonnegatif"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "tipe_item": "homestay",
            "nama_homestay": self.nama_homestay,
            "deskripsi": self.deskripsi,
            "kapasitas": self.kapasitas,
            "harga_per_malam": self.harga_per_malam,
            "foto_url": self.foto_url,
            "is_aktif": self.is_aktif,
        }


class PaketWisata(db.Model):
    __tablename__ = "paket_wisata"

    id = db.Column(db.Integer, primary_key=True)
    nama_paket = db.Column(db.String(150), nullable=False)
    deskripsi = db.Column(db.Text, nullable=False)
    durasi_hari = db.Column(db.Integer, nullable=False, default=1)
    harga_per_orang = db.Column(db.Integer, nullable=False)
    kuota_maksimal = db.Column(db.Integer, nullable=False, default=10)
    foto_url = db.Column(db.String(500), nullable=True)
    is_aktif = db.Column(db.Boolean, default=True, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = db.Column(
        db.DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    bookings = db.relationship("Booking", back_populates="paket", lazy=True)

    __table_args__ = (
        CheckConstraint("durasi_hari > 0", name="ck_paket_durasi_positif"),
        CheckConstraint("harga_per_orang >= 0", name="ck_paket_harga_nonnegatif"),
        CheckConstraint("kuota_maksimal > 0", name="ck_paket_kuota_positif"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "tipe_item": "paket",
            "nama_paket": self.nama_paket,
            "deskripsi": self.deskripsi,
            "durasi_hari": self.durasi_hari,
            "harga_per_orang": self.harga_per_orang,
            "kuota_maksimal": self.kuota_maksimal,
            "foto_url": self.foto_url,
            "is_aktif": self.is_aktif,
        }


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)
    kode_booking = db.Column(db.String(40), unique=True, nullable=False, index=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    tipe_item = db.Column(db.String(20), nullable=False)
    homestay_id = db.Column(db.Integer, db.ForeignKey("homestays.id"), nullable=True)
    paket_id = db.Column(db.Integer, db.ForeignKey("paket_wisata.id"), nullable=True)
    tanggal_mulai = db.Column(db.Date, nullable=False)
    tanggal_selesai = db.Column(db.Date, nullable=False)
    jumlah_orang = db.Column(db.Integer, nullable=False)
    total_harga = db.Column(db.Integer, nullable=False)
    status = db.Column(
        db.String(30), nullable=False, default="Menunggu Konfirmasi"
    )
    catatan_admin = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = db.Column(
        db.DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False
    )

    user = db.relationship("User", back_populates="bookings")
    homestay = db.relationship("Homestay", back_populates="bookings")
    paket = db.relationship("PaketWisata", back_populates="bookings")

    __table_args__ = (
        CheckConstraint(f"tipe_item IN {ALLOWED_ITEM_TYPES}", name="ck_bookings_tipe_item"),
        CheckConstraint(
            f"status IN {ALLOWED_BOOKING_STATUSES}", name="ck_bookings_status"
        ),
        CheckConstraint(
            "tanggal_selesai >= tanggal_mulai", name="ck_bookings_rentang_tanggal"
        ),
        CheckConstraint("jumlah_orang > 0", name="ck_bookings_jumlah_orang_positif"),
        CheckConstraint("total_harga >= 0", name="ck_bookings_total_harga_nonnegatif"),
        CheckConstraint(
            "(tipe_item = 'homestay' AND homestay_id IS NOT NULL AND paket_id IS NULL) "
            "OR (tipe_item = 'paket' AND paket_id IS NOT NULL AND homestay_id IS NULL)",
            name="ck_bookings_referensi_item_valid",
        ),
    )

    def to_dict(self):
        nama_item = (
            self.homestay.nama_homestay
            if self.tipe_item == "homestay" and self.homestay
            else self.paket.nama_paket
            if self.tipe_item == "paket" and self.paket
            else None
        )
        return {
            "id": self.id,
            "kode_booking": self.kode_booking,
            "user_id": self.user_id,
            "nama_pemesan": self.user.nama if self.user else None,
            "tipe_item": self.tipe_item,
            "homestay_id": self.homestay_id,
            "paket_id": self.paket_id,
            "nama_item": nama_item,
            "tanggal_mulai": self.tanggal_mulai.isoformat(),
            "tanggal_selesai": self.tanggal_selesai.isoformat(),
            "jumlah_orang": self.jumlah_orang,
            "total_harga": self.total_harga,
            "status": self.status,
            "catatan_admin": self.catatan_admin,
        }