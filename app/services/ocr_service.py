from pathlib import Path
from paddleocr import PaddleOCR

class OCRService:
    def __init__(self):
        self.ocr = PaddleOCR(
            use_doc_orientation_classify = False,
            use_doc_unwarping = False,
            use_textline_orientation = False,
        )
        
    def extract_text(self, image_path: str) -> dict:
        
        #validate hinh anh
        image = Path(image_path)
        
        if not image.exists():
            raise FileNotFoundError(
                f"Image Not Found: {image_path}"
            )
        
        #chay OCR du doan
        result = self.ocr.predict(image_path)
        
        #luu ocr 
        output_dir = Path("exports/ocr_result")
        output_dir.mkdir(parents=True, exist_ok=True)
        
        result[0].save_to_img(str(output_dir))
        
        if not result:
            return {
                "image": image.name,
                "full_text": "",
                "lines": [],
                "total_lines": 0,
            }
            
        #xuat du lieu ocr
        raw_data = result[0].json
        
        data = raw_data.get("res", raw_data)
        
        texts = data.get("rec_texts", []) #danh sach van bang
        scores = data.get("rec_scores", []) # do tin cay AI
        boxes = data.get("rec_boxes", []) #toa do van ban
                
        #ket hop ocr data vao 1 list
        lines = []
        
        for text, score, box in zip(texts, scores, boxes):
            
            if hasattr(score, "item"):
                score = score.item()
                
            if hasattr(box, "tolist"):
                box = box.tolist()
                
            lines.append({
                "text": str(text),
                "confidence": float(score),
                "bounding_box": box,
            })

        full_text = "\n".join(
            item["text"] for item in lines
        )
        
        return{
            "image": image.name,
            "full_text": full_text,
            "lines": lines,
            "total_lines": len(lines),
        }

#Ocr tai su dung
ocr_service = OCRService()