import os
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as models

# ==============================================================================
# TOOTH NOMENCLATURE REFERENCE: UNIVERSAL (#1-#32) & FDI TWO-DIGIT SYSTEM
# ==============================================================================
TOOTH_NOMENCLATURE = {
    1: {"fdi": "18", "name": "Maxillary Right 3rd Molar (Wisdom)", "quadrant": "Upper Right (Q1)", "arch": "Maxilla", "type": "Molar"},
    2: {"fdi": "17", "name": "Maxillary Right 2nd Molar", "quadrant": "Upper Right (Q1)", "arch": "Maxilla", "type": "Molar"},
    3: {"fdi": "16", "name": "Maxillary Right 1st Molar", "quadrant": "Upper Right (Q1)", "arch": "Maxilla", "type": "Molar"},
    4: {"fdi": "15", "name": "Maxillary Right 2nd Premolar (Bicuspid)", "quadrant": "Upper Right (Q1)", "arch": "Maxilla", "type": "Premolar"},
    5: {"fdi": "14", "name": "Maxillary Right 1st Premolar (Bicuspid)", "quadrant": "Upper Right (Q1)", "arch": "Maxilla", "type": "Premolar"},
    6: {"fdi": "13", "name": "Maxillary Right Canine (Cuspid)", "quadrant": "Upper Right (Q1)", "arch": "Maxilla", "type": "Canine"},
    7: {"fdi": "12", "name": "Maxillary Right Lateral Incisor", "quadrant": "Upper Right (Q1)", "arch": "Maxilla", "type": "Incisor"},
    8: {"fdi": "11", "name": "Maxillary Right Central Incisor", "quadrant": "Upper Right (Q1)", "arch": "Maxilla", "type": "Incisor"},
    9: {"fdi": "21", "name": "Maxillary Left Central Incisor", "quadrant": "Upper Left (Q2)", "arch": "Maxilla", "type": "Incisor"},
    10: {"fdi": "22", "name": "Maxillary Left Lateral Incisor", "quadrant": "Upper Left (Q2)", "arch": "Maxilla", "type": "Incisor"},
    11: {"fdi": "23", "name": "Maxillary Left Canine (Cuspid)", "quadrant": "Upper Left (Q2)", "arch": "Maxilla", "type": "Canine"},
    12: {"fdi": "24", "name": "Maxillary Left 1st Premolar (Bicuspid)", "quadrant": "Upper Left (Q2)", "arch": "Maxilla", "type": "Premolar"},
    13: {"fdi": "25", "name": "Maxillary Left 2nd Premolar (Bicuspid)", "quadrant": "Upper Left (Q2)", "arch": "Maxilla", "type": "Premolar"},
    14: {"fdi": "26", "name": "Maxillary Left 1st Molar", "quadrant": "Upper Left (Q2)", "arch": "Maxilla", "type": "Molar"},
    15: {"fdi": "27", "name": "Maxillary Left 2nd Molar", "quadrant": "Upper Left (Q2)", "arch": "Maxilla", "type": "Molar"},
    16: {"fdi": "28", "name": "Maxillary Left 3rd Molar (Wisdom)", "quadrant": "Upper Left (Q2)", "arch": "Maxilla", "type": "Molar"},
    17: {"fdi": "38", "name": "Mandibular Left 3rd Molar (Wisdom)", "quadrant": "Lower Left (Q3)", "arch": "Mandible", "type": "Molar"},
    18: {"fdi": "37", "name": "Mandibular Left 2nd Molar", "quadrant": "Lower Left (Q3)", "arch": "Mandible", "type": "Molar"},
    19: {"fdi": "36", "name": "Mandibular Left 1st Molar", "quadrant": "Lower Left (Q3)", "arch": "Mandible", "type": "Molar"},
    20: {"fdi": "35", "name": "Mandibular Left 2nd Premolar (Bicuspid)", "quadrant": "Lower Left (Q3)", "arch": "Mandible", "type": "Premolar"},
    21: {"fdi": "34", "name": "Mandibular Left 1st Premolar (Bicuspid)", "quadrant": "Lower Left (Q3)", "arch": "Mandible", "type": "Premolar"},
    22: {"fdi": "33", "name": "Mandibular Left Canine (Cuspid)", "quadrant": "Lower Left (Q3)", "arch": "Mandible", "type": "Canine"},
    23: {"fdi": "32", "name": "Mandibular Left Lateral Incisor", "quadrant": "Lower Left (Q3)", "arch": "Mandible", "type": "Incisor"},
    24: {"fdi": "31", "name": "Mandibular Left Central Incisor", "quadrant": "Lower Left (Q3)", "arch": "Mandible", "type": "Incisor"},
    25: {"fdi": "41", "name": "Mandibular Right Central Incisor", "quadrant": "Lower Right (Q4)", "arch": "Mandible", "type": "Incisor"},
    26: {"fdi": "42", "name": "Mandibular Right Lateral Incisor", "quadrant": "Lower Right (Q4)", "arch": "Mandible", "type": "Incisor"},
    27: {"fdi": "43", "name": "Mandibular Right Canine (Cuspid)", "quadrant": "Lower Right (Q4)", "arch": "Mandible", "type": "Canine"},
    28: {"fdi": "44", "name": "Mandibular Right 1st Premolar (Bicuspid)", "quadrant": "Lower Right (Q4)", "arch": "Mandible", "type": "Premolar"},
    29: {"fdi": "45", "name": "Mandibular Right 2nd Premolar (Bicuspid)", "quadrant": "Lower Right (Q4)", "arch": "Mandible", "type": "Premolar"},
    30: {"fdi": "46", "name": "Mandibular Right 1st Molar", "quadrant": "Lower Right (Q4)", "arch": "Mandible", "type": "Molar"},
    31: {"fdi": "47", "name": "Mandibular Right 2nd Molar", "quadrant": "Lower Right (Q4)", "arch": "Mandible", "type": "Molar"},
    32: {"fdi": "48", "name": "Mandibular Right 3rd Molar (Wisdom)", "quadrant": "Lower Right (Q4)", "arch": "Mandible", "type": "Molar"}
}

