import os

from dotenv import load_dotenv

load_dotenv()

GRPC_LISTEN_ADDR = os.environ.get("GRPC_LISTEN_ADDR", "[::]:10080")
PADDLE_HOME = os.environ.get("PADDLE_HOME", "/home/PaddleDetection")
PADDLE_DEVICE = os.environ.get("PADDLE_DEVICE", "GPU")
LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO")
