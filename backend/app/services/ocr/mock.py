from .base import OCRProvider, OCRResult


class MockOCRProvider(OCRProvider):
    def analyze_image(self, file_path: str) -> OCRResult:
        return OCRResult(
            extracted_names=["RavenFox#12045", "NorthSignal", "Vector_77", "Recruit_12"],
            placement=7,
            kills=[3, 2, 1, 0],
            is_victory=False,
            image_type="scoreboard",
            confidence=0.42,
            raw_text="MOCK_OCR_ONLY scoreboard RavenFox#12045 NorthSignal Vector_77 Recruit_12 placement 7",
            warnings=["MOCK_OCR_ONLY"],
        )