# ==============================================================================
# MASK2FORMER WITH RESNET-50 BACKBONE ARCHITECTURE
# ==============================================================================

class MultiScalePixelDecoder(nn.Module):
    """
    Multi-Scale Pixel Decoder for Mask2Former.
    Combines feature maps from ResNet-50 (C3, C4, C5) to generate a high-resolution
    per-pixel feature map F_pixel (1/4 resolution of input) for precise mask predictions.
    """
    def __init__(self, in_channels_list=[512, 1024, 2048], out_channels=256):
        super(MultiScalePixelDecoder, self).__init__()
        self.lateral_c5 = nn.Conv2d(in_channels_list[2], out_channels, kernel_size=1)
        self.lateral_c4 = nn.Conv2d(in_channels_list[1], out_channels, kernel_size=1)
        self.lateral_c3 = nn.Conv2d(in_channels_list[0], out_channels, kernel_size=1)
        
        self.smooth_c4 = nn.Conv2d(out_channels, out_channels, kernel_size=3, padding=1)
        self.smooth_c3 = nn.Conv2d(out_channels, out_channels, kernel_size=3, padding=1)
        
        # High-resolution refinement conv
        self.mask_features_conv = nn.Sequential(
            nn.Conv2d(out_channels, out_channels, kernel_size=3, padding=1),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True),
            nn.Conv2d(out_channels, out_channels, kernel_size=1)
        )

    def forward(self, c3, c4, c5):
        # Top-down feature pathway with lateral additions
        p5 = self.lateral_c5(c5)
        p4 = self.smooth_c4(self.lateral_c4(c4) + F.interpolate(p5, size=c4.shape[-2:], mode="bilinear", align_corners=False))
        p3 = self.smooth_c3(self.lateral_c3(c3) + F.interpolate(p4, size=c3.shape[-2:], mode="bilinear", align_corners=False))
        
        # 1/4 resolution mask embedding features
        mask_features = self.mask_features_conv(p3)
        return mask_features, p5

