"""One piece that gets two class names must be counted once; two touching pieces must both stay."""
import unittest

from backend.machine_learning.yolo_service import YoloInferenceService


def _det(class_id, confidence, bbox):
    return {"class_id": class_id, "class_name": str(class_id), "confidence": confidence, "bbox": bbox}


class TestOneClassPerPiece(unittest.TestCase):
    def kept(self, *dets):
        return [(d["class_id"], d["confidence"]) for d in YoloInferenceService._one_class_per_piece(list(dets))]

    def test_same_box_two_classes_keeps_the_more_confident(self):
        self.assertEqual(self.kept(_det(13, 0.55, [487, 0, 573, 82]), _det(15, 0.83, [488, 0, 573, 82])), [(15, 0.83)])

    def test_touching_pieces_of_two_classes_both_stay(self):
        self.assertEqual(len(self.kept(_det(13, 0.9, [0, 0, 100, 100]), _det(15, 0.8, [30, 0, 130, 100]))), 2)

    def test_overlap_within_one_class_is_left_to_nms(self):
        self.assertEqual(len(self.kept(_det(13, 0.9, [0, 0, 100, 100]), _det(13, 0.8, [0, 0, 100, 95]))), 2)


if __name__ == "__main__":
    unittest.main()
