"""Detect faces and compare them to faces enrolled in the demo."""

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np


MODELS = Path(__file__).resolve().parent / "models"
MATCH_THRESHOLD = 0.363


@dataclass(frozen=True)
class Face:
    box: tuple[float, float, float, float]
    embedding: np.ndarray


class FaceModels:
    def __init__(self):
        detector = MODELS / "face_detection_yunet_2023mar.onnx"
        recognizer = MODELS / "face_recognition_sface_2021dec.onnx"
        self.detector = cv2.FaceDetectorYN.create(str(detector), "", (320, 240), 0.85)
        self.recognizer = cv2.FaceRecognizerSF.create(str(recognizer), "")

    def detect(self, bgr):
        height, width = bgr.shape[:2]
        self.detector.setInputSize((width, height))
        _, detections = self.detector.detect(bgr)
        faces = []
        if detections is not None:
            for result in detections:
                aligned = self.recognizer.alignCrop(bgr, result)
                embedding = self.recognizer.feature(aligned).reshape(-1)
                norm = np.linalg.norm(embedding)
                if norm > 0:
                    faces.append(Face(tuple(float(value) for value in result[:4]), embedding / norm))
        return faces


def match_face(face, enrolled):
    if not enrolled:
        return None
    name, score = max(((name, float(face.embedding @ sample)) for name, sample in enrolled.items()),
                      key=lambda match: match[1])
    return name if score >= MATCH_THRESHOLD else None