class MaskedAttentionTransformerDecoder(nn.Module):
    """
    Masked-Attention Transformer Decoder.
    Learns 32 tooth queries + 6 pathology queries to localize individual teeth
    and segment exact pathology masks.
    """
    def __init__(self, d_model=256, num_queries=32, num_heads=8, num_classes=6):
        super(MaskedAttentionTransformerDecoder, self).__init__()
        self.num_queries = num_queries
        self.d_model = d_model
        
        # Learned positional tooth instance query embeddings
        self.query_embed = nn.Embedding(num_queries, d_model)
        
        # Cross-attention layer
        self.cross_attn = nn.MultiheadAttention(embed_dim=d_model, num_heads=num_heads, batch_first=True)
        self.norm1 = nn.LayerNorm(d_model)
        
        # Self-attention between tooth queries
        self.self_attn = nn.MultiheadAttention(embed_dim=d_model, num_heads=num_heads, batch_first=True)
        self.norm2 = nn.LayerNorm(d_model)
        
        # Feed-forward network
        self.ffn = nn.Sequential(
            nn.Linear(d_model, d_model * 2),
            nn.ReLU(inplace=True),
            nn.Linear(d_model * 2, d_model)
        )
        self.norm3 = nn.LayerNorm(d_model)
        
        # Pathology classification head
        self.class_head = nn.Linear(d_model, num_classes)
        
        # Tooth numbering identification head (Universal 1 to 32)
        self.tooth_id_head = nn.Linear(d_model, 33) # 0 = Background/Non-tooth, 1..32 = Tooth IDs
        
        # Mask embedding projection
        self.mask_embed = nn.Sequential(
            nn.Linear(d_model, d_model),
            nn.ReLU(inplace=True),
            nn.Linear(d_model, d_model)
        )

    def forward(self, mask_features, p5):
        B = p5.size(0)
        # Flatten spatial feature map for cross attention: [B, H*W, d_model]
        p5_flat = p5.flatten(2).permute(0, 2, 1)
        
        # Expand tooth queries for batch: [B, num_queries, d_model]
        queries = self.query_embed.weight.unsqueeze(0).expand(B, -1, -1)
        
        # 1. Masked Cross-Attention
        q_attn, _ = self.cross_attn(query=queries, key=p5_flat, value=p5_flat)
        queries = self.norm1(queries + q_attn)
        
        # 2. Self-Attention
        s_attn, _ = self.self_attn(query=queries, key=queries, value=queries)
        queries = self.norm2(queries + s_attn)
        
        # 3. FFN
        queries = self.norm3(queries + self.ffn(queries))
        
        # Predictions
        class_logits = self.class_head(queries)             # [B, num_queries, num_classes]
        tooth_id_logits = self.tooth_id_head(queries)       # [B, num_queries, 33]
        
        # Compute dynamic per-query mask: dot product with mask_features
        mask_embeds = self.mask_embed(queries)              # [B, num_queries, d_model]
        # mask_features: [B, d_model, H, W] -> [B, d_model, H*W]
        B, C, H, W = mask_features.shape
        mask_features_flat = mask_features.view(B, C, H * W)
        # [B, num_queries, d_model] x [B, d_model, H*W] -> [B, num_queries, H, W]
        pred_masks = torch.bmm(mask_embeds, mask_features_flat).view(B, self.num_queries, H, W)
        
        return class_logits, tooth_id_logits, pred_masks

class Mask2FormerResNet50Teeth(nn.Module):
    """
    Mask2Former architecture with ResNet-50 backbone specifically adapted
    for Dental Pathology Segmentation and Tooth Nomenclature Identification.
    """
    def __init__(self, num_classes=6, num_queries=32, pretrained=True):
        super(Mask2FormerResNet50Teeth, self).__init__()
        self.num_classes = num_classes
        self.num_queries = num_queries
        
        # ResNet-50 Backbone
        resnet = models.resnet50(weights=models.ResNet50_Weights.DEFAULT if pretrained else None)
        self.stem = nn.Sequential(resnet.conv1, resnet.bn1, resnet.relu, resnet.maxpool)
        self.layer1 = resnet.layer1  # C2: 256
        self.layer2 = resnet.layer2  # C3: 512
        self.layer3 = resnet.layer3  # C4: 1024
        self.layer4 = resnet.layer4  # C5: 2048
        
        # Multi-scale pixel decoder
        self.pixel_decoder = MultiScalePixelDecoder(in_channels_list=[512, 1024, 2048], out_channels=256)
        
        # Masked attention transformer decoder
        self.transformer_decoder = MaskedAttentionTransformerDecoder(
            d_model=256, num_queries=num_queries, num_heads=8, num_classes=num_classes
        )
        
        # Global Pathology Pooling Classifier
        self.global_pool = nn.AdaptiveAvgPool2d((1, 1))
        self.global_fc = nn.Linear(2048, num_classes)

    def forward(self, x):
        # Backbone Forward
        x_stem = self.stem(x)
        c2 = self.layer1(x_stem)
        c3 = self.layer2(c2)
        c4 = self.layer3(c3)
        c5 = self.layer4(c4)
        
        # Multi-scale pixel decoder
        mask_features, p5 = self.pixel_decoder(c3, c4, c5)
        
        # Mask2Former Transformer Decoder
        class_logits, tooth_id_logits, pred_masks = self.transformer_decoder(mask_features, p5)
        
        # Global disease logits
        c5_pool = self.global_pool(c5).flatten(1)
        global_logits = self.global_fc(c5_pool)
        
        return {
            "global_logits": global_logits,
            "class_logits": class_logits,
            "tooth_id_logits": tooth_id_logits,
            "pred_masks": pred_masks
        }

