import torch
import torch.nn as nn
import torchvision.models as models
import os

class SkinLesionClassifier(nn.Module):
    """
    Skin Lesion Classifier model based on ResNet-50.
    Outputs unnormalized logits across 7 dermatoscopic categories (HAM10000).
    Softmax is applied during inference.
    """
    def __init__(self, num_classes=7, pretrained=False):
        super(SkinLesionClassifier, self).__init__()
        self.backbone = models.resnet50(weights=models.ResNet50_Weights.DEFAULT if pretrained else None)
        
        # Replace the final fully connected layer
        num_features = self.backbone.fc.in_features
        self.backbone.fc = nn.Linear(num_features, num_classes)

    def forward(self, x):
        return self.backbone(x)

def get_skin_model(weights_path: str = None) -> tuple:
    """Instantiates the skin lesion classifier and optionally loads weights."""
    model = SkinLesionClassifier(num_classes=7, pretrained=False)
    
    # Target layer for Grad-CAM: final conv layer in ResNet-50 layer4 bottleneck block
    target_layer = model.backbone.layer4[-1].conv3
    
    weights_loaded = False
    if weights_path and os.path.exists(weights_path):
        try:
            model.load_state_dict(torch.load(weights_path, map_location="cpu"), strict=False)
            weights_loaded = True
            print(f"Loaded skin lesion classifier weights from {weights_path}")
        except Exception as e:
            print(f"Could not load weights from {weights_path}: {e}")
    else:
        print(f"Skin lesion weights file not found at '{weights_path}'. Running in uninitialized mode.")
        
    return model, target_layer, weights_loaded

# List of HAM10000 categories and descriptive names
SKIN_CLASSES = [
    "Actinic Keratoses (Bowen's disease)",
    "Basal Cell Carcinoma",
    "Benign Keratosis-like Lesions",
    "Dermatofibroma",
    "Melanoma",
    "Melanocytic Nevi",
    "Vascular Lesions"
]

SKIN_CLASSES_SHORT = [
    "akiec",
    "bcc",
    "bkl",
    "df",
    "mel",
    "nv",
    "vasc"
]
