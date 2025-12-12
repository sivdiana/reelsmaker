MODEL_PATH = "pose_landmarker_lite.task"

MIN_DETECTION_CONFIDENCE = 0.6
MIN_PRESENCE_CONFIDENCE = 0.6
MIN_TRACKING_CONFIDENCE = 0.9

NUM_POSES = 1
CALCULATE_MASKS = False

DELETE_CROSS_RANGES = False

WIDTH_PADDING = 1.35 #в процентах

TARGET_RESOLUTION = 9/16
TARGET_FPS = 30 #если input_fps >=30, мы меняем output_fps на этот показатель