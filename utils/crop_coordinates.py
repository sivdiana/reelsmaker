import pandas as pd
from utils.one_euro_filter import OneEuroFilter
from utils.moving_average import moving_average
import numpy as np
import logging
import config

def smooth_cx(raw_cx: list, fps: float, fragment_type: str) -> list:
    """
    Сглаживает координаты cx для фрагмента.
    
    Args:
        raw_cx: Список нормализованных координат cx [0,1]
        fps: Частота кадров видео
        fragment_type: Тип фрагмента ("jump", "spin", "unknown")
    
    Returns:
        List[int]: Сглаженные координаты cx в пикселях (0-1)
    """
 
    window = 5
    pad_len = 3

    padded = [raw_cx[0]] * pad_len + raw_cx + [raw_cx[-1]] * pad_len
    

    smooth_fwd = moving_average(padded, window)
    smooth_bwd = moving_average(padded[::-1], window)[::-1]
    smoothed = [(a + b) / 2 for a, b in zip(smooth_fwd, smooth_bwd)][pad_len:-pad_len]

    cx_range = max(smoothed) - min(smoothed)
    if fragment_type == "jump":
        base_min_cutoff = 0.2
        base_beta = 0.005
    elif fragment_type == "spin":
        base_min_cutoff = 0.08
        base_beta = 0.002
    else:
        base_min_cutoff = 0.1
        base_beta = 0.003

    min_cutoff = base_min_cutoff + cx_range * 0.5
    beta = base_beta + cx_range * 0.1

    euro = OneEuroFilter(freq=fps, min_cutoff=min_cutoff, beta=beta)
    filtered = [euro.filter(x, t=i / fps) for i, x in enumerate(smoothed)]

    MAX_SHIFT = 0.03
    stable_cx = []
    for i, val in enumerate(filtered):
        if i == 0:
            stable_cx.append(val)
        else:
            prev = stable_cx[-1]
            delta = val - prev
            if abs(delta) > MAX_SHIFT:
                val = prev + np.sign(delta) * MAX_SHIFT
            stable_cx.append(val)

    return stable_cx



def detect_fragment_type(range_pair: list, dict_elements: dict) -> str:
    """
    Определяет тип фрагмента ("jump", "spin", "unknown") по диапазону кадров.

    Args:
        range_pair (list): Диапазон [start, end].
        dict_elements (dict): Словарь с типами фрагментов.

    Returns:
        str: Тип фрагмента.
    """
    if range_pair in dict_elements.get("jump_ranges_normal", []):
        return "jump"
    elif range_pair in dict_elements.get("spin_ranges_normal", []):
        return "spin"
    return "unknown"


def crop_coordinates(coords_df: pd.DataFrame,
                     all_ranges: list,
                     dict_elements: dict,
                     fps: float,
                     frame_width: int,
                     frame_height: int) -> tuple[list[dict], int, int]:
    """
    Строит прямоугольники (crop box) для каждого кадра на основе координат.

    Args:
        coords_df (pd.DataFrame): Координаты скелета.
        all_ranges (list): Список диапазонов кадров.
        dict_elements (dict): Типы фрагментов.
        fps (float): Частота кадров.
        frame_width (int): Ширина кадра.
        frame_height (int): Высота кадра.
        window (int): Размер окна сглаживания.

    Returns:
        list[dict]: Кропы по кадрам.
        int: Ширина кропа.
        int: Высота кропа.
    """
    fragment_boxes = []
    logging.info("Построение кропов по координатам...")
    #new  В crop_coordinates
    aspect_ratio = frame_width / frame_height
    is_vertical = abs(aspect_ratio - config.TARGET_RESOLUTION) < 0.01  # ~9:16
    if is_vertical:
        crop_height = frame_height
        raw_crop_width = frame_width  # оставляем исходное
    else:
        crop_height = frame_height
        raw_crop_width = int(crop_height * config.TARGET_RESOLUTION)

    half_w = raw_crop_width // 2

    for (start, end) in all_ranges:

        fragment_type = detect_fragment_type([start, end], dict_elements)
        raw_cx = []
        for f in range(start, end + 1):
            df_frame = coords_df[coords_df['frame'] == f]
            x_min = df_frame['x'].min()
            x_max = df_frame['x'].max()
            cx_norm = ((x_min + x_max) / 2)
            raw_cx.append(cx_norm)
        stable_cx = smooth_cx(raw_cx, fps=fps, fragment_type=fragment_type)
        final_cx_px = [int(x * frame_width) for x in stable_cx]
       
        for i, f in enumerate(range(start, end + 1)):
            cx = int(final_cx_px[i])
            x1 = cx - half_w
            x2 = cx + half_w
            if x1 < 0:
                x2 += -x1
                x1 = 0
            if x2 > frame_width:
                x1 -= x2 - frame_width
                x2 = frame_width
            y1 = 0
            y2 = crop_height

            fragment_boxes.append({
                'frame': f,
                'x1': x1,
                'x2': x2,
                'y1': y1,
                'y2': y2
            })
    
    logging.info(f"Построено {len(fragment_boxes)} кропов для {len(set([b['frame'] for b in fragment_boxes]))} уникальных кадров.")
    return fragment_boxes, raw_crop_width, crop_height
