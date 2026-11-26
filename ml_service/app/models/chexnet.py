import torch
import torch.nn as nn
import torchvision.models as models
import os

class CheXNet(nn.Module):
    """
    CheXNet-style model based on DenseNet-121.
    Outputs unnormalized logits for 14 thorax diseases.
    Sigmoid is applied during evaluation/inference to prevent
    gradient saturation during Grad-CAM backpropagation.
    """
    def __init__(self, num_classes=14, pretrained=False):
        super(CheXNet, self).__init__()
        self.backbone = models.densenet121(weights=models.DenseNet121_Weights.DEFAULT if pretrained else None)
        
        # Replace the classifier layer with Linear logits
        num_features = self.backbone.classifier.in_features
        self.backbone.classifier = nn.Linear(num_features, num_classes)

    def forward(self, x):
        return self.backbone(x)

def get_chexnet_model(weights_path: str = None) -> tuple:
    """Instantiates CheXNet and optionally loads state dict weights."""
    model = CheXNet(num_classes=14, pretrained=False)
    
    # Target layer for Grad-CAM: final convolutional layer of denseblock4
    target_layer = model.backbone.features.denseblock4.denselayer16.conv2
    
    weights_loaded = False
    if weights_path and os.path.exists(weights_path):
        try:
            state_dict = torch.load(weights_path, map_location="cpu")
            # Handle potential key discrepancies (e.g. classifier.0.weight vs classifier.weight)
            model_dict = model.state_dict()
            cleaned_state = {}
            for k, v in state_dict.items():
                k_clean = k.replace("classifier.0.", "classifier.")
                if k_clean in model_dict and model_dict[k_clean].shape == v.shape:
                    cleaned_state[k_clean] = v
                elif k in model_dict and model_dict[k].shape == v.shape:
                    cleaned_state[k] = v
                    
            model.load_state_dict(cleaned_state, strict=False)
            weights_loaded = True
            print(f"Loaded CheXNet weights from {weights_path}")
        except Exception as e:
            print(f"Could not load weights from {weights_path}: {e}")
    else:
        print(f"CheXNet weights file not found at '{weights_path}'. Running in uninitialized mode.")
        
    return model, target_layer, weights_loaded

# List of NIH ChestX-ray14 class names in correct order
CHEXNET_CLASSES = [
    "Atelectasis",
    "Cardiomegaly",
    "Effusion",
    "Infiltration",
    "Mass",
    "Nodule",
    "Pneumonia",
    "Pneumothorax",
    "Consolidation",
    "Edema",
    "Emphysema",
    "Fibrosis",
    "Pleural_Thickening",
    "Hernia"
]
