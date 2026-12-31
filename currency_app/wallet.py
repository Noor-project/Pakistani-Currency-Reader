"""Keeps the notes, the running total and the bill. Plain arithmetic, no AI."""
from collections import Counter


class Wallet:
    def __init__(self):
        self.notes = []            # list of (photo_id, value)
        self.bill = None           # amount to pay, or None
        self.confirming = False    # True after the first "clear" request

    @property
    def total(self):
        return sum(value for _, value in self.notes)

    @property
    def counts(self):
        """Example: {5000: 1, 100: 3}, largest value first."""
        return dict(sorted(Counter(v for _, v in self.notes).items(), reverse=True))

    def add(self, photo_id, value):
        """Returns False if this same photo is already counted."""
        if any(pid == photo_id for pid, _ in self.notes):
            return False
        self.notes.append((photo_id, value))
        return True

    def remove_last(self):
        """Removes the last note and returns its value, or None if empty."""
        return self.notes.pop()[1] if self.notes else None

    def reset(self):
        self.notes.clear()
        self.bill = None
