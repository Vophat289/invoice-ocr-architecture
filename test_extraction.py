from app.services.ocr_service import ocr_service
from app.parsers.generic_parser import generic_parser

def main():
    image_path = "samples/testhd.jpeg"
    
    #OCR
    print("Buoc 1: Chay OCR...")
    
    ocr_result = ocr_service.extract_text(image_path)
    
        
    print("\n========== RAW OCR DEBUG ==========")

    for index, line in enumerate(
        ocr_result["lines"],
        start=1
    ):
        print(f"\nLine {index}")
        print("Text:", line["text"])
        print("Confidence:", round(line["confidence"], 4))
        print("Bounding Box:", line["bounding_box"])

    
    #Xuat ket qua
    print("\nBuoc 2: Xuat ket qua...")
    
    invoice = generic_parser.parse(ocr_result)
    
    #Xuat ket qua invoice
    print("\n===== Ket qua invoice =====")
    
    print(invoice.model_dump_json(indent=4))
    
    #display item
    print("\n===== invoice items =====")
    for index, item in enumerate(invoice.items, start=1):
        
        print(f"\nItem {index}")
        print("Name:", item.name)
        print("Quantity:", item.quantity)
        print("Unit Price:", item.unit_price)
        print("Total Price:", item.total)
        
if __name__ == "__main__":
    main()  