import cv2
import logging
import os 

def get_video_information(path_to_input_video: str):
    """
    Получает ширину, высоту и FPS видео.

    Args:
        path_to_input_video (str): Путь к видеофайлу.

    Returns:
        tuple: (ширина, высота, fps)
    """
    cap = cv2.VideoCapture(path_to_input_video)
    if not cap.isOpened():
        logging.error("Не удалось открыть видеофайл: %s", path_to_input_video)
        raise FileNotFoundError(f"Не удалось открыть видеофайл: {path_to_input_video}")
    
    frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration_sec = total_frames / fps if fps > 0 else 0.0
    cap.release()

    file_size_mb = os.path.getsize(path_to_input_video) / (1024 * 1024)

    logging.info("Информация о видео:")
    logging.info("  Путь: %s", path_to_input_video)
    logging.info("  Ширина: %d px", frame_width)
    logging.info("  Высота: %d px", frame_height)
    logging.info("  FPS: %.2f", fps)
    logging.info("  Количество кадров: %d", total_frames)
    logging.info("  Длительность: %.2f мин", duration_sec / 60)
    logging.info("  Размер файла: %.2f МБ", file_size_mb)

    return frame_width, frame_height, fps
