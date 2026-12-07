"""Расчёт показаний счётчиков."""

from typing import Any, Dict, Optional


def fmt(v) -> str:
    if v is None:
        return "0"
    try:
        f = float(v)
    except (TypeError, ValueError):
        return str(v)
    if f >= 0:
        n = int(f + 0.5)
    else:
        n = -int(-f + 0.5)
    return str(n)


def parse_float(s) -> Optional[float]:
    s = (s or "").strip().replace(",", ".")
    if not s:
        return None
    try:
        return float(s)
    except ValueError:
        return None


class CalcResult:
    """Результат расчёта одной записи."""

    def __init__(self):
        self.ok = False
        self.message = ""
        self.record: Optional[Dict[str, Any]] = None


def calculate_new_record(
    date: str,
    main: float,
    du20: Optional[float],
    du80: Optional[float],
    prev: Optional[Dict[str, Any]],
) -> CalcResult:
    """Считает новую запись, учитывая предыдущую."""
    res = CalcResult()

    if prev is None:
        if du20 is None or du80 is None:
            res.message = ("[color=ff0000]Для первой записи укажите "
                           "оба счётчика ДУ20 и ДУ80.[/color]")
            return res
        main_delta = main
        du20_delta = du20
        du80_delta = du80
        res.message = "[color=008800]Первая запись сохранена.[/color]"
    else:
        main_delta = main - prev["main"]
        if main_delta < 0:
            res.message = ("[color=ff0000]Главный счётчик меньше "
                           "предыдущего.[/color]")
            return res

        prev_du20, prev_du80 = prev["du20"], prev["du80"]

        if du20 is not None and du80 is not None:
            du20_delta = du20 - prev_du20
            du80_delta = du80 - prev_du80
            total = du20_delta + du80_delta
            if abs(total - main_delta) > 0.01:
                res.message = (
                    f"[color=ff8800]Внимание: сумма ДУ ({fmt(total)}) "
                    f"≠ главному ({fmt(main_delta)}). "
                    f"Сохранено как есть.[/color]"
                )
            else:
                res.message = ("[color=008800]Сохранено. "
                               "Проверка пройдена.[/color]")
        elif du20 is not None:
            du20_delta = du20 - prev_du20
            du80_delta = main_delta - du20_delta
            du80 = prev_du80 + du80_delta
            res.message = (
                f"Рассчитано ДУ80 = [b]{fmt(du80)}[/b]  "
                f"(Δ = {fmt(du80_delta)})"
            )
        elif du80 is not None:
            du80_delta = du80 - prev_du80
            du20_delta = main_delta - du80_delta
            du20 = prev_du20 + du20_delta
            res.message = (
                f"Рассчитано ДУ20 = [b]{fmt(du20)}[/b]  "
                f"(Δ = {fmt(du20_delta)})"
            )
        else:
            p20 = prev.get("du20_delta", prev["du20"])
            p80 = prev.get("du80_delta", prev["du80"])
            s = p20 + p80
            k20, k80 = (p20 / s, p80 / s) if s > 0 else (0.5, 0.5)
            du20_delta = main_delta * k20
            du80_delta = main_delta * k80
            du20 = prev_du20 + du20_delta
            du80 = prev_du80 + du80_delta
            res.message = (
                f"Распределено как в прошлом месяце "
                f"({k20*100:.1f}% / {k80*100:.1f}%):\n"
                f"ДУ20 = [b]{fmt(du20)}[/b],  "
                f"ДУ80 = [b]{fmt(du80)}[/b]"
            )

    res.ok = True
    res.record = {
        "date": date,
        "main": round(main, 2),
        "main_delta": round(main_delta, 2),
        "du20": round(du20, 2),
        "du20_delta": round(du20_delta, 2),
        "du80": round(du80, 2),
        "du80_delta": round(du80_delta, 2),
    }
    return res