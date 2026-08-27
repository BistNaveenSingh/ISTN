"""
WhatsApp Business Cloud API Integration for ISTN.

Sends confirmation and status notifications to users via the Meta WhatsApp
Cloud API.  Every public helper is fire-and-forget: a failed API call is
logged but never bubbles up to the caller, so the core booking / shipment
flow is never disrupted.
"""

import os
import logging
import httpx
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("istn.whatsapp")

# ── Configuration ────────────────────────────────────────────────────────────
WHATSAPP_API_TOKEN = os.getenv("WHATSAPP_API_TOKEN", "")
WHATSAPP_PHONE_NUMBER_ID = os.getenv("WHATSAPP_PHONE_NUMBER_ID", "")
WHATSAPP_API_URL = (
    f"https://graph.facebook.com/v21.0/{WHATSAPP_PHONE_NUMBER_ID}/messages"
)


# ── Low-level sender ────────────────────────────────────────────────────────

def _normalize_phone(phone: str) -> str:
    """
    Ensure the phone string is in E.164 format (digits only, with country
    code).  Indian numbers without a country code get '91' prepended.
    """
    digits = "".join(ch for ch in phone if ch.isdigit())
    if digits.startswith("0"):
        digits = digits[1:]          # drop leading trunk prefix
    if len(digits) == 10:
        digits = "91" + digits       # assume Indian number
    return digits


def send_whatsapp_message(phone: str, message: str) -> bool:
    """
    Send a plain-text WhatsApp message via the Meta Cloud API.
    Also prints a formatted notification preview in the server console for monitoring.

    Returns True on success, False on any failure.
    """
    recipient = _normalize_phone(phone) if phone else "UNKNOWN"

    try:
        print("\n" + "=" * 60)
        print(f"[WHATSAPP DISPATCH] -> To: +{recipient}")
        print("-" * 60)
        safe_msg = message.encode("ascii", errors="replace").decode("ascii")
        print(safe_msg)
        print("=" * 60)
    except Exception:
        pass

    if not WHATSAPP_API_TOKEN or not WHATSAPP_PHONE_NUMBER_ID:
        logger.warning("WhatsApp credentials not configured – skipping API dispatch")
        return False

    if not phone:
        logger.warning("No phone number provided – skipping WhatsApp message")
        return False

    headers = {
        "Authorization": f"Bearer {WHATSAPP_API_TOKEN}",
        "Content-Type": "application/json",
    }

    payload = {
        "messaging_product": "whatsapp",
        "to": recipient,
        "type": "text",
        "text": {"body": message},
    }

    try:
        with httpx.Client(timeout=10.0) as client:
            response = client.post(WHATSAPP_API_URL, json=payload, headers=headers)

        if response.status_code in (200, 201):
            logger.info("WhatsApp message sent to %s", recipient)
            return True
        else:
            logger.error("WhatsApp API returned %s: %s", response.status_code, response.text)
            return False

    except Exception as exc:
        logger.error("WhatsApp API call failed: %s", exc)
        return False


# ── High-level notification helpers ──────────────────────────────────────────

def notify_shipment_created(shipment, user) -> None:
    """
    Notify the shipper that their shipment has been posted successfully.
    """
    if not user.phone:
        logger.info(
            "User %s has no phone – skipping shipment-created notification",
            user.id,
        )
        return

    message = (
        f"🚛 *ISTN – Shipment Posted!*\n"
        f"\n"
        f"Hi {user.name},\n"
        f"Your shipment has been posted successfully.\n"
        f"\n"
        f"📦 *Shipment #{shipment.id}*\n"
        f"• Cargo: {shipment.cargo_type}\n"
        f"• Weight: {shipment.weight} tons\n"
        f"• Route: {shipment.origin} → {shipment.destination}\n"
        f"• Preferred Date: {shipment.preferred_date}\n"
        f"• Pickup Window: {shipment.pickup_window or 'Flexible'}\n"
        f"\n"
        f"We'll notify you when a transporter is matched.\n"
        f"Thank you for using India Shared Transport Network! 🇮🇳"
    )

    send_whatsapp_message(user.phone, message)


