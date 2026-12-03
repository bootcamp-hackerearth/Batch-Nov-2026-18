from exceptions import PartStockError


def consume_parts(stock, parts_used):
    for part in parts_used:
        if part.qty <= 0:
            raise PartStockError("part quantity must be greater than 0")
        if stock.get(part.part_no, 0) < part.qty:
            raise PartStockError(
                f"insufficient stock for part {part.part_no}"
            )

    for part in parts_used:
        stock[part.part_no] = stock.get(part.part_no, 0) - part.qty

    return stock
