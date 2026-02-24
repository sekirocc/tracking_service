import asyncio
import logging
import sys
import threading

import grpc

import config
from tracking_service_pb2 import VideoInfo, FrameResult, PipelineResult
from tracking_service_pb2 import StrackInfo, TrackResult, Rect, PersonAge, PersonAttribute

from tracking_service_pb2_grpc import TrackingServiceServicer
from tracking_service_pb2_grpc import add_TrackingServiceServicer_to_server

from pipeline_wrapper import initialize_paddle_pipeline
from utils import encode_image_rgb

NUMBER_OF_REPLY = 10

import janus

pipeline_id = 0


def run_pipeline_thread(local_pipeline_id, stop_event, video_url, queue):
    print(f"Running pipeline thread, current pipeline id: {local_pipeline_id} "
          f"video_url: {video_url}")

    def result_callback(**kwargs):
        if stop_event.is_set():
            print("in result_callback, find stop_event is set, so return True, meaning pipeline should stop now.",
                  flush=True)
            return True
        # kwargs: {
        # frame_id=frame_id,
        # frame_rgb=frame_rgb,
        # mot_res=mot_res,
        # attr_res=attr_res,
        # reid_res=reid_res,
        # crop_input=crop_input,
        # new_bboxes=new_bboxes,
        # ori_bboxes=ori_bboxes
        # }

        # mot_res: tracking results, each box is [tracking_id, class, confidence, xmin, ymin, xmax, ymax]
        # mot_res: { 'boxes':
        #       [
        #               [  1. ,  0. ,   0.97011739, xmin, ymin, xmax, ymax],
        #               [  2. ,  0. ,   0.95880991, xmin, ymin, xmax, ymax],
        #               [  3. ,  0. ,   0.9529016 , xmin, ymin, xmax, ymax]
        #       ],
        # }
        # reid_res: re-identification results, not always present (sent every 10 frames from the pipeline)
        # reid_res: {
        #   'features': [ [reid_embedding], [reid_embedding], [reid_embedding] ],
        #   'qualities': [0.5656989219265928, 0.8417725024135629, 0.6964695330793451],
        #   'rects': [
        #       [ track_id, 0, xmin, ymin, xmax, ymax]
        #       [ track_id, 0, xmin, ymin, xmax, ymax]
        #       [ track_id, 0, xmin, ymin, xmax, ymax]
        #    ]
        # }
        #
        # attr_res: person attribute results for each tracked object
        # attr_res: {
        #   'output': [
        #           ['Male', 'Age18-60', 'Front', 'Glasses: False', 'Hat: False', 'HoldObjectsInFront: False',
        #               'No bag', 'Upper: ShortSleeve', 'Lower:  Trousers', 'No boots'],
        #           ['Male', 'Age18-60', 'Side', 'Glasses: True', 'Hat: False', 'HoldObjectsInFront: False', 'No
        #               bag', 'Upper: ShortSleeve UpperLogo', 'Lower:  Trousers', ' No boots'],
        #           ['Male', 'Age18-60', 'Front', 'Glasses: False', 'Hat: False', 'HoldObjectsInFront: False',
        #               'No bag', 'Upper: ShortSleeve', 'Lower:  Trousers', 'No boots' ]
        #    ]
        # }
        #
        # frame_rgb: the full frame image in RGB format
        #   frame_rgb: [rgb, rgb, rgb, rgb, rgb, rgb, rgb, rgb, rgb, rgb]
        # ori_bboxes: original bounding box coordinates for each tracked object in the frame
        #   ori_bboxes: [[162, 99, 275, 360], [269, 114, 374, 360], [49, 99, 173, 360]]
        # new_bboxes: expanded bounding box coordinates for each tracked object in the frame
        #   new_bboxes: [[91, 59, 345, 359], [201, 77, 441, 359], [0, 59, 238, 359]]
        # crop_input: cropped images from new_bboxes for each tracked object, in OpenCV format
        #   crop_input: [array, array, array]

        queue.put((local_pipeline_id, "frame_result", kwargs))

        return False

    pipeline = initialize_paddle_pipeline(video_url, result_callback=result_callback)
    # blocking call
    pipeline.run_multithreads()

    result = pipeline.predictor.get_result()
    # with open(os.path.join(pipeline.output_dir, "pipeline.json"), "w") as f:
    #     sys.path.insert(0, os.path.abspath(os.path.join(__file__, *(['..'] * 3))))
    #     import json
    #     # built-in tool from ppdet
    #     from tools.x2coco import MyEncoder
    #     f.truncate()
    #     f.write(json.dumps(result, cls=MyEncoder))

    queue.put((local_pipeline_id, "pipeline_result", result))
    queue.put(None)


# def run_block_sleep_thread(video_url, queue):
# cnt = 0
# while True:
#     cnt += 1
#     if cnt >= 10:
#         queue.put(None)
#         break
#     now = datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
#     print(f"{now} sleep 1s, video_url: {video_url}")
#     time.sleep(1)
#     queue.put(now)

# pipeline = initialize_paddle_pipeline(video_url)
# pipeline.run_multithreads()


class TrackServer(TrackingServiceServicer):
    async def Track(
        self, request: VideoInfo, context: grpc.aio.ServicerContext
    ) -> FrameResult:
        global pipeline_id
        pipeline_id += 1

        queue: janus.Queue[int] = janus.Queue()
        stop_event = threading.Event()
        producer_q = queue.sync_q
        consumer_q = queue.async_q

        # handle client terminates
        def on_rpc_done(ctx: grpc.aio.ServicerContext):
            nonlocal stop_event
            print(f"call on_rpc_done for pipeline_id: {pipeline_id}", flush=True)
            print(f"maybe client crashed? we set stop_event now, "
                  f"so that server run_pipeline_thread can stop processing.", flush=True)
            stop_event.set()

        context.add_done_callback(on_rpc_done)

        video_url = request.video_url
        loop = asyncio.get_event_loop()
        fut = loop.run_in_executor(None,
                                   run_pipeline_thread,
                                   pipeline_id,
                                   stop_event,
                                   video_url,
                                   producer_q)

        def on_fut_done(fut):
            exc = fut.exception()
            if exc:
                print(f"get exception in run_pipeline_thread, exception: {exc}", flush=True)
            else:
                print(f"run_pipeline_thread finish successfully.", flush=True)

        fut.add_done_callback(on_fut_done)

        while True:
            item = await consumer_q.get()
            if item is None:
                break
            local_pipeline_id, typ, res = item
            msg = ""
            if typ == "frame_result":
                frame_id = res['frame_id']

                # if frame_id == 100:
                #     print("debug: frame_id is 100, set stop_event!")
                #     stop_event.set()
                #     break

                frame_rgb = res['frame_rgb']
                mot_res = res['mot_res']
                attr_res = res['attr_res']
                reid_res = res['reid_res']
                crop_input = res['mot_crop_input']
                new_bboxes = res['new_bboxes']
                ori_bboxes = res['ori_bboxes']

                print(f"frame_id: {frame_id}, trackings: {len(mot_res['boxes'])}", flush=True)

                msg += f"frame_id: {frame_id}, trackings: {len(mot_res['boxes'])}"
                reid_features = reid_res['features'] if reid_res else [None] * len(mot_res['boxes'])
                reid_qualities = reid_res['qualities'] if reid_res else [None] * len(mot_res['boxes'])
                attributes = attr_res['output'] if attr_res else [None] * len(mot_res['boxes'])

                stracks = []
                for mot, crop_rgb, reid_feature, reid_quality, attr in zip(mot_res['boxes'],
                                                                           crop_input,
                                                                           reid_features,
                                                                           reid_qualities,
                                                                           attributes
                                                                           ):
                    # unpack mot box
                    track_id, _, _, xmin, ymin, xmax, ymax = mot
                    # unpack attributes
                    gender, aging, facing, glassing, hatting, _, _, upper, lower, boots = attr
                    is_male = gender == 'Male'

                    if aging == 'AgeLess18':
                        age_range = PersonAge.Young
                    elif aging == 'AgeOver60':
                        age_range = PersonAge.Elder
                    else:
                        age_range = PersonAge.Middle

                    is_face_front = facing == 'Front'
                    is_glasses = glassing == 'Glasses: True'
                    is_hatting = hatting == 'Hat: True'
                    is_upper_ware_short_sleeve = "ShortSleeve" in upper
                    is_upper_ware_with_logo = "UpperLogo" in upper

                    person_attribute = PersonAttribute(is_male=is_male,
                                                       age_range=age_range,
                                                       is_face_front=is_face_front,
                                                       with_glasses=is_glasses,
                                                       with_hat=is_hatting,
                                                       upper_ware_short_sleeve=is_upper_ware_short_sleeve,
                                                       upper_ware_with_logo=is_upper_ware_with_logo, )

                    crop_height, crop_width, _ = crop_rgb.shape
                    strack_info = StrackInfo(track_id=int(track_id),
                                             crop_rect_in_frame=Rect(xmin=int(xmin),
                                                                     ymin=int(ymin),
                                                                     xmax=int(xmax),
                                                                     ymax=int(ymax)),
                                             crop_image=encode_image_rgb(crop_rgb),
                                             crop_height=crop_height,
                                             crop_width=crop_width,
                                             reid_quality=reid_quality,
                                             reid_feature=reid_feature,
                                             attribute=person_attribute
                                             )
                    stracks.append(strack_info)

                yield TrackResult(frame_result=FrameResult(pipeline_id=local_pipeline_id,
                                                           frame_id=frame_id,
                                                           strack_infos=stracks,
                                                           message=msg))
            else:
                yield TrackResult(pipeline_result=PipelineResult(pipeline_id=local_pipeline_id,
                                                                 message="this is a pipeline_result, the last message."))

        await fut
        queue.close()
        await queue.wait_closed()


async def serve() -> None:
    server = grpc.aio.server()
    add_TrackingServiceServicer_to_server(TrackServer(), server)
    listen_addr = config.GRPC_LISTEN_ADDR
    server.add_insecure_port(listen_addr)
    logging.info("Starting server on %s", listen_addr)
    await server.start()
    await server.wait_for_termination()


if __name__ == "__main__":
    logging.basicConfig(level=getattr(logging, config.LOG_LEVEL))

    if sys.argv[1] == "--video":
        video_url = sys.argv[2]
        def result_callback(**kwargs):
            print("in result_callback")
        pipeline = initialize_paddle_pipeline(video_url, result_callback=result_callback)
        # blocking call
        pipeline.run_multithreads()
        result = pipeline.predictor.get_result()
        print(result)
    else:
        asyncio.run(serve())
