import cv2
import logging 
from typing import List, Dict, Optional
from collections import defaultdict
import config 

def _fourcc_int_to_str(fourcc_int: int) -> str:
    # Декодируем int fourcc в 4-символьную строку
    try:
        chars = [chr((fourcc_int >> (8 * i)) & 0xFF) for i in range(4)]
        codec = "".join(chars)
        codec = codec.replace("\x00", " ").strip()
        return codec or "mp4v"
    except Exception:
        return "mp4v"


def _try_create_writer(path: str, codec_str: str, fps: float, size: tuple) -> Optional[cv2.VideoWriter]:
    # Пробуем создать VideoWriter и проверяем isOpened()
    try:
        fourcc = cv2.VideoWriter_fourcc(*codec_str)
    except Exception:
        return None
    out = cv2.VideoWriter(path, fourcc, fps, size)
    if out.isOpened():
        return out
    out.release()
    return None

from collections import defaultdict
import cv2
import logging
from typing import List, Dict

def make_final_video(video_path: str,
                     boxes: List[Dict],
                     output_path: str,
                     crop_width: int,
                     crop_height: int,
                     fps: float,
                     delete_cross_ranges: bool,
                     all_ranges: List[List[int]]) -> None:

    if len(boxes) == 0:
        raise ValueError("boxes пустой")

    boxes_by_frame = defaultdict(list)
    for b in boxes:
        f = int(b['frame'])
        boxes_by_frame[f].append(b)
    cap = cv2.VideoCapture(video_path)
    if not cap.isOpened():
        raise RuntimeError(f"Не удалось открыть видео {video_path}")

    input_fps = cap.get(cv2.CAP_PROP_FPS) or 0.0
    target_fps = fps
    if input_fps > config.TARGET_FPS:
        logging.info("Входное видео имеет fps=%.3f > 30 — устанавливаем fps=30", input_fps)
        target_fps = config.TARGET_FPS

    input_fourcc_int = int(cap.get(cv2.CAP_PROP_FOURCC))
    input_codec = _fourcc_int_to_str(input_fourcc_int)
    size = (crop_width, crop_height)

    candidates = [c for c in [input_codec, input_codec.strip().upper(), "mp4v", "XVID"] if c]
    out = None
    for c in candidates:
        try:
            out = _try_create_writer(output_path, c, target_fps, size)
            if out is not None:
                logging.info("VideoWriter создан с кодеком '%s'", c)
                break
        except Exception as e:
            logging.warning("Ошибка при создании VideoWriter с кодеком '%s': %s", c, e)
            out = None
    if out is None:
        cap.release()
        raise RuntimeError("Не удалось создать VideoWriter ни с одним кодеком.")

    sample_rate = 1.0
    do_sampling = False
    if input_fps > target_fps:
        sample_rate = input_fps / target_fps
        do_sampling = True

    clips = []
    if delete_cross_ranges:
        all_frames = set()
        for r in all_ranges:
            all_frames.update(range(r[0], r[1]+1))
        clips.append(sorted(all_frames))
    else:
        for r in all_ranges:
            clips.append(list(range(r[0], r[1]+1)))

    logging.info("Создано %d клипов", len(clips))

    for clip_idx, clip_frames in enumerate(clips):
        if not clip_frames:
            continue

        start_frame = clip_frames[0]
        cap.set(cv2.CAP_PROP_POS_FRAMES, start_frame)
        current_frame_idx = start_frame
        ret, frame = cap.read()
        if not ret:
            logging.warning("Не удалось прочитать кадр %d для клипа %d", start_frame, clip_idx)
            continue

        boxes_by_frame_clip = {f: boxes_by_frame[f] for f in clip_frames if f in boxes_by_frame}

        acc = 0.0
        for frame_idx in clip_frames:

            while current_frame_idx < frame_idx:
                ret, frame = cap.read()
                current_frame_idx += 1
                if not ret:
                    break
            if not ret:
                break

            write_this_frame = True
            if do_sampling:
                acc += 1.0
                if acc < sample_rate:
                    write_this_frame = False
                else:
                    acc -= sample_rate
                    write_this_frame = True

            if write_this_frame and frame_idx in boxes_by_frame_clip:

                box = boxes_by_frame_clip[frame_idx][0]
                x1, x2 = int(box['x1']), int(box['x2'])
                y1, y2 = int(box['y1']), int(box['y2'])
                cropped = frame[y1:y2, x1:x2]


                final = cv2.resize(cropped, (crop_width, crop_height))
        
              
                out.write(final)

            current_frame_idx += 1
            ret, frame = cap.read()

    cap.release()
    out.release()
    logging.info("Видео сохранено в %s", output_path)
