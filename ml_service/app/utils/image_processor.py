import io
import torch
import torchvision.transforms as transforms
from PIL import Image

# 1. Preprocessing transforms for Chest X-ray (CheXNet DenseNet-121)
# Uses 224x224 center crop with ImageNet standardization
xray_transforms = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

# 2. Preprocessing transforms for Skin Lesions (ResNet-50)
# Preserves peripheral lesion margins without center-cropping
skin_transforms = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

# 3. Preprocessing transforms for Dental Pathologies (ResNet-18)
teeth_transforms = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])

def get_transforms(scan_type: str = "xray"):
    """Returns the domain-appropriate transform pipeline."""
    if scan_type == "skin":
        return skin_transforms
    elif scan_type == "teeth":
        return teeth_transforms
    return xray_transforms

def preprocess_xray_image(image_bytes: bytes) -> torch.Tensor:
    """Preprocess raw chest X-ray image bytes into a PyTorch tensor."""
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    tensor = xray_transforms(image)
    return tensor.unsqueeze(0)  # [1, 3, 224, 224]

def preprocess_skin_image(image_bytes: bytes) -> torch.Tensor:
    """Preprocess raw skin lesion image bytes into a PyTorch tensor."""
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    tensor = skin_transforms(image)
    return tensor.unsqueeze(0)  # [1, 3, 224, 224]

def preprocess_teeth_image(image_bytes: bytes) -> torch.Tensor:
    """Preprocess raw teeth image bytes into a PyTorch tensor."""
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    tensor = teeth_transforms(image)
    return tensor.unsqueeze(0)  # [1, 3, 224, 224]