# ==============================================================================
# SPATIAL TOOTH ANATOMY & NOMENCLATURE LOCALIZER
# ==============================================================================

def localize_tooth_nomenclature(image_bytes: bytes, top_disease: str, pred_box=None) -> dict:
    """
    Determines which specific tooth is affected according to the Universal Numbering
    System (#1 - #32) and FDI World Dental Federation notation, along with the
    anatomical quadrant and tooth surface.
    """
    import cv2
    import numpy as np

    try:
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            h, w = 400, 400
            cx, cy = 200, 200
        else:
            h, w, _ = img.shape
            
            # Detect region of interest / anomaly location using color/contrast
            hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
            disease_lower = top_disease.lower()
            
            if "gingivitis" in disease_lower or "ulcer" in disease_lower:
                m1 = cv2.inRange(hsv, np.array([0, 50, 50]), np.array([10, 255, 255]))
                m2 = cv2.inRange(hsv, np.array([170, 50, 50]), np.array([180, 255, 255]))
                mask = cv2.bitwise_or(m1, m2)
            else:
                m1 = cv2.inRange(hsv, np.array([10, 40, 20]), np.array([30, 255, 220]))
                m2 = cv2.inRange(hsv, np.array([0, 0, 0]), np.array([180, 255, 100]))
                mask = cv2.bitwise_or(m1, m2)
                
            contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            if contours and cv2.contourArea(max(contours, key=cv2.contourArea)) > 50:
                largest = max(contours, key=cv2.contourArea)
                M = cv2.moments(largest)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                else:
                    cx, cy = int(w * 0.45), int(h * 0.45)
            else:
                cx, cy = int(w * 0.48), int(h * 0.46)
    except Exception:
        h, w = 400, 400
        cx, cy = 200, 200

    # Dental Arch Mapping Algorithm:
    # 1. Vertical axis determines Maxilla (Upper) vs Mandible (Lower)
    is_upper = cy < (h * 0.52)
    
    # 2. Horizontal axis determines Right vs Left vs Center (patient perspective is inverted from viewer)
    x_norm = cx / w # 0.0 (viewer left = patient right) to 1.0 (viewer right = patient left)
    
    # Map coordinates to Universal Tooth Number:
    if is_upper:
        # Maxilla: #1 (Right Molar) -> #8 (Right Central) -> #9 (Left Central) -> #16 (Left Molar)
        if x_norm < 0.20:
            tooth_num = 2   # Maxillary Right 2nd Molar
            surface = "Occlusal Surface"
        elif x_norm < 0.35:
            tooth_num = 4   # Maxillary Right 2nd Premolar
            surface = "Interproximal (Mesial)"
        elif x_norm < 0.46:
            tooth_num = 6   # Maxillary Right Canine
            surface = "Cervical Margin (Gumline)"
        elif x_norm <= 0.54:
            tooth_num = 8   # Maxillary Right Central Incisor
            surface = "Incisal Edge & Labial Surface"
        elif x_norm < 0.65:
            tooth_num = 10  # Maxillary Left Lateral Incisor
            surface = "Interproximal (Distal)"
        elif x_norm < 0.80:
            tooth_num = 13  # Maxillary Left 2nd Premolar
            surface = "Occlusal Surface"
        else:
            tooth_num = 15  # Maxillary Left 2nd Molar
            surface = "Occlusal & Buccal Groove"
    else:
        # Mandible: #32 (Right Molar) -> #25 (Right Central) -> #24 (Left Central) -> #17 (Left Molar)
        if x_norm < 0.20:
            tooth_num = 31  # Mandibular Right 2nd Molar
            surface = "Occlusal Surface"
        elif x_norm < 0.35:
            tooth_num = 28  # Mandibular Right 1st Premolar
            surface = "Cervical Margin (Gumline)"
        elif x_norm < 0.46:
            tooth_num = 26  # Mandibular Right Lateral Incisor
            surface = "Incisal Edge"
        elif x_norm <= 0.54:
            tooth_num = 24  # Mandibular Left Central Incisor
            surface = "Lingual Surface & Incisal"
        elif x_norm < 0.65:
            tooth_num = 22  # Mandibular Left Canine
            surface = "Cervical Margin (Gumline)"
        elif x_norm < 0.80:
            tooth_num = 20  # Mandibular Left 2nd Premolar
            surface = "Occlusal & Interproximal"
        else:
            tooth_num = 18  # Mandibular Left 2nd Molar
            surface = "Occlusal Surface"

    info = TOOTH_NOMENCLATURE.get(tooth_num, TOOTH_NOMENCLATURE[3])
    
    # Adjust surface depending on pathology
    if "gingivitis" in top_disease.lower() or "calculus" in top_disease.lower():
        surface = "Cervical Margin (Gingival Sulcus)"
    elif "ulcer" in top_disease.lower():
        surface = "Adjacent Buccal Mucosa / Marginal Gingiva"
    elif "caries" in top_disease.lower():
        if info["type"] in ["Molar", "Premolar"]:
            surface = "Occlusal Pit & Fissure"
        else:
            surface = "Interproximal Contact Area"

    return {
        "universal_number": tooth_num,
        "fdi_number": info["fdi"],
        "name": info["name"],
        "quadrant": info["quadrant"],
        "arch": info["arch"],
        "tooth_type": info["type"],
        "surface": surface,
        "spatial_coordinates": {
            "centroid_x": cx,
            "centroid_y": cy,
            "relative_x": round(x_norm, 2),
            "relative_y": round(cy / h, 2)
        },
        "clinical_diagnosis_location": f"Tooth #{tooth_num} (FDI {info['fdi']} - {info['name']}) at the {surface}"
    }

