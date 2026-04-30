
import os
from datetime import datetime

import torch
from torchvision import transforms
from PIL import Image

import config
from services.cnn_model import GerrymanderingCNN, LABEL_NAMES, load_model


# Deterministic inference transform — no augmentation
_INFER_TRANSFORM = transforms.Compose([
    transforms.Grayscale(num_output_channels=3),   # replicate grayscale → 3ch
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])


class ClassificationService:
    def __init__(self):
        self._device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.model = None

        model_path = os.path.join(config.MODEL_PATH, config.CNN_MODEL_NAME)
        try:
            self.model = load_model(model_path)
            self.model.to(self._device)
            print(f"[ClassificationService] Model loaded from {model_path}")
        except FileNotFoundError:
            print(
                f"[ClassificationService] WARNING: No model weights found at {model_path}.\n"
                "  The server will start, but /api/classify will return 503 until you train.\n"
                "  To train: python backend/scripts/prepare_kkk_data.py && python backend/scripts/train.py"
            )

    def classify_image(self, image_path: str) -> dict:
        start = datetime.now()

        img = Image.open(image_path).convert('L')
        x = _INFER_TRANSFORM(img).unsqueeze(0).to(self._device)  # (1, 3, 224, 224)

        with torch.no_grad():
            logits = self.model(x)

        probs = torch.softmax(logits / config.CNN_TEMPERATURE, dim=1).squeeze()  # shape (2,)
        label_idx = int(probs.argmax().item())

        elapsed_ms = (datetime.now() - start).total_seconds() * 1000

        return {
            'prediction': LABEL_NAMES[label_idx],
            'confidence': round(probs[label_idx].item(), 4),
            'probabilities': {
                'Fair':          round(probs[0].item(), 4),
                'Gerrymandered': round(probs[1].item(), 4),
            },
            'inference_time_ms': round(elapsed_ms, 2),
        }

    def batch_classify(self, image_paths: list[str]) -> list[dict]:
        return [self.classify_image(path) for path in image_paths]
