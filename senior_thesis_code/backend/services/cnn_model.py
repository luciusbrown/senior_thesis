
import os
import torch
import torch.nn as nn
import torchvision.models as models


# Label mapping used consistently across training, evaluation, and inference
LABEL_NAMES = {0: 'Fair', 1: 'Gerrymandered'}
LABEL_INDICES = {'Fair': 0, 'Gerrymandered': 1}


class GerrymanderingCNN(nn.Module):

    def __init__(self, freeze_backbone: bool = False):
        super().__init__()

        # Load MobileNetV2 with pretrained ImageNet weights
        self.backbone = models.mobilenet_v2(weights=models.MobileNet_V2_Weights.IMAGENET1K_V1)

        if freeze_backbone:
            for param in self.backbone.features.parameters():
                param.requires_grad = False

        # Replace the default 1000-class head with a 2-class head
        # MobileNetV2's classifier is: [Dropout(0.2), Linear(1280, 1000)]
        self.backbone.classifier = nn.Sequential(
            nn.Dropout(p=0.2, inplace=False),
            nn.Linear(in_features=1280, out_features=2),
        )

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.backbone(x)

    def predict_proba(self, x: torch.Tensor) -> torch.Tensor:
        with torch.no_grad():
            return torch.softmax(self.forward(x), dim=1)


def load_model(model_path: str) -> GerrymanderingCNN:
    if not os.path.isfile(model_path):
        raise FileNotFoundError(
            f"Model weights not found at: {model_path}\n"
            "Run `python backend/scripts/train.py` first to train and save the model."
        )

    model = GerrymanderingCNN()
    state_dict = torch.load(model_path, map_location='cpu', weights_only=True)
    model.load_state_dict(state_dict)
    model.eval()
    return model
