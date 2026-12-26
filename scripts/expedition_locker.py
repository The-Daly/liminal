"""Personal locker operations for the Service Halls field station."""

from copy import deepcopy

from expedition_run import ExpeditionRun
from persistence_model import inventory_records


def contents(run: ExpeditionRun) -> list[tuple[str, str, int]]:
    """Return one display row per item without merging the saved stacks."""
    return [
        (row["item_id"], run._registry.item(row["item_id"])["display_name"], row["quantity"])
        for row in inventory_records(run._inventory.personal)
    ]


def transfer(run: ExpeditionRun, item_id: str, qty: int = 1, *, withdraw: bool = True) -> str:
    """Move exactly qty between the locker and the pack, or leave both unchanged."""
    if run.active:
        return "Extract first."
    if not isinstance(item_id, str) or item_id not in run._registry.items:
        return "Unknown item."
    if type(qty) is not int or qty < 1:
        return "Choose a positive whole quantity."
    if not isinstance(withdraw, bool):
        return "Invalid transfer direction."

    locker, pack = run._inventory.personal, run._inventory.carried
    source, destination = (locker, pack) if withdraw else (pack, locker)
    name = run._registry.item(item_id)["display_name"]
    if source.quantity(item_id) < qty:
        return f"Not enough {name} in the {'locker' if withdraw else 'backpack'}."

    # The inventory model can accept partial overflow. Only commit a full fit.
    receiving = deepcopy(destination)
    result = receiving.store_with_overflow(run._registry, item_id, qty)
    if result.moved_quantity != qty:
        return "Backpack full or over weight limit." if withdraw else "Locker full or at item cap."
    sending = deepcopy(source)
    sending.remove_item(item_id, qty)

    # Keep the personal container shared by the profile and inventory.
    previous = source.stacks, destination.stacks
    source.stacks, destination.stacks = sending.stacks, receiving.stacks
    try:
        run._save()
    except OSError:
        source.stacks, destination.stacks = previous
        return "Could not save. Transfer cancelled."
    return f"{'Withdrew' if withdraw else 'Stored'} {qty}x {name}."
