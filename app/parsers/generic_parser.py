import re 
from statistics import mean

from app.schemas.invoice import InvoiceItem, InvoiceData

class GenericParser:
    
    def parse(self, ocr_result: dict) -> InvoiceData:
        
        #lay du lieu tu ocr_result
        lines = ocr_result.get("lines", [])
        
        #group cac dong van ban theo cac tu khoa
        rows = self._group_rows(lines)
        
        #combine text
        full_text = "\n".join(
            row["text"] for row in rows
        )
        
        #extract thong tin hoa don
        invoice_number = self._extract_invoice_number(full_text)
        invoice_date = self._extract_date(full_text)
        seller = self._extract_seller(rows)
        
        items = self._extract_items(rows)
        
        subtotal = self._extract_amount(
            rows, ["tam tinh", "subtotal"]
        )
        
        tax =self._extract_amount(
            rows, ["thue VAT", "tien thue", "VAT"]
        )
        
        grand_total = self._extract_amount(
            rows, ["tong tien", "thanh toan", "grand total"]
        )
        
        return InvoiceData(
             invoice_type="unknown",
            invoice_number=invoice_number,
            invoice_date=invoice_date,
            seller=seller,
            items=items,
            subtotal=subtotal,
            tax=tax,
            grand_total=grand_total
        )
        
    def _group_rows(self, lines:list) -> list:
        
        sorted_lines = sorted(
            lines,
            key = lambda line:(
                line["bounding_box"][1]
                if line.get("bounding_box")
                else 0
            )
        )
        
        rows = []
        
        for line in sorted_lines:
            box = line.get("bounding_box")
            
            if not box:
                continue
            
            x1, y1, x2, y2 = box
            
            center_y = (y1 + y2) / 2
            
            matched_row = None
            
            for row in rows:
                if abs(row["center_y"] - center_y) <= 15:
                    matched_row = row
                    break
            
            if matched_row is None:
                
                rows.append({
                    "center_y": center_y,
                    "parts": [line]
                })
            
            else:
                matched_row["parts"].append(line)
                
        result = []
        
        for row in rows:
            parts = sorted(
                row["parts"],
                key=lambda items: items["bounding_box"][0]
                
            )
            
            result.append({
                "text": " ".join(
                    part["text"] for part in parts
                ),
                "confidence": mean(
                    part["confidence"] for part in parts
                )
            })
        return result
    
    def _extract_invoice_number(self, text: str):

        pattern = (
            r"(?:số hóa đơn|số hđ|invoice\s*(?:no|number))"
            r"\s*[:#-]?\s*([A-Z0-9/-]+)"
        )

        match = re.search(
            pattern,
            text,
            re.IGNORECASE
        )

        return match.group(1) if match else None

    def _extract_date(self, text: str):

        pattern = r"\b\d{1,2}[/-]\d{1,2}[/-]\d{4}\b"

        match = re.search(pattern, text)

        return match.group() if match else None

    def _extract_seller(self, rows: list):

        ignored_keywords = [
            "hóa đơn",
            "hoa don",
            "invoice",
            "bảng kê"
        ]

        for row in rows:

            text = row["text"].strip()

            if not text:
                continue

            if any(
                keyword in text.lower()
                for keyword in ignored_keywords
            ):
                continue

            if not re.search(r"[A-Za-zÀ-ỹ]", text):
                continue

            return text

        return None

    def _extract_items(self, rows: list) -> list:

        items = []

        summary_keywords = [
            "tổng",
            "thanh toán",
            "subtotal",
            "vat",
            "thuế",
            "tiền mặt",
            "tiền khách",
            "tiền thừa",
            "ngày",
            "invoice",
            "hóa đơn",
            "hoa don"
        ]

        for row in rows:

            text = row["text"].strip()
            lower_text = text.lower()

            # Ignore summary and metadata rows
            if any(
                keyword in lower_text
                for keyword in summary_keywords
            ):
                continue

            # Find numeric values
            numbers = re.findall(
                r"(?<!\w)\d[\d.,]*(?!\w)",
                text
            )

            if len(numbers) < 2:
                continue

            # Extract product name
            first_number_position = re.search(
                r"(?<!\w)\d[\d.,]*(?!\w)",
                text
            ).start()

            name = text[:first_number_position].strip()

            if not name:
                continue

            values = [
                self._parse_number(number)
                for number in numbers
            ]

            # Three numbers:
            # quantity, unit price, total
            if len(values) >= 3:

                quantity = values[0]
                unit_price = values[-2]
                total = values[-1]

            # Two numbers:
            # unit price, total
            else:

                quantity = None
                unit_price = values[0]
                total = values[1]

            items.append(
                InvoiceItem(
                    name=name,
                    quantity=quantity,
                    unit_price=unit_price,
                    total=total,
                    confidence=row["confidence"]
                )
            )

        return items

    def _parse_number(self, value: str) -> float:

        # Basic Vietnamese VND integer normalization
        cleaned = re.sub(r"[^\d]", "", value)

        return float(cleaned) if cleaned else 0

    def _extract_amount(
        self,
        rows: list,
        keywords: list
    ):

        for row in rows:

            text = row["text"].lower()

            if any(keyword in text for keyword in keywords):

                numbers = re.findall(
                    r"(?<!\w)\d[\d.,]*(?!\w)",
                    row["text"]
                )

                if numbers:
                    return self._parse_number(numbers[-1])

        return None


generic_parser = GenericParser()