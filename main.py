"""Vision Pilot entry point.

    python main.py                 # run the app
    python main.py --no-objects    # skip YOLO (faster on weak laptops)
    python main.py --enroll Lusanda  # teach it a face
    python main.py --train         # retrain from faces/ folder
"""
import argparse

from visionpilot import app, faces


def main():
    p = argparse.ArgumentParser(description="Vision Pilot - webcam AI for your laptop")
    p.add_argument("--enroll", metavar="NAME", help="capture face samples for NAME")
    p.add_argument("--train", action="store_true", help="retrain face model")
    p.add_argument("--no-objects", action="store_true", help="disable object detection")
    a = p.parse_args()

    if a.enroll:
        faces.enroll(a.enroll)
    elif a.train:
        faces.train()
    else:
        app.run(objects=not a.no_objects)


if __name__ == "__main__":
    main()
