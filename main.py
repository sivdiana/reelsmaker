from utils.video_processor import VideoProcessor
import logging 
import config

logging.basicConfig(
        level=logging.INFO,
        filename="py_log.log",
        filemode="w",
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

if __name__ == "__main__":
    path_to_input_video = "input/test_elizaveta.mp4"
    path_to_output_video = "output/test_elizaveta.mp4"

   
    dict_elements = {"jump_ranges_normal": [[ 1402,
        1520
      ],
      [
        2111,
        2301
      ],
      [
        4337,
        4455
      ],
      [
        10205,
        10291
        ]],
          "spin_ranges_normal": [[0,
        98
      ],
      [
        2675,
        3111
      ],
      [
        3167,
        3627
      ],
      [
        4709,
        5343
      ],
      [
        7319,
        7509
      ],
      [
        8135,
        8931]]
          }
    
    logging.info("Количество прыжков: %d", len(dict_elements.get("jump_ranges_normal", [])))
    logging.info("Количество вращений: %d", len(dict_elements.get("spin_ranges_normal", [])))
    processor = VideoProcessor(path_to_input_video, dict_elements, path_to_output_video, delete_cross_ranges=config.DELETE_CROSS_RANGES)
    processor.run()
