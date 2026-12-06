from exceptions import PartStockError


def consume_parts(stock, parts_used):
    requested = {}
    for part in parts_used:
        if part.qty <= 0:
            raise PartStockError("part quantity must be greater than 0")
        requested[part.part_no] = requested.get(part.part_no, 0) + part.qty

    for part_no, qty in requested.items():
        if stock.get(part_no, 0) < qty:
            raise PartStockError(
                f"insufficient stock for part {part_no}"
            )

    for part_no, qty in requested.items():
        stock[part_no] = stock.get(part_no, 0) - qty

    return stock