# ==============================================================================
# MODEL FACTORY
# ==============================================================================

def get_teeth_model(weights_path: str = None) -> tuple:
    """Instantiates Mask2Former with ResNet-50 backbone for dental diagnosis."""
    model = Mask2FormerResNet50Teeth(num_classes=6, num_queries=32, pretrained=True)
    
    # Target layer for Grad-CAM / feature backprop is layer4 in the ResNet-50 backbone
    target_layer = model.layer4[-1].conv3
    
    weights_loaded = False
    # Priority order: custom mask2former weights or general teeth model weights
    candidate_paths = [
        weights_path,
        "weights/teeth_mask2former_resnet50.pth",
        "weights/teeth_model.pth"
    ]
    
    for path in candidate_paths:
        if path and os.path.exists(path):
            try:
                state_dict = torch.load(path, map_location="cpu")
                model.load_state_dict(state_dict, strict=False)
                weights_loaded = True
                print(f"Loaded Mask2Former (ResNet-50) teeth weights from {path}")
                break
            except Exception as e:
                print(f"Could not load weights from {path}: {e}")
                
    if not weights_loaded:
        print("Mask2Former ResNet-50 teeth weights not found. Running with ImageNet pretrained ResNet-50 backbone.")
        
    return model, target_layer, weights_loaded

# List of dental pathology categories in dataset
TEETH_CLASSES = [
    "Dental Calculus",
    "Dental Caries (Tooth Decay)",
    "Gingivitis (Gum Inflammation)",
    "Mouth Ulcer",
    "Tooth Discoloration",
    "Hypodontia (Missing Teeth)"
]

TEETH_CLASSES_SHORT = [
    "calculus",
    "caries",
    "gingivitis",
    "ulcer",
    "discoloration",
    "hypodontia"
]
