
from pathlib import Path

from app.services.ocr_service import ocr_service


def main():
    image_path = "samples/hoadon2.jpeg"

    # Kiểm tra ảnh có tồn tại không
    if not Path(image_path).exists():
        print("Image not found!")
        return

    print("Starting OCR...")
    
    # Gọi OCR Service
    result = ocr_service.extract_text(image_path)

    print("\n========== OCR RESULT ==========")

    print("Image:", result["image"])
    print("Total lines:", result["total_lines"])

    print("\n========== RECOGNIZED TEXT ==========")

    for index, line in enumerate(result["lines"], start=1):
        print(f"\nLine {index}")
        print("Text:", line["text"])
        print("Confidence:", round(line["confidence"], 4))
        print("Bounding Box:", line["bounding_box"])

    print("\n========== FULL TEXT ==========")
    print(result["full_text"])


if __name__ == "__main__":
    main()
