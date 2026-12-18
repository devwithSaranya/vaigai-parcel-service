# Billing Module Bug Log

| # | Function | What goes wrong | Cause in the code | Fix |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `round_up_kg` | Rounds down (e.g., `2.3` -> `2`) | Used `int(weight_kg)` | Changed to `math.ceil(weight_kg)` |
| 2 | `chargeable_weight` | Returns lower weight instead of higher | Used `min(actual_kg, volumetric)` | Changed to `max(actual_kg, volumetric)` |
| 3 | `parse_amount` | Crashes on commas (`"Rs 1,250"`) | Only stripped `"Rs"` and whitespace | Added `.replace(",", "")` |
| 4 | `discount_percent` | Returns `0` for high amounts & misses exact boundary | Condition used `>` and return values were swapped | Changed to `>=`, return `percent`, default `0` |
| 5 | `add_line` | Previous invoice lines leak into new calls | Mutable default argument `lines=[]` | Changed default to `lines=None` and initialized `[]` |
| 6 | `invoice_total` | First invoice line is skipped from subtotal | Loop used `range(1, len(lines))` | Changed to `range(0, len(lines))` |
