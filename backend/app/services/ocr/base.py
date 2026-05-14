from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class OCRResult:
    extracted_names: List[str] = field(default_factory=list)
    placement: Optional[int] = None
    kills: List[int] = field(default_factory=list)
    is_victory: bool = False
    image_type: str = "unknown"
    confidence: float = 0.0
    raw_text: str = ""
    warnings: List[str] = field(default_factory=list)


class OCRProvider:
    def analyze_image(self, file_path: str) -> OCRResult:
        raise NotImplementedError
