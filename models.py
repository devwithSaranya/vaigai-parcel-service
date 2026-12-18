"""Parcel classes, pricing rules, status tracking, and Hub manager."""

import math
import re


class InvalidStatusError(Exception):
    """Raised when an invalid parcel status transition is attempted."""


class Parcel:
    """Base class for all VPS parcels."""

    service = ""
    _VALID_ID = re.compile(r"^VPS\d{4}$")
    _NEXT_STATUS = {
        "BOOKED": "IN_TRANSIT",
        "IN_TRANSIT": "OUT_FOR_DELIVERY",
        "OUT_FOR_DELIVERY": "DELIVERED",
    }

    def __init__(self, parcel_id, sender, destination, weight_kg):
        if not isinstance(parcel_id, str) or not self._VALID_ID.match(parcel_id):
            raise ValueError(f"Invalid parcel id: {parcel_id}")
        if not isinstance(sender, str) or not sender.strip():
            raise ValueError("Sender cannot be empty")
        if not isinstance(destination, str) or not destination.strip():
            raise ValueError("Destination cannot be empty")
        if isinstance(weight_kg, bool) or not isinstance(weight_kg, (int, float)):
            raise ValueError(f"Weight must be a number, got: {weight_kg!r}")
        if weight_kg <= 0 or weight_kg > 30:
            raise ValueError(f"Weight must be between 0 (exclusive) and 30 kg, got: {weight_kg}")

        self.parcel_id = parcel_id
        self.sender = sender.strip()
        self.destination = destination.strip()
        self.weight_kg = weight_kg
        self.status = "BOOKED"
        self.history = ["BOOKED"]

    def billable_kg(self):
        return max(math.ceil(self.weight_kg), 1)

    def charge(self):
        raise NotImplementedError("Subclasses must implement charge()")

    def advance(self):
        if self.status not in self._NEXT_STATUS:
            raise InvalidStatusError(f"Cannot advance parcel from status {self.status}")
        self.status = self._NEXT_STATUS[self.status]
        self.history.append(self.status)

    def mark_returned(self):
        if self.status not in ("IN_TRANSIT", "OUT_FOR_DELIVERY"):
            raise InvalidStatusError(f"Cannot return parcel from status {self.status}")
        self.status = "RETURNED"
        self.history.append(self.status)

    def to_dict(self):
        return {
            "parcel_id": self.parcel_id,
            "sender": self.sender,
            "destination": self.destination,
            "service": self.service,
            "weight_kg": self.weight_kg,
            "charge": self.charge(),
        }

    def __repr__(self):
        return f"{self.__class__.__name__}({self.parcel_id!r}, {self.destination!r}, {self.weight_kg} kg, {self.status})"


class StandardParcel(Parcel):
    service = "standard"

    def charge(self):
        return 40 + 20 * self.billable_kg()


class ExpressParcel(Parcel):
    service = "express"

    def charge(self):
        return 60 + 30 * self.billable_kg()


class FragileParcel(StandardParcel):
    service = "fragile"

    def charge(self):
        return super().charge() + 25


SERVICE_MAP = {
    "standard": StandardParcel,
    "express": ExpressParcel,
    "fragile": FragileParcel,
}


def make_parcel(parcel_id, sender, destination, weight_kg, service):
    key = service.strip().lower() if isinstance(service, str) else ""
    if key not in SERVICE_MAP:
        raise ValueError(f"Unknown service: {service}")
    return SERVICE_MAP[key](parcel_id, sender, destination, weight_kg)


class Hub:
    """Stores parcels for a hub indexed by parcel_id."""

    def __init__(self, name):
        self.name = name
        self._parcels = {}

    def add(self, parcel):
        if parcel.parcel_id in self._parcels:
            raise ValueError(f"Duplicate parcel id: {parcel.parcel_id}")
        self._parcels[parcel.parcel_id] = parcel

    def find(self, parcel_id):
        return self._parcels.get(parcel_id)

    def parcels_for(self, destination):
        return [p for p in self._parcels.values() if p.destination == destination]

    def count_by_status(self):
        counts = {}
        for p in self._parcels.values():
            counts[p.status] = counts.get(p.status, 0) + 1
        return counts

    def total_revenue(self):
        return sum(p.charge() for p in self._parcels.values() if p.status != "RETURNED")

    def __len__(self):
        return len(self._parcels)

    def __iter__(self):
        return iter(self._parcels.values())
