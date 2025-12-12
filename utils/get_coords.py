import cv2
import numpy as np
import pandas as pd
import mediapipe as mp
import config
import logging 

NUM_LANDMARKS = 33

def get_coords(path_to_input_video: str, all_ranges: list) -> pd.DataFrame:
    """
    Извлекает координаты скелета из видео с помощью MediaPipe task_landmarker_lite.

    Args:
        path_to_input_video (str): Путь к видео.
        all_ranges (list): Список диапазонов кадров [(start, end), ...].

    Returns:
        pd.DataFrame: Таблица координат: frame, landmark_index, x, y, z, visibility.
    """
    cap = cv2.VideoCapture(path_to_input_video)
    if not cap.isOpened():
        raise RuntimeError(f"Cannot open video: {path_to_input_video}")

    fps = cap.get(cv2.CAP_PROP_FPS)

    landmarks_data = []

    BaseOptions = mp.tasks.BaseOptions
    PoseLandmarker = mp.tasks.vision.PoseLandmarker
    PoseLandmarkerOptions = mp.tasks.vision.PoseLandmarkerOptions
    VisionRunningMode = mp.tasks.vision.RunningMode

    options = PoseLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=config.MODEL_PATH),
        running_mode=VisionRunningMode.VIDEO,
        num_poses=config.NUM_POSES,
        min_pose_detection_confidence=config.MIN_DETECTION_CONFIDENCE,
        min_pose_presence_confidence=config.MIN_PRESENCE_CONFIDENCE,
        min_tracking_confidence=config.MIN_TRACKING_CONFIDENCE,
        output_segmentation_masks=config.CALCULATE_MASKS,
    )

    with PoseLandmarker.create_from_options(options) as landmarker:
        prev_frame = None
        processed_idx = 0 
        for start, end in all_ranges:
            cap.set(cv2.CAP_PROP_POS_FRAMES, float(start))
            for frame_idx in range(start, end + 1):
                ret, frame = cap.read()
                if not ret:
                    logging.warning(f"Не удалось прочитать кадр {frame_idx}")
                    for idx in range(NUM_LANDMARKS):
                        landmarks_data.append({
                            'frame': frame_idx,
                            'landmark_index': idx,
                            'x': np.nan, 'y': np.nan, 'z': np.nan, 'visibility': np.nan
                        })
                    prev_frame = frame_idx
                    processed_idx += 1
                    continue
            

                timestamp = int((processed_idx / fps) * 1000)

                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                mp_frame = mp.Image(mp.ImageFormat.SRGB, frame_rgb)
                result = landmarker.detect_for_video(mp_frame, timestamp)
                if result.pose_landmarks:
                    pose = result.pose_landmarks[0]
                    for idx, lm in enumerate(pose):
                        landmarks_data.append({
                            'frame': frame_idx,
                            'landmark_index': idx,
                            'x': lm.x,
                            'y': lm.y,
                            'z': lm.z,
                            'visibility': lm.visibility
                        })
                else:
                    for idx in range(NUM_LANDMARKS):
                        landmarks_data.append({
                            'frame': frame_idx,
                            'landmark_index': idx,
                            'x': np.nan,
                            'y': np.nan,
                            'z': np.nan,
                            'visibility': np.nan
                            })
                prev_frame = frame_idx
                processed_idx += 1
    cap.release()
    logging.info(f"Извлечены координаты для {len(landmarks_data)} точек из видео {path_to_input_video}")
    return pd.DataFrame(landmarks_data)

