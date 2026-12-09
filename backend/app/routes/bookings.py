from datetime import date
from typing import Optional, Union
from flask import Blueprint, g, jsonify, request
from sqlalchemy.exc import SQLAlchemyError
from ..models import Booking, Homestay, PaketWisata, db
from ..utils import (
    calculate_booking_total,
    generate_booking_code,
    is_homestay_available,
)

bookings_bp = Blueprint("bookings", __name__, url_prefix="/api/bookings")


def _parse_iso_date(value: Optional[str]) -> Optional[date]:
    if not value or not isinstance(value, str):
        return None
    try:
        return date.fromisoformat(value.strip())
    except ValueError:
        return None


def _get_active_user_id() -> Optional[int]:
    current_user = getattr(g, "current_user", None)
    if current_user is not None:
        return getattr(current_user, "id", None)
    return None


@bookings_bp.post("")
def create_booking():
    payload = request.get_json(silent=True) or {}

    user_id = _get_active_user_id()
    if user_id is None:
        return jsonify({
            "status": "error",
            "message": "Silakan login terlebih dahulu untuk melakukan reservasi.",
        }), 401

    tipe_item = payload.get("tipe_item")
    tanggal_mulai = _parse_iso_date(payload.get("tanggal_mulai"))
    tanggal_selesai = _parse_iso_date(payload.get("tanggal_selesai"))

    try:
        jumlah_orang = int(payload.get("jumlah_orang", 0))
    except (TypeError, ValueError):
        jumlah_orang = 0

    if tipe_item not in ("homestay", "paket"):
        return jsonify({
            "status": "error",
            "message": "tipe_item harus 'homestay' atau 'paket'.",
        }), 400

    if not tanggal_mulai or not tanggal_selesai:
        return jsonify({
            "status": "error",
            "message": "Format tanggal_mulai dan tanggal_selesai harus YYYY-MM-DD.",
        }), 400

    if jumlah_orang <= 0:
        return jsonify({
            "status": "error",
            "message": "jumlah_orang harus lebih dari 0.",
        }), 400

    homestay_id: Optional[int] = None
    paket_id: Optional[int] = None
    item: Optional[Union[Homestay, PaketWisata]] = None

    if tipe_item == "homestay":
        if tanggal_selesai <= tanggal_mulai:
            return jsonify({
                "status": "error",
                "message": "Untuk homestay, tanggal_selesai (check-out) harus setelah tanggal_mulai (check-in).",
            }), 400

        try:
            homestay_id = int(payload.get("homestay_id"))
        except (TypeError, ValueError):
            return jsonify({
                "status": "error",
                "message": "homestay_id wajib diisi.",
            }), 400

        homestay_item = Homestay.query.filter_by(id=homestay_id, is_aktif=True).first()
        if not homestay_item:
            return jsonify({
                "status": "error",
                "message": "Homestay tidak tersedia.",
            }), 404

        if jumlah_orang > homestay_item.kapasitas:
            return jsonify({
                "status": "error",
                "message": f"Jumlah tamu melebihi kapasitas homestay (maksimal {homestay_item.kapasitas} orang).",
            }), 400

        if not is_homestay_available(homestay_id, tanggal_mulai, tanggal_selesai):
            return jsonify({
                "status": "error",
                "message": "Homestay sudah dipesan pada rentang tanggal tersebut. Silakan pilih tanggal lain.",
            }), 409

        item = homestay_item

    else:  # tipe_item == "paket"
        if tanggal_selesai < tanggal_mulai:
            return jsonify({
                "status": "error",
                "message": "tanggal_selesai tidak boleh lebih awal dari tanggal_mulai.",
            }), 400

        try:
            paket_id = int(payload.get("paket_id"))
        except (TypeError, ValueError):
            return jsonify({
                "status": "error",
                "message": "paket_id wajib diisi.",
            }), 400

        paket_item = PaketWisata.query.filter_by(id=paket_id, is_aktif=True).first()
        if not paket_item:
            return jsonify({
                "status": "error",
                "message": "Paket wisata tidak tersedia.",
            }), 404

        if jumlah_orang > paket_item.kuota_maksimal:
            return jsonify({
                "status": "error",
                "message": f"Jumlah peserta melebihi kuota paket (maksimal {paket_item.kuota_maksimal} orang).",
            }), 400

        item = paket_item

    total_harga = calculate_booking_total(
        tipe_item=tipe_item,
        item=item,
        tanggal_mulai=tanggal_mulai,
        tanggal_selesai=tanggal_selesai,
        jumlah_orang=jumlah_orang,
    )

    booking = Booking(
        kode_booking=generate_booking_code(),
        user_id=user_id,
        tipe_item=tipe_item,
        homestay_id=homestay_id,
        paket_id=paket_id,
        tanggal_mulai=tanggal_mulai,
        tanggal_selesai=tanggal_selesai,
        jumlah_orang=jumlah_orang,
        total_harga=total_harga,
        status="Menunggu Konfirmasi",
    )

    try:
        db.session.add(booking)
        db.session.commit()
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({
            "status": "error",
            "message": "Gagal menyimpan reservasi ke database.",
        }), 500

    return jsonify({
        "status": "success",
        "message": "Reservasi berhasil dibuat dan menunggu konfirmasi admin.",
        "data": booking.to_dict(),
    }), 201


@bookings_bp.get("/my")
def my_bookings():
    user_id = _get_active_user_id()
    if user_id is None:
        return jsonify({
            "status": "error",
            "message": "Silakan login terlebih dahulu.",
        }), 401

    bookings = (
        Booking.query.filter_by(user_id=user_id)
        .order_by(Booking.created_at.desc())
        .all()
    )
    return jsonify({
        "status": "success",
        "message": "Riwayat reservasi berhasil dimuat.",
        "data": [b.to_dict() for b in bookings],
    }), 200