FROM paddlecloud/paddledetection:2.6-gpu-cuda11.2-cudnn8-latest

ADD ./src /app/tracking_service/src
ADD ./protos /app/tracking_service/protos
ADD ./pyproject.toml /app/tracking_service/pyproject.toml

# # custom deployment overrides
ADD ./overrides/PaddleDetection/deploy/pipeline/config/infer_cfg_pphuman.yml /home/PaddleDetection/deploy/pipeline/config/infer_cfg_pphuman.yml

ADD ./overrides/PaddleDetection/deploy/pipeline/config/tracker_config.yml /home/PaddleDetection/deploy/pipeline/config/tracker_config.yml

ADD ./overrides/PaddleDetection/deploy/pipeline/pipeline.py /home/PaddleDetection/deploy/pipeline/pipeline.py

WORKDIR /app/tracking_service
EXPOSE 10080

RUN pip install -i https://pypi.tuna.tsinghua.edu.cn/simple uv \
    && uv sync --no-dev

ENTRYPOINT ["uv", "run", "python", "src/server.py"]
