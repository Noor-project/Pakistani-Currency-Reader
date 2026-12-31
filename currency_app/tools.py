"""The actions that the buttons and the agent share.

No tool accepts an amount from the language model, so it can never invent one.
Note values come from the classifier. The bill comes from the user's own words,
read by amounts.py. Each tool returns (English, Urdu).
"""
import messages
from amounts import parse_amount
from classifier import VALUES


class Tools:
    def __init__(self, wallet, prediction=None, photo_id=None, text=""):
        self.wallet, self.prediction, self.photo_id = wallet, prediction, photo_id
        self.text = text   # what the user typed or said

    def run(self, name):
        if name != "reset_total":
            self.wallet.confirming = False
        return getattr(self, name)()

    def classify_note(self):
        p = self.prediction
        if p is None:
            return messages.no_photo()
        if not p.is_note:
            return messages.not_a_note()
        if not p.is_sure:
            return messages.unsure()
        return messages.note(p.value)

    def add_note(self):
        p = self.prediction
        if p is None or not p.is_sure:
            return self.classify_note()   # explains why and asks for a retake
        if not self.wallet.add(self.photo_id, p.value):
            return messages.already_added(self.wallet)
        return messages.added(p.value, self.wallet)

    def remove_last_note(self):
        value = self.wallet.remove_last()
        if value is None:
            return messages.nothing_to_remove()
        return messages.removed(value, self.wallet)

    def reset_total(self):
        """Cannot be undone, so it needs a second request."""
        if self.wallet.notes and not self.wallet.confirming:
            self.wallet.confirming = True
            return messages.confirm_clear(self.wallet.total)
        self.wallet.confirming = False
        self.wallet.reset()
        return messages.reset()

    def get_total(self):
        return messages.total(self.wallet)

    def count_notes(self):
        value = parse_amount(self.text)
        return messages.counted(self.wallet.counts, value if value in VALUES else None)

    def set_bill(self):
        amount = parse_amount(self.text)
        if amount is None:
            return messages.ask_bill()
        self.wallet.bill = amount
        return messages.total(self.wallet)

    def clear_bill(self):
        self.wallet.bill = None
        return messages.bill_cleared()
