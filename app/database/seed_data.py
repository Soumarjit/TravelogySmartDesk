"""
Travelogy SmartDesk
app/database/seed_data.py

NOTE:
This is Part 1 of the production seed data.
It contains:
- Categories
- Booking
- Cancellation

The remaining categories (Refund, Flight Status, Web Check-in,
Name Correction, Gender Correction, Series, Retention, SSR)
should be appended in the next parts without modifying the text below.
"""

CATEGORIES = [
    "Booking",
    "Cancellation",
    "Refund",
    "Flight Status",
    "Web Check-in",
    "Name Correction",
    "Gender Correction",
    "Series",
    "Retention",
    "SSR",
]

REMARKS = [
    # -------------------------
    # BOOKING
    # -------------------------
    {
        "category": "Booking",
        "title": "International Booking",
        "content": "ISSUE: BOOKING STATUS // RES: INFORMED 2-8 HOURS FOR CONFIRMATION",
        "keywords": "booking,international,status,confirmation",
    },
    {
        "category": "Booking",
        "title": "Domestic Booking",
        "content": "ISSUE: BOOKING STATUS // RES: INFORMED 45-60 MINUTES FOR CONFIRMATION",
        "keywords": "booking,domestic,status,confirmation",
    },
    {
        "category": "Booking",
        "title": "Booking Confirmation Pending",
        "content": "ISSUE: BOOKING IS UNDER PROCESS // RES: INFORMED PAX TO WAIT TILL THE EXPECTED CONFIRMATION TIME.",
        "keywords": "booking,pending,under process,confirmation",
    },
    {
        "category": "Booking",
        "title": "Payment Successful, Booking Pending",
        "content": "ISSUE: PAYMENT SUCCESSFUL BUT BOOKING NOT CONFIRMED // RES: INFORMED PAX THAT THE BOOKING IS UNDER PROCESS AND THE TEAM IS WORKING ON IT.",
        "keywords": "payment successful,booking pending,not confirmed",
    },
    # -------------------------
    # CANCELLATION
    # -------------------------
    {
        "category": "Cancellation",
        "title": "Airline Cancellation",
        "content": "FLIGHT XXLD BY THE AIRLINE // PLEASE CHECK AND PROCESS",
        "keywords": "airline,cancelled,xxld",
    },
    {
        "category": "Cancellation",
        "title": "Airline Cancellation - Refund",
        "content": "ISSUE: FLIGHT XXLD BY THE AIRLINE // RES: INFORMED PAX TO COLLECT THE XXLD SPLIT PNR AND FULL REFUND ACKNOWLEDGEMENT",
        "keywords": "refund,airline cancellation,split pnr",
    },
    {
        "category": "Cancellation",
        "title": "Voluntary Cancellation",
        "content": "VOLUNTARY CANCELLATION // CHARGES INFORMED // PLEASE CHECK AND PROCESS",
        "keywords": "voluntary,cancellation,charges",
    },
    {
        "category": "Cancellation",
        "title": "IROP Cancellation",
        "content": "CANCELLATION UNDER IROP // PLEASE CHECK AND PROCESS",
        "keywords": "irop,cancellation",
    },
    {
        "category": "Cancellation",
        "title": "Cancellation Request Received",
        "content": "ISSUE: PAX REQUESTED CANCELLATION // RES: INFORMED PAX THAT THE REQUEST HAS BEEN FORWARDED FOR PROCESSING.",
        "keywords": "request,cancellation,pax",
    },
    # -------------------------
    # REFUND
    # -------------------------
    {
        "category": "Refund",
        "title": "Refund Status",
        "content": "ISSUE: REFUND STATUS // RES: NO UPDATE FROM THE AIRLINE PLEASE WAIT FOR AN UPDATE FROM THE AIRLINE",
        "keywords": "refund,status,airline,update",
    },
    {
        "category": "Refund",
        "title": "Refund Initiated",
        "content": "ISSUE: REFUND STATUS // RES: INFORMED PAX THAT THE REFUND HAS BEEN INITIATED.",
        "keywords": "refund,initiated,processed",
    },
    {
        "category": "Refund",
        "title": "Refund Completed",
        "content": "ISSUE: REFUND STATUS // RES: INFORMED PAX THAT THE REFUND HAS BEEN PROCESSED SUCCESSFULLY.",
        "keywords": "refund,completed,processed",
    },
    {
        "category": "Refund",
        "title": "Refund Under Process",
        "content": "ISSUE: REFUND STATUS // RES: INFORMED PAX THAT THE REFUND REQUEST IS UNDER PROCESS.",
        "keywords": "refund,under process,pending",
    },
    # -------------------------
    # FLIGHT STATUS
    # -------------------------
    {
        "category": "Flight Status",
        "title": "Terminal Information",
        "content": "ISSUE: TERMINAL CHECK // RES: INFORMED PAX TERMINAL NUMBER IS _",
        "keywords": "terminal,terminal check,airport",
    },
    {
        "category": "Flight Status",
        "title": "Flight On Time",
        "content": "ISSUE: FLIGHT STATUS // RES: INFORMED PAX FLIGHT IS ON TIME",
        "keywords": "flight,on time,status",
    },
    {
        "category": "Flight Status",
        "title": "Flight Delayed (IROP)",
        "content": "ISSUE: FLIGHT IS IROP MORE THAN _ HOURS // RES: INFORMED PAX TO COLLECT THE XXLD SPLIT PNR AND FULL REFUND ACKNOWLEDGEMENT",
        "keywords": "flight delayed,irop,refund,split pnr",
    },
    {
        "category": "Flight Status",
        "title": "Flight Rescheduled",
        "content": "ISSUE: FLIGHT RESCHEDULED // RES: INFORMED PAX ABOUT THE UPDATED FLIGHT SCHEDULE.",
        "keywords": "flight,rescheduled,schedule",
    },
    # -------------------------
    # WEB CHECK-IN
    # -------------------------
    {
        "category": "Web Check-in",
        "title": "Web Check-in Guidance",
        "content": "ISSUE: WEB CHECKIN // RES: STEPS GUIDED FOR WEB CHECKIN",
        "keywords": "web checkin,checkin,guidance",
    },
    {
        "category": "Web Check-in",
        "title": "Name Not Updated",
        "content": "ISSUE: WEB CHECKIN // RES: INFORMED PAX NAMES ARE NOT UPDATED AND ADVISED TO DO THE CHECKIN ONE DAY PRIOR TO THE DEPARTURE AFTER 9 PM",
        "keywords": "web checkin,name not updated",
    },
    {
        "category": "Web Check-in",
        "title": "Airline Portal Issue",
        "content": "ISSUE: WEB CHECKIN // RES: AS THERE IS A PROBLEM WITH THE AIRLINE PORTAL, PAX IS ADVISED TO DO COUNTER CHECKIN",
        "keywords": "web checkin,airline portal,counter checkin",
    },
    {
        "category": "Web Check-in",
        "title": "Check-in Successfully Completed",
        "content": "ISSUE: WEB CHECKIN // RES: INFORMED PAX THAT WEB CHECK-IN HAS BEEN COMPLETED SUCCESSFULLY.",
        "keywords": "web checkin,completed,successful",
    },
    # -------------------------
    # NAME CORRECTION
    # -------------------------
    {
        "category": "Name Correction",
        "title": "Request Submitted",
        "content": "ISSUE: NAME CORRECTION // RES: STEPS GUIDED FOR NAME CORRECTION // INFORMED PAX TO WAIT FOR 48 HOURS FOR AN UPDATE",
        "keywords": "name correction,request submitted,48 hours",
    },
    {
        "category": "Name Correction",
        "title": "Request Rejected",
        "content": "ISSUE: NAME CORRECTION // RES: INFORMED PAX NAME CORRECTION REQUEST HAS BEEN REJECTED // KINDLY COORDINATE WITH THE AIRLINE ONCE THE NAMES ARE UPDATED",
        "keywords": "name correction,rejected,airline",
    },
    {
        "category": "Name Correction",
        "title": "Name Correction Completed",
        "content": "ISSUE: NAME CORRECTION // RES: INFORMED PAX THAT THE NAME CORRECTION HAS BEEN COMPLETED.",
        "keywords": "name correction,completed",
    },
    # -------------------------
    # GENDER CORRECTION
    # -------------------------
    {
        "category": "Gender Correction",
        "title": "Request Submitted",
        "content": "ISSUE: GENDER CORRECTION // RES: STEPS GUIDED FOR GENDER CORRECTION // INFORMED PAX TO WAIT FOR 48 HOURS FOR AN UPDATE",
        "keywords": "gender correction,request submitted,48 hours",
    },
    {
        "category": "Gender Correction",
        "title": "Request Rejected",
        "content": "ISSUE: GENDER CORRECTION // RES: INFORMED PAX GENDER CORRECTION REQUEST HAS BEEN REJECTED // KINDLY COORDINATE WITH THE AIRLINE ONCE THE NAMES ARE UPDATED",
        "keywords": "gender correction,rejected,airline",
    },
    {
        "category": "Gender Correction",
        "title": "Gender Correction Completed",
        "content": "ISSUE: GENDER CORRECTION // RES: INFORMED PAX THAT THE GENDER CORRECTION HAS BEEN COMPLETED.",
        "keywords": "gender correction,completed",
    },
    # -------------------------
    # SERIES
    # -------------------------
    {
        "category": "Series",
        "title": "Group Booking",
        "content": "ISSUE: NAME NOT UPDATED IN THE AIRLINE PORTAL // RES: INFORMED PAX IT IS A GROUP BOOKING AND NAMES WILL APPEAR IN THE AIRLINE PORTAL 12-24 HOURS PRIOR TO THE DEPARTURE",
        "keywords": "series,group booking,name not updated",
    },
    {
        "category": "Series",
        "title": "Series Booking Confirmation",
        "content": "ISSUE: SERIES BOOKING // RES: INFORMED PAX THAT THE BOOKING IS CONFIRMED UNDER A GROUP PNR.",
        "keywords": "series booking,group pnr,confirmed",
    },
    # -------------------------
    # RETENTION
    # -------------------------
    {
        "category": "Retention",
        "title": "Callback Assured",
        "content": "ISSUE: BOOKING // RES: INFORMED PAX WILL GET A CALLBACK WITHIN 10-15 MINS",
        "keywords": "callback,booking,10-15 mins",
    },
    {
        "category": "Retention",
        "title": "Escalated to Concern Team",
        "content": "ISSUE: CUSTOMER REQUESTED ESCALATION // RES: INFORMED PAX THAT THE CONCERN HAS BEEN ESCALATED TO THE RELEVANT TEAM.",
        "keywords": "escalation,concern team",
    },
    # -------------------------
    # SSR
    # -------------------------
    {
        "category": "SSR",
        "title": "Infant Addition",
        "content": "ISSUE: INFANT ADDITION // RES: INFORMED PAX REQUEST HAS BEEN FORWARDED TO THE AIRLINE AND KINDLY WAIT 48 HOURS FOR AN UPDATE",
        "keywords": "infant addition,ssr,48 hours",
    },
    {
        "category": "SSR",
        "title": "Wheelchair Assistance",
        "content": "ISSUE: WHEELCHAIR ADDITION // RES: INFORMED PAX REQUEST HAS BEEN FORWARDED TO THE AIRLINE AND KINDLY WAIT 24 HOURS FOR AN UPDATE",
        "keywords": "wheelchair assistance,ssr,24 hours",
    },
    {
        "category": "SSR",
        "title": "Additional Baggage",
        "content": "ISSUE: BAGGAGE ADDITION // RES: INFORMED PAX REQUEST HAS BEEN FORWARDED TO THE AIRLINE AND KINDLY WAIT 24 HOURS FOR AN UPDATE",
        "keywords": "additional baggage,baggage,ssr",
    },
    {
        "category": "SSR",
        "title": "Sports Equipment",
        "content": "ISSUE: SPORTS EQUIPMENT ADDITION // RES: INFORMED PAX REQUEST HAS BEEN FORWARDED TO THE AIRLINE AND KINDLY WAIT 24 HOURS FOR AN UPDATE",
        "keywords": "sports equipment,ssr",
    },
    {
        "category": "SSR",
        "title": "Meal Request",
        "content": "ISSUE: MEAL REQUEST // RES: INFORMED PAX REQUEST HAS BEEN FORWARDED TO THE AIRLINE AND KINDLY WAIT FOR AN UPDATE.",
        "keywords": "meal request,ssr",
    },
    {
        "category": "SSR",
        "title": "Seat Selection",
        "content": "ISSUE: SEAT SELECTION // RES: INFORMED PAX REQUEST HAS BEEN FORWARDED TO THE AIRLINE AND KINDLY WAIT FOR AN UPDATE.",
        "keywords": "seat selection,ssr",
    },
]
