from datetime import date, datetime, timezone
from typing import Optional, Union
import uuid
from .models import Booking, Homestay, PaketWisata, db

BLOCKING_STATUSES = ("Menunggu Konfirmasi", "Dikonfirmasi")


def generate_booking_code() -> str:
    today_str = datetime.now(timezone.utc).strftime("%Y%m%d")
    suffix = uuid.uuid4().hex[:6].upper()
    return f"RSV-{today_str}-{suffix}"


def is_homestay_available(
    homestay_id: int,
    tanggal_mulai: date,
    tanggal_selesai: date,
    exclude_booking_id: Optional[int] = None,
) -> bool:
    """
    Mengembalikan True jika tidak ada reservasi aktif/terkonfirmasi yang bentrok
    pada rentang [tanggal_mulai, tanggal_selesai).
    """
    query = Booking.query.filter(
        Booking.tipe_item == "homestay",
        Booking.homestay_id == homestay_id,
        Booking.status.in_(BLOCKING_STATUSES),
        Booking.tanggal_mulai < tanggal_selesai,
        Booking.tanggal_selesai > tanggal_mulai,
    )
    if exclude_booking_id is not None:
        query = query.filter(Booking.id != exclude_booking_id)

    return db.session.query(query.exists()).scalar() is False


def calculate_booking_total(
    tipe_item: str,
    item: Union[Homestay, PaketWisata],
    tanggal_mulai: date,
    tanggal_selesai: date,
    jumlah_orang: int,
) -> int:
    if tipe_item == "homestay":
        malam = max((tanggal_selesai - tanggal_mulai).days, 1)
        return int(malam * item.harga_per_malam)
    if tipe_item == "paket":
        return int(jumlah_orang * item.harga_per_orang)
    raise ValueError("Tipe item tidak valid.")