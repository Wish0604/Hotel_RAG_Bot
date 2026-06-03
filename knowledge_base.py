"""
Hotel Surya Grand — Knowledge Base
All facts the RAG system is allowed to ground answers on.
"""

KB_DOCUMENTS = [
    # ── CHECK-IN / CHECK-OUT ──────────────────────────────────────────────
    {
        "id": "ci_01",
        "category": "check_in_out",
        "text": (
            "Check-in time at Hotel Surya Grand is 2:00 PM. "
            "Early check-in before 2 PM is subject to room availability and may incur an extra charge; "
            "guests should request it at the front desk on arrival. "
            "Late check-in after midnight must be pre-informed to the hotel."
        ),
    },
    {
        "id": "ci_02",
        "category": "check_in_out",
        "text": (
            "Check-out time is 12:00 noon (12 PM). "
            "Late check-out until 3 PM can be requested and is granted subject to availability at no extra charge. "
            "Late check-out beyond 3 PM will be treated as an additional half-day stay."
        ),
    },
    {
        "id": "ci_03",
        "category": "check_in_out",
        "text": (
            "A valid government-issued photo ID (Aadhaar, Passport, Driving Licence, or Voter ID) "
            "is mandatory at check-in for all adult guests. "
            "Foreign nationals must present their passport and visa."
        ),
    },
    # ── ROOM TYPES ────────────────────────────────────────────────────────
    {
        "id": "rm_01",
        "category": "rooms",
        "text": (
            "Hotel Surya Grand offers four room categories: "
            "Deluxe Room (280 sq ft), Superior Room (340 sq ft), "
            "Junior Suite (500 sq ft), and Presidential Suite (900 sq ft). "
            "All rooms have air conditioning, flat-screen TV, minibar, and free Wi-Fi."
        ),
    },
    {
        "id": "rm_02",
        "category": "rooms",
        "text": (
            "The Presidential Suite features a separate living room, a private jacuzzi, "
            "a butler service available 18 hours a day, and a panoramic city view. "
            "It accommodates up to four adults."
        ),
    },
    {
        "id": "rm_03",
        "category": "rooms",
        "text": (
            "All rooms are non-smoking. Designated smoking areas are available on the ground-floor terrace "
            "near the north exit. Guests found smoking inside rooms will be charged a deep-cleaning fee."
        ),
    },
    {
        "id": "rm_04",
        "category": "rooms",
        "text": (
            "Interconnecting rooms are available for families. "
            "Rollaway beds can be added to Deluxe and Superior rooms for an additional charge. "
            "Baby cots are complimentary and available on request."
        ),
    },
    # ── DINING ────────────────────────────────────────────────────────────
    {
        "id": "din_01",
        "category": "dining",
        "text": (
            "The hotel has three dining outlets: "
            "Spice Route (multi-cuisine restaurant, open 7 AM – 11 PM), "
            "The Skybar (rooftop bar, open 6 PM – 1 AM, 21+ only), "
            "and Café Aura (all-day café, open 6 AM – 10 PM)."
        ),
    },
    {
        "id": "din_02",
        "category": "dining",
        "text": (
            "In-room dining (room service) is available 24 hours a day. "
            "A delivery surcharge of ₹150 applies per order. "
            "The full menu is accessible via the in-room TV or the hotel's mobile app."
        ),
    },
    {
        "id": "din_03",
        "category": "dining",
        "text": (
            "Complimentary buffet breakfast is included for guests booked on the Bed & Breakfast (BB) plan. "
            "Breakfast is served at Spice Route from 7:00 AM to 10:30 AM on weekdays "
            "and 7:00 AM to 11:00 AM on weekends."
        ),
    },
    {
        "id": "din_04",
        "category": "dining",
        "text": (
            "Spice Route offers a dedicated Jain menu and a vegan menu available on request. "
            "Guests with food allergies should inform the host before ordering; "
            "the kitchen can accommodate most common allergen restrictions."
        ),
    },
    # ── AMENITIES ─────────────────────────────────────────────────────────
    {
        "id": "am_01",
        "category": "amenities",
        "text": (
            "The fitness centre is open 24 hours and equipped with cardio machines, free weights, "
            "and resistance equipment. A certified personal trainer is available on weekday mornings "
            "from 6 AM to 9 AM by prior appointment."
        ),
    },
    {
        "id": "am_02",
        "category": "amenities",
        "text": (
            "The outdoor swimming pool is open from 6:30 AM to 9:00 PM daily. "
            "A shallow children's pool (depth 0.6 m) is adjacent to the main pool. "
            "Towels are provided poolside; outside food and glass containers are not permitted."
        ),
    },
    {
        "id": "am_03",
        "category": "amenities",
        "text": (
            "Surya Spa offers massages, facials, and body treatments. "
            "Spa operating hours are 9:00 AM to 9:00 PM. "
            "Advance booking of at least 2 hours is recommended. "
            "Spa treatments are available to in-house guests and outside visitors alike."
        ),
    },
    {
        "id": "am_04",
        "category": "amenities",
        "text": (
            "High-speed Wi-Fi is complimentary throughout the hotel including all guest rooms, "
            "lobby, pool area, and meeting rooms. The network name is 'SuryaGrand_Guest'. "
            "Password is provided at check-in or available from the front desk."
        ),
    },
    {
        "id": "am_05",
        "category": "amenities",
        "text": (
            "The business centre on Level 2 is open 8 AM – 8 PM and offers printing, scanning, "
            "photocopying, and secretarial services. Laptop rentals are available for ₹500 per hour."
        ),
    },
    {
        "id": "am_06",
        "category": "amenities",
        "text": (
            "Valet parking is complimentary for in-house guests. "
            "Self-parking is available in the basement on a first-come, first-served basis. "
            "Day visitors are charged ₹100 per hour for parking."
        ),
    },
    # ── PETS ─────────────────────────────────────────────────────────────
    {
        "id": "pet_01",
        "category": "policies",
        "text": (
            "Hotel Surya Grand is a pet-friendly hotel. "
            "Pets up to 10 kg are allowed in Deluxe and Superior rooms. "
            "A refundable pet deposit is collected at check-in. "
            "Pets are not permitted in dining areas or the pool."
        ),
    },
    # ── EVENTS & MEETINGS ─────────────────────────────────────────────────
    {
        "id": "ev_01",
        "category": "events",
        "text": (
            "The hotel has three meeting and event spaces: "
            "The Grand Ballroom (capacity 500 theatre-style, 300 banquet), "
            "Conference Room A (capacity 40 boardroom), "
            "and Boardroom Suite (capacity 12). "
            "All spaces have AV equipment, high-speed internet, and dedicated event staff."
        ),
    },
    {
        "id": "ev_02",
        "category": "events",
        "text": (
            "Wedding and social event packages are available. "
            "A dedicated events coordinator can be assigned for bookings of over 100 guests. "
            "Décor, catering, and entertainment can be arranged through the hotel's vendor network."
        ),
    },
    # ── TRANSPORT ─────────────────────────────────────────────────────────
    {
        "id": "tr_01",
        "category": "transport",
        "text": (
            "The hotel provides airport transfer services in partnership with a local taxi operator. "
            "Transfers must be booked at least 4 hours in advance via the concierge desk or hotel app. "
            "The concierge can provide estimated transfer rates; actual fares are finalised by the taxi operator."
        ),
    },
    {
        "id": "tr_02",
        "category": "transport",
        "text": (
            "The nearest metro station is City Centre Metro, a 10-minute walk from the hotel. "
            "The hotel runs a complimentary shuttle to the metro station on weekdays "
            "at 8:00 AM, 9:00 AM, 5:30 PM, and 7:00 PM."
        ),
    },
    # ── LOYALTY & BOOKING ─────────────────────────────────────────────────
    {
        "id": "bk_01",
        "category": "booking",
        "text": (
            "Reservations can be made via the hotel website, phone, or authorised travel agents. "
            "The hotel's direct booking line is +91-22-4000-1234 (available 24/7). "
            "All bookings require a valid credit or debit card to hold the reservation."
        ),
    },
    {
        "id": "bk_02",
        "category": "booking",
        "text": (
            "Cancellation policy: Free cancellation up to 48 hours before arrival. "
            "Cancellations within 48 hours of arrival will be charged one night's room tariff. "
            "No-shows will be charged the full booking amount."
        ),
    },
    {
        "id": "bk_03",
        "category": "booking",
        "text": (
            "The Surya Rewards loyalty programme offers points on every stay. "
            "Members earn 10 points per ₹100 spent. "
            "Points can be redeemed for room upgrades, spa credits, or dining discounts. "
            "Enrolment is free at the front desk or via the hotel website."
        ),
    },
    # ── COMPLAINTS & FEEDBACK ─────────────────────────────────────────────
    {
        "id": "cp_01",
        "category": "complaints",
        "text": (
            "Guests with complaints or special requests should contact the front desk by dialling '0' from any in-room phone "
            "or by visiting the reception on Level 1. "
            "A Guest Relations Manager is available from 9 AM to 9 PM daily. "
            "After-hours urgent matters are handled by the duty manager."
        ),
    },
    {
        "id": "cp_02",
        "category": "complaints",
        "text": (
            "Feedback forms are available in all guest rooms and at the front desk. "
            "Online feedback can be submitted via the hotel website. "
            "The hotel commits to acknowledging all written complaints within 24 hours."
        ),
    },
    # ── SAFETY & SECURITY ─────────────────────────────────────────────────
    {
        "id": "sf_01",
        "category": "safety",
        "text": (
            "The hotel has 24-hour CCTV surveillance, a manned security desk, and electronic key-card access on all floors. "
            "In-room safes are available in all room categories. "
            "Emergency exits are clearly marked and fire drills are conducted quarterly."
        ),
    },
]
