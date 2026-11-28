from typing import Dict, Any
from evreplay.models import Event


def bank_account_reducer(state: Dict[str, Any], event: Event) -> Dict[str, Any]:
    new_state = {
        "balance": state.get("balance", 0),
        "transactions": list(state.get("transactions", [])),
        "status": state.get("status", "active"),
    }
    if event.event_type == "deposit":
        amount = event.payload.get("amount", 0)
        new_state["balance"] = new_state["balance"] + amount
        new_state["transactions"].append({"type": "deposit", "amount": amount, "offset": event.offset})
    elif event.event_type == "withdrawal":
        amount = event.payload.get("amount", 0)
        new_state["balance"] = new_state["balance"] - amount
        new_state["transactions"].append({"type": "withdrawal", "amount": amount, "offset": event.offset})
    elif event.event_type == "freeze":
        new_state["status"] = "frozen"
    elif event.event_type == "unfreeze":
        new_state["status"] = "active"
    return new_state
