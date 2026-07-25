"""
Default seed data.
"""

# --------------------------------------------------
# Categories
# --------------------------------------------------

CATEGORIES = [
    ("Booking",),
    ("Cancellation",),
    ("Refund",),
    ("Reschedule",),
    ("Payment",),
    ("General",),
]

# --------------------------------------------------
# Remarks
# --------------------------------------------------

REMARKS = [
    # ---------------- Booking ----------------
    (
        1,
        "Booking Confirmed",
        "Dear Customer,\n\nYour booking has been confirmed successfully.\n\nThank you for choosing Travelogy.",
    ),
    (
        1,
        "Booking Pending",
        "Dear Customer,\n\nYour booking is currently under processing.\n\nWe will update you shortly.",
    ),
    (
        1,
        "Booking Failed",
        "Dear Customer,\n\nUnfortunately your booking could not be completed.\n\nKindly try again or contact support.",
    ),
    # ---------------- Cancellation ----------------
    (
        2,
        "Cancellation Request Received",
        "Dear Customer,\n\nYour cancellation request has been received.\n\nOur team is processing it.",
    ),
    (
        2,
        "Cancellation Successful",
        "Dear Customer,\n\nYour booking has been cancelled successfully.",
    ),
    (
        2,
        "Cancellation Not Allowed",
        "Dear Customer,\n\nUnfortunately this booking is no longer eligible for cancellation.",
    ),
    # ---------------- Refund ----------------
    (
        3,
        "Refund Processing",
        "Dear Customer,\n\nYour refund is currently under processing.\n\nPlease allow 5-7 working days.",
    ),
    (
        3,
        "Refund Completed",
        "Dear Customer,\n\nYour refund has been successfully processed.",
    ),
    (
        3,
        "Refund Delayed",
        "Dear Customer,\n\nWe sincerely apologise.\n\nYour refund is taking longer than expected.",
    ),
    # ---------------- Reschedule ----------------
    (
        4,
        "Reschedule Request",
        "Dear Customer,\n\nYour reschedule request has been received.",
    ),
    (
        4,
        "Reschedule Successful",
        "Dear Customer,\n\nYour journey has been successfully rescheduled.",
    ),
    (
        4,
        "Reschedule Not Available",
        "Dear Customer,\n\nUnfortunately rescheduling is unavailable for this booking.",
    ),
    # ---------------- Payment ----------------
    (
        5,
        "Payment Received",
        "Dear Customer,\n\nWe have successfully received your payment.",
    ),
    (
        5,
        "Payment Pending",
        "Dear Customer,\n\nWe are waiting for payment confirmation.",
    ),
    (
        5,
        "Payment Failed",
        "Dear Customer,\n\nUnfortunately the payment could not be processed.",
    ),
    # ---------------- General ----------------
    (6, "Greeting", "Hello!\n\nThank you for contacting Travelogy Support."),
    (6, "Thank You", "Thank you for contacting Travelogy.\n\nHave a wonderful day!"),
    (
        6,
        "Escalated",
        "Dear Customer,\n\nYour concern has been escalated to the concerned department.",
    ),
]
