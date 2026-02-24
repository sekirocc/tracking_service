import config


def initialize_paddle_pipeline(video_path, result_callback):
    ##
    ## Imports must happen here (not at module level) because airflow may preload this
    ## module in the main process, which could prematurely occupy the GPU.
    ## The job runs in a subprocess and must load paddle itself to properly acquire GPU resources.
    ## SEE: https://github.com/PaddlePaddle/PaddleDetection/issues/2241
    ##
    import sys
    import paddle
    try:
        from collections.abc import Sequence
    except Exception:
        from collections import Sequence

    # add deploy path of PaddleDetection to sys.path
    paddle_home = config.PADDLE_HOME
    pipeline_home = paddle_home + "/deploy/pipeline"
    sys.path.insert(0, paddle_home)
    sys.path.insert(0, pipeline_home)

    from cfg_utils import argsparser, print_arguments, merge_cfg
    from deploy.pipeline.pipeline import Pipeline

    paddle.enable_static()

    ## COPY from deploy/pipeline/pipeline.py
    # parse params from command
    # device must upper case!! CPU/GPU
    flags = argsparser().parse_args(
        ["--config", paddle_home + "/deploy/pipeline/config/infer_cfg_pphuman.yml",
         "--video_file", video_path,
         "--device", config.PADDLE_DEVICE]
    )
    cfg = merge_cfg(flags)
    print_arguments(cfg)

    return Pipeline(flags, cfg, result_callback=result_callback)

