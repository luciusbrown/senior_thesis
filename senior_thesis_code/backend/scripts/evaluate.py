
import argparse
import os
import sys
from pathlib import Path

import torch
from torchvision import transforms
from PIL import Image

# ---------------------------------------------------------------------------
# Path setup
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
BACKEND_DIR = SCRIPT_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

import config
from services.cnn_model import GerrymanderingCNN, LABEL_NAMES, load_model

MODEL_PATH = os.path.join(config.MODEL_PATH, config.CNN_MODEL_NAME)

# ---------------------------------------------------------------------------
# Inference transform (no augmentation — deterministic)
# ---------------------------------------------------------------------------
INFER_TRANSFORM = transforms.Compose([
    transforms.Grayscale(num_output_channels=3),
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])


def classify_image(model: GerrymanderingCNN, image_path: str, device: torch.device):
    img = Image.open(image_path).convert('L')
    x = INFER_TRANSFORM(img).unsqueeze(0).to(device)
    with torch.no_grad():
        logits = model(x)
    probs = torch.softmax(logits, dim=1).squeeze()
    label_idx = probs.argmax().item()
    return LABEL_NAMES[label_idx], probs[label_idx].item(), probs


def rotation_check(model: GerrymanderingCNN, image_path: str, device: torch.device,
                   n_angles: int = 8) -> None:
    angles = [int(360 * i / n_angles) for i in range(n_angles)]
    img = Image.open(image_path).convert('L')

    print(f"\nRotation invariance check: {os.path.basename(image_path)}")
    print(f"{'Angle':>8}  {'Prediction':>14}  {'P(Fair)':>10}  {'P(Gerrymand.)':>14}")
    print("-" * 52)

    predictions = []
    for angle in angles:
        rotated = img.rotate(angle, expand=True, fillcolor=0)
        x = INFER_TRANSFORM(rotated).unsqueeze(0).to(device)
        with torch.no_grad():
            logits = model(x)
        probs = torch.softmax(logits, dim=1).squeeze()
        pred_idx = probs.argmax().item()
        pred_name = LABEL_NAMES[pred_idx]
        predictions.append(pred_name)
        print(f"{angle:>7}°  {pred_name:>14}  {probs[0].item():>10.4f}  {probs[1].item():>14.4f}")

    unique = set(predictions)
    if len(unique) == 1:
        print(f"\n✓ Consistent prediction at all {n_angles} rotations: {unique.pop()}")
    else:
        print(f"\n✗ Inconsistent predictions across rotations: {unique}")
        print("  Consider training for more epochs or with stronger rotation augmentation.")


def classify_directory(model: GerrymanderingCNN, image_dir: str, device: torch.device) -> None:
    """Classify all PNG images in a directory and print a summary table."""
    paths = sorted(Path(image_dir).glob('*.png'))
    if not paths:
        print(f"No PNG files found in {image_dir}")
        return

    print(f"\nClassifying {len(paths)} images in {image_dir}\n")
    print(f"{'Filename':<20}  {'Prediction':>14}  {'Confidence':>12}  {'P(Fair)':>10}  {'P(Gerrymand.)':>14}")
    print("-" * 76)

    for path in paths:
        label, conf, probs = classify_image(model, str(path), device)
        print(f"{path.name:<20}  {label:>14}  {conf:>12.4f}  "
              f"{probs[0].item():>10.4f}  {probs[1].item():>14.4f}")

    print()


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Run GerrymanderingCNN inference")
    parser.add_argument('--image',       type=str, default=None,
                        help='Path to a single PNG image to classify.')
    parser.add_argument('--image-dir',   type=str, default=None,
                        help='Path to a directory of PNG images to classify.')
    parser.add_argument('--model',       type=str, default=MODEL_PATH,
                        help='Path to model weights .pt file.')
    parser.add_argument('--rotation-check', action='store_true',
                        help='Run rotation invariance diagnostic on --image.')
    parser.add_argument('--no-cuda',     action='store_true')
    args = parser.parse_args()

    if not args.image and not args.image_dir:
        parser.print_help()
        sys.exit(1)

    device = torch.device('cpu' if args.no_cuda or not torch.cuda.is_available() else 'cuda')

    print(f"Loading model from: {args.model}")
    model = load_model(args.model)
    model.to(device)

    if args.image:
        if not os.path.exists(args.image):
            print(f"ERROR: Image not found: {args.image}")
            sys.exit(1)
        label, conf, probs = classify_image(model, args.image, device)
        print(f"\nImage:      {args.image}")
        print(f"Prediction: {label}")
        print(f"Confidence: {conf:.4f}")
        print(f"P(Fair):          {probs[0].item():.4f}")
        print(f"P(Gerrymandered): {probs[1].item():.4f}")

        if args.rotation_check:
            rotation_check(model, args.image, device)

    if args.image_dir:
        classify_directory(model, args.image_dir, device)


if __name__ == '__main__':
    main()
