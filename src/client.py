import asyncio
import datetime
import logging
import os

import grpc

import tracking_service_pb2
import tracking_service_pb2_grpc


async def run() -> None:
    server_addr = os.environ.get("TRACK_SERVER_ADDR", "localhost:10080")
    async with grpc.aio.insecure_channel(server_addr) as channel:
        stub = tracking_service_pb2_grpc.TrackingServiceStub(channel)

        # Replace with the actual video URL to test against
        video_url = os.environ.get("TEST_VIDEO_URL", "http://localhost:9000/videos/sample.mp4")
        async for track_result in stub.Track(tracking_service_pb2.VideoInfo(video_url=video_url)):
            print(f"trak_result: {track_result}")
            frame_result = track_result.frame_result
            pipeline_result = track_result.pipeline_result
            now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
            if frame_result:
                print(f"{now} Client received frame result: {frame_result.message}")
            else:
                print(f"{now} Client received pipeline result: {pipeline_result.pipeline_id}")


if __name__ == "__main__":
    logging.basicConfig()
    asyncio.run(run())