def notify_booking_created(booking, shipment, truck, shipper, transporter) -> None:
    """
    Notify both the shipper and the transporter when a new booking is created.
    """
    price_display = f"₹{booking.price:,.0f}" if booking.price else "TBD"

    # ── Message to the shipper ───────────────────────────────────────────
    if shipper.phone:
        shipper_msg = (
            f"📋 *ISTN – New Booking Request!*\n"
            f"\n"
            f"Hi {shipper.name},\n"
            f"A booking has been created for your shipment.\n"
            f"\n"
            f"📦 *Shipment #{shipment.id}*\n"
            f"• Cargo: {shipment.cargo_type} ({shipment.weight} tons)\n"
            f"• Route: {shipment.origin} → {shipment.destination}\n"
            f"\n"
            f"🚚 *Truck: {truck.truck_number}*\n"
            f"• Transporter: {transporter.name}"
            + (f" ({transporter.company})" if transporter.company else "")
            + f"\n"
            f"• Capacity: {truck.capacity} tons\n"
            f"\n"
            f"💰 Estimated Price: {price_display}\n"
            f"📌 Booking #{booking.id} – Status: Requested\n"
            f"\n"
            f"You'll be notified when the transporter confirms."
        )
        send_whatsapp_message(shipper.phone, shipper_msg)
    else:
        logger.info("Shipper %s has no phone – skipping booking notification", shipper.id)

    # ── Message to the transporter ───────────────────────────────────────
    if transporter.phone:
        transporter_msg = (
            f"📋 *ISTN – New Booking Request!*\n"
            f"\n"
            f"Hi {transporter.name},\n"
            f"A booking request has been made for your truck.\n"
            f"\n"
            f"🚚 *Truck: {truck.truck_number}*\n"
            f"• Route: {truck.route_origin} → {truck.route_destination}\n"
            f"\n"
            f"📦 *Shipment #{shipment.id}*\n"
            f"• Cargo: {shipment.cargo_type} ({shipment.weight} tons)\n"
            f"• Shipper: {shipper.name}"
            + (f" ({shipper.company})" if shipper.company else "")
            + f"\n"
            f"\n"
            f"💰 Estimated Price: {price_display}\n"
            f"📌 Booking #{booking.id} – Status: Requested\n"
            f"\n"
            f"Please confirm or decline this booking in your dashboard."
        )
        send_whatsapp_message(transporter.phone, transporter_msg)
    else:
        logger.info("Transporter %s has no phone – skipping booking notification", transporter.id)


def notify_booking_status_update(
    booking, shipment, truck, shipper, transporter, new_status: str
) -> None:
    """
    Notify the shipper (and transporter for key milestones) when a booking's
    status changes.
    """
    status_emoji = {
        "confirmed": "✅",
        "picked_up": "📤",
        "in_transit": "🚛",
        "delivered": "🎉",
        "cancelled": "❌",
    }

    status_label = {
        "confirmed": "Confirmed",
        "picked_up": "Picked Up",
        "in_transit": "In Transit",
        "delivered": "Delivered",
        "cancelled": "Cancelled",
    }

    emoji = status_emoji.get(new_status, "🔔")
    label = status_label.get(new_status, new_status.replace("_", " ").title())

    # ── Notify the shipper ───────────────────────────────────────────────
    if shipper.phone:
        shipper_msg = (
            f"{emoji} *ISTN – Booking Update*\n"
            f"\n"
            f"Hi {shipper.name},\n"
            f"Your booking status has been updated.\n"
            f"\n"
            f"📌 *Booking #{booking.id}*\n"
            f"• Shipment: {shipment.cargo_type} ({shipment.weight} tons)\n"
            f"• Route: {shipment.origin} → {shipment.destination}\n"
            f"• Truck: {truck.truck_number}\n"
            f"\n"
            f"📊 New Status: *{label}*\n"
        )

        # Add tracking info when the cargo is on the move
        if new_status in ("picked_up", "in_transit") and booking.tracking_token:
            shipper_msg += (
                f"\n"
                f"🔗 Track your shipment live:\n"
                f"Use tracking token: {booking.tracking_token}\n"
            )

        if new_status == "delivered":
            shipper_msg += (
                f"\n"
                f"Your cargo has been delivered successfully! 🎉\n"
                f"Thank you for using ISTN."
            )

        send_whatsapp_message(shipper.phone, shipper_msg)
    else:
        logger.info("Shipper %s has no phone – skipping status notification", shipper.id)

    # ── Also notify the transporter for key milestones ───────────────────
    if new_status in ("confirmed", "cancelled") and transporter.phone:
        transporter_msg = (
            f"{emoji} *ISTN – Booking #{booking.id} {label}*\n"
            f"\n"
            f"Hi {transporter.name},\n"
            f"Booking #{booking.id} for truck {truck.truck_number} "
            f"has been *{label.lower()}*.\n"
            f"\n"
            f"📦 Shipment: {shipment.cargo_type} ({shipment.weight} tons)\n"
            f"📍 Route: {shipment.origin} → {shipment.destination}\n"
        )
        send_whatsapp_message(transporter.phone, transporter_msg)
