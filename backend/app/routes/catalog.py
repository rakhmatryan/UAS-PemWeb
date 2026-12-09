from typing import Optional
from flask import Blueprint, jsonify
from ..models import Homestay, PaketWisata

catalog_bp = Blueprint("catalog", __name__, url_prefix="/api")


@catalog_bp.get("/homestays")
def list_homestays():
    items = Homestay.query.filter_by(is_aktif=True).order_by(Homestay.id.asc()).all()
    return jsonify({
        "status": "success",
        "message": "Daftar homestay berhasil dimuat.",
        "data": [item.to_dict() for item in items],
    }), 200


@catalog_bp.get("/homestays/<int:homestay_id>")
def get_homestay_detail(homestay_id: int):
    item: Optional[Homestay] = Homestay.query.filter_by(
        id=homestay_id, is_aktif=True
    ).first()
    if not item:
        return jsonify({
            "status": "error",
            "message": "Homestay tidak ditemukan.",
        }), 404
    return jsonify({
        "status": "success",
        "message": "Detail homestay berhasil dimuat.",
        "data": item.to_dict(),
    }), 200


@catalog_bp.get("/packages")
def list_packages():
    items = PaketWisata.query.filter_by(is_aktif=True).order_by(PaketWisata.id.asc()).all()
    return jsonify({
        "status": "success",
        "message": "Daftar paket wisata berhasil dimuat.",
        "data": [item.to_dict() for item in items],
    }), 200


@catalog_bp.get("/packages/<int:paket_id>")
def get_package_detail(paket_id: int):
    item: Optional[PaketWisata] = PaketWisata.query.filter_by(
        id=paket_id, is_aktif=True
    ).first()
    if not item:
        return jsonify({
            "status": "error",
            "message": "Paket wisata tidak ditemukan.",
        }), 404
    return jsonify({
        "status": "success",
        "message": "Detail paket wisata berhasil dimuat.",
        "data": item.to_dict(),
    }), 200