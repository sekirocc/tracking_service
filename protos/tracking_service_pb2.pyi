from google.protobuf.internal import containers as _containers
from google.protobuf.internal import enum_type_wrapper as _enum_type_wrapper
from google.protobuf import descriptor as _descriptor
from google.protobuf import message as _message
from collections.abc import Iterable as _Iterable, Mapping as _Mapping
from typing import ClassVar as _ClassVar, Optional as _Optional, Union as _Union

DESCRIPTOR: _descriptor.FileDescriptor

class PersonAge(int, metaclass=_enum_type_wrapper.EnumTypeWrapper):
    __slots__ = ()
    Young: _ClassVar[PersonAge]
    Middle: _ClassVar[PersonAge]
    Elder: _ClassVar[PersonAge]
Young: PersonAge
Middle: PersonAge
Elder: PersonAge

class VideoInfo(_message.Message):
    __slots__ = ("video_url",)
    VIDEO_URL_FIELD_NUMBER: _ClassVar[int]
    video_url: str
    def __init__(self, video_url: _Optional[str] = ...) -> None: ...

class Rect(_message.Message):
    __slots__ = ("xmin", "ymin", "xmax", "ymax")
    XMIN_FIELD_NUMBER: _ClassVar[int]
    YMIN_FIELD_NUMBER: _ClassVar[int]
    XMAX_FIELD_NUMBER: _ClassVar[int]
    YMAX_FIELD_NUMBER: _ClassVar[int]
    xmin: int
    ymin: int
    xmax: int
    ymax: int
    def __init__(self, xmin: _Optional[int] = ..., ymin: _Optional[int] = ..., xmax: _Optional[int] = ..., ymax: _Optional[int] = ...) -> None: ...

class PersonAttribute(_message.Message):
    __slots__ = ("is_male", "age_range", "is_face_front", "with_glasses", "with_hat", "upper_ware_short_sleeve", "upper_ware_with_logo")
    IS_MALE_FIELD_NUMBER: _ClassVar[int]
    AGE_RANGE_FIELD_NUMBER: _ClassVar[int]
    IS_FACE_FRONT_FIELD_NUMBER: _ClassVar[int]
    WITH_GLASSES_FIELD_NUMBER: _ClassVar[int]
    WITH_HAT_FIELD_NUMBER: _ClassVar[int]
    UPPER_WARE_SHORT_SLEEVE_FIELD_NUMBER: _ClassVar[int]
    UPPER_WARE_WITH_LOGO_FIELD_NUMBER: _ClassVar[int]
    is_male: bool
    age_range: PersonAge
    is_face_front: bool
    with_glasses: bool
    with_hat: bool
    upper_ware_short_sleeve: bool
    upper_ware_with_logo: bool
    def __init__(self, is_male: bool = ..., age_range: _Optional[_Union[PersonAge, str]] = ..., is_face_front: bool = ..., with_glasses: bool = ..., with_hat: bool = ..., upper_ware_short_sleeve: bool = ..., upper_ware_with_logo: bool = ...) -> None: ...

class StrackInfo(_message.Message):
    __slots__ = ("track_id", "crop_rect_in_frame", "crop_image", "crop_height", "crop_width", "reid_quality", "reid_feature", "attribute")
    TRACK_ID_FIELD_NUMBER: _ClassVar[int]
    CROP_RECT_IN_FRAME_FIELD_NUMBER: _ClassVar[int]
    CROP_IMAGE_FIELD_NUMBER: _ClassVar[int]
    CROP_HEIGHT_FIELD_NUMBER: _ClassVar[int]
    CROP_WIDTH_FIELD_NUMBER: _ClassVar[int]
    REID_QUALITY_FIELD_NUMBER: _ClassVar[int]
    REID_FEATURE_FIELD_NUMBER: _ClassVar[int]
    ATTRIBUTE_FIELD_NUMBER: _ClassVar[int]
    track_id: int
    crop_rect_in_frame: Rect
    crop_image: bytes
    crop_height: int
    crop_width: int
    reid_quality: float
    reid_feature: _containers.RepeatedScalarFieldContainer[float]
    attribute: PersonAttribute
    def __init__(self, track_id: _Optional[int] = ..., crop_rect_in_frame: _Optional[_Union[Rect, _Mapping]] = ..., crop_image: _Optional[bytes] = ..., crop_height: _Optional[int] = ..., crop_width: _Optional[int] = ..., reid_quality: _Optional[float] = ..., reid_feature: _Optional[_Iterable[float]] = ..., attribute: _Optional[_Union[PersonAttribute, _Mapping]] = ...) -> None: ...

class FrameResult(_message.Message):
    __slots__ = ("pipeline_id", "frame_id", "strack_infos", "message")
    PIPELINE_ID_FIELD_NUMBER: _ClassVar[int]
    FRAME_ID_FIELD_NUMBER: _ClassVar[int]
    STRACK_INFOS_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    pipeline_id: int
    frame_id: int
    strack_infos: _containers.RepeatedCompositeFieldContainer[StrackInfo]
    message: str
    def __init__(self, pipeline_id: _Optional[int] = ..., frame_id: _Optional[int] = ..., strack_infos: _Optional[_Iterable[_Union[StrackInfo, _Mapping]]] = ..., message: _Optional[str] = ...) -> None: ...

class PipelineResult(_message.Message):
    __slots__ = ("pipeline_id", "message")
    PIPELINE_ID_FIELD_NUMBER: _ClassVar[int]
    MESSAGE_FIELD_NUMBER: _ClassVar[int]
    pipeline_id: int
    message: str
    def __init__(self, pipeline_id: _Optional[int] = ..., message: _Optional[str] = ...) -> None: ...

class TrackResult(_message.Message):
    __slots__ = ("frame_result", "pipeline_result")
    FRAME_RESULT_FIELD_NUMBER: _ClassVar[int]
    PIPELINE_RESULT_FIELD_NUMBER: _ClassVar[int]
    frame_result: FrameResult
    pipeline_result: PipelineResult
    def __init__(self, frame_result: _Optional[_Union[FrameResult, _Mapping]] = ..., pipeline_result: _Optional[_Union[PipelineResult, _Mapping]] = ...) -> None: ...
