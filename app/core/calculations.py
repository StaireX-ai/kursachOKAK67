import logging

"Расчёты, не зависящие от HTTP и базы данных."
from decimal import Decimal


def convert_amount(quantity, source_factor, target_factor):
    """Переводит количество через основную единицу ингредиента."""
    try:
        values = [Decimal(str(v)) for v in (quantity, source_factor, target_factor)]
        if any((not v.is_finite() or v <= 0 for v in values)):
            raise ValueError("Количество и коэффициенты должны быть положительными")
        return values[0] * values[1] / values[2]
    except Exception:
        logging.getLogger(__name__).debug("Операция convert_amount завершилась ошибкой")
        raise


def schedule(steps):
    """Возвращает критический путь и множество предков каждого этапа."""
    try:
        mapping = {s["position"]: s for s in steps}
        if len(mapping) != len(steps):
            raise ValueError("Номера этапов должны быть уникальными")
        visiting, ancestors, finish = (set(), {}, {})

        def visit(pos):
            """Выполняет операцию visit; ошибки передаёт вызывающему слою."""
            try:
                if pos not in mapping:
                    raise ValueError("Предыдущий этап не найден")
                if pos in visiting:
                    raise ValueError("Циклическая зависимость этапов")
                if pos in finish:
                    return finish[pos]
                visiting.add(pos)
                parents = mapping[pos]["predecessors"]
                previous = [visit(p) for p in parents]
                ancestors[pos] = set(parents)
                for parent in parents:
                    ancestors[pos].update(ancestors[parent])
                finish[pos] = max(previous, default=Decimal(0)) + Decimal(
                    str(mapping[pos]["duration_minutes"])
                )
                visiting.remove(pos)
                return finish[pos]
            except Exception:
                logging.getLogger(__name__).debug("Операция visit завершилась ошибкой")
                raise

        for pos in mapping:
            visit(pos)
        return (max(finish.values(), default=Decimal(0)), ancestors)
    except Exception:
        logging.getLogger(__name__).debug("Операция schedule завершилась ошибкой")
        raise
