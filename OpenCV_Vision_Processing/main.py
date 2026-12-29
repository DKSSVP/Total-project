import cv2
from datetime import datetime


def main():
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        print("Error: Unable to access the webcam.")
        return

    window_name = "Day 22 - OpenCV Vision Processing"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

    frame_count = 0
    start_time = datetime.now()

    print("Webcam started successfully.")
    print("Click the webcam window, then press 'q' or ESC to exit.")

    try:
        while True:
            success, frame = camera.read()

            if not success:
                print("Error: Unable to read webcam frame.")
                break

            frame_count += 1

            gray_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            display_frame = cv2.cvtColor(gray_frame, cv2.COLOR_GRAY2BGR)

            elapsed = (datetime.now() - start_time).total_seconds()
            fps = frame_count / elapsed if elapsed > 0 else 0

            cv2.putText(
                display_frame,
                "Day 22: OpenCV Real-time Processing",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.65,
                (0, 255, 0),
                2,
            )

            cv2.putText(
                display_frame,
                f"Frames: {frame_count} | FPS: {fps:.1f}",
                (10, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 255),
                2,
            )

            cv2.imshow(window_name, display_frame)

            key = cv2.waitKey(30) & 0xFF

            if key == ord("q") or key == 27:
                print("Exit key detected.")
                break

            # Also exit if the user closes the window using its X button.
            if cv2.getWindowProperty(window_name, cv2.WND_PROP_VISIBLE) < 1:
                break

    finally:
        camera.release()
        cv2.destroyAllWindows()
        print(f"Total frames processed: {frame_count}")
        print("Webcam released and application closed.")


if __name__ == "__main__":
    main()