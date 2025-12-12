from typing import List, Tuple

def filter_overlapping_ranges(ranges: List[Tuple[int,int]]) -> List[Tuple[int,int]]:
    """
    Убирает пересекающиеся/касательные диапазоны, оставляя более длинный из пары пересекающихся.
    Вход: список (start,end). Возвращает отсортированный список без перекрытий.
    """
    if not ranges:
        return []
    rs = sorted([(int(s), int(e)) for r in ranges if len(r) == 2 for s,e in [r]], key=lambda x: (x[0], x[1]))
    filtered = [list(rs[0])]
    for s,e in rs[1:]:
        prev_s, prev_e = filtered[-1]
        if s <= prev_e:  # пересечение или касание
            prev_len = prev_e - prev_s
            curr_len = e - s
            if curr_len > prev_len:
                # заменяем предыдущий на более длинный текущий
                filtered[-1] = [s, e]
            else:
                # оставляем prev, игнорируем текущий
                # (если нужно — можно расширять prev: filtered[-1][1] = max(prev_e, e))
                pass
        else:
            filtered.append([s, e])
        # вернуть в исходном формате (tuple или list)
    return [[int(s), int(e)] for s,e in filtered]