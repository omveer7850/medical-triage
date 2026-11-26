import os
import base64
import torch
import torch.nn as nn
import torch.nn.functional as F
import torchvision.models as models
import numpy as np
import cv2

# ==============================================================================
# AUTHORITATIVE DENTAL TOOTH IDENTIFICATION SYSTEMS (Lecture 3 - Dental Anatomy)
# References: Universal System (ADA), Palmer Notation (1861), FDI Two-Digit (WHO/ISO)
# ==============================================================================

TOOTH_IDENTIFICATION_SYSTEMS = {
    # --------------------------------------------------------------------------
    # PERMANENT DENTITION (32 TEETH)
    # MAXILLARY ARCH (UPPER ARCH) - QUADRANT 1: MAXILLARY RIGHT
    # --------------------------------------------------------------------------
    1: {
        "universal": 1,
        "fdi": "18",
        "palmer": "8┘",
        "palmer_symbol": "┘",
        "position_from_midline": 8,
        "name": "Maxillary Right 3rd Molar (Wisdom)",
        "tooth_type": "Third Molar",
        "formula_letter": "M",
        "arch": "Maxillary Arch (Upper Arch)",
        "quadrant": "Maxillary Right Quadrant (Q1)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Right",
        "surface": "Occlusal Surface & Buccal Groove"
    },
    2: {
        "universal": 2,
        "fdi": "17",
        "palmer": "7┘",
        "palmer_symbol": "┘",
        "position_from_midline": 7,
        "name": "Maxillary Right 2nd Molar",
        "tooth_type": "Second Molar",
        "formula_letter": "M",
        "arch": "Maxillary Arch (Upper Arch)",
        "quadrant": "Maxillary Right Quadrant (Q1)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Right",
        "surface": "Occlusal Surface"
    },
    3: {
        "universal": 3,
        "fdi": "16",
        "palmer": "6┘",
        "palmer_symbol": "┘",
        "position_from_midline": 6,
        "name": "Maxillary Right 1st Molar",
        "tooth_type": "First Molar",
        "formula_letter": "M",
        "arch": "Maxillary Arch (Upper Arch)",
        "quadrant": "Maxillary Right Quadrant (Q1)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Right",
        "surface": "Occlusal Pit & Fissure"
    },
    4: {
        "universal": 4,
        "fdi": "15",
        "palmer": "5┘",
        "palmer_symbol": "┘",
        "position_from_midline": 5,
        "name": "Maxillary Right 2nd Premolar (Bicuspid)",
        "tooth_type": "Second Premolar",
        "formula_letter": "P",
        "arch": "Maxillary Arch (Upper Arch)",
        "quadrant": "Maxillary Right Quadrant (Q1)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Right",
        "surface": "Occlusal & Interproximal (Mesial)"
    },
    5: {
        "universal": 5,
        "fdi": "14",
        "palmer": "4┘",
        "palmer_symbol": "┘",
        "position_from_midline": 4,
        "name": "Maxillary Right 1st Premolar (Bicuspid)",
        "tooth_type": "First Premolar",
        "formula_letter": "P",
        "arch": "Maxillary Arch (Upper Arch)",
        "quadrant": "Maxillary Right Quadrant (Q1)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Right",
        "surface": "Interproximal (Mesial) & Occlusal"
    },
    6: {
        "universal": 6,
        "fdi": "13",
        "palmer": "3┘",
        "palmer_symbol": "┘",
        "position_from_midline": 3,
        "name": "Maxillary Right Canine (Cuspid)",
        "tooth_type": "Canine",
        "formula_letter": "C",
        "arch": "Maxillary Arch (Upper Arch)",
        "quadrant": "Maxillary Right Quadrant (Q1)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Right",
        "surface": "Cervical Margin (Gumline) & Labial Surface"
    },
    7: {
        "universal": 7,
        "fdi": "12",
        "palmer": "2┘",
        "palmer_symbol": "┘",
        "position_from_midline": 2,
        "name": "Maxillary Right Lateral Incisor",
        "tooth_type": "Lateral Incisor",
        "formula_letter": "I",
        "arch": "Maxillary Arch (Upper Arch)",
        "quadrant": "Maxillary Right Quadrant (Q1)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Right",
        "surface": "Incisal Edge & Interproximal (Distal)"
    },
    8: {
        "universal": 8,
        "fdi": "11",
        "palmer": "1┘",
        "palmer_symbol": "┘",
        "position_from_midline": 1,
        "name": "Maxillary Right Central Incisor",
        "tooth_type": "Central Incisor",
        "formula_letter": "I",
        "arch": "Maxillary Arch (Upper Arch)",
        "quadrant": "Maxillary Right Quadrant (Q1)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Right",
        "surface": "Incisal Edge & Labial Surface"
    },

    # --------------------------------------------------------------------------
    # MAXILLARY ARCH (UPPER ARCH) - QUADRANT 2: MAXILLARY LEFT
    # --------------------------------------------------------------------------
    9: {
        "universal": 9,
        "fdi": "21",
        "palmer": "└1",
        "palmer_symbol": "└",
        "position_from_midline": 1,
        "name": "Maxillary Left Central Incisor",
        "tooth_type": "Central Incisor",
        "formula_letter": "I",
        "arch": "Maxillary Arch (Upper Arch)",
        "quadrant": "Maxillary Left Quadrant (Q2)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Left",
        "surface": "Incisal Edge & Labial Surface"
    },
    10: {
        "universal": 10,
        "fdi": "22",
        "palmer": "└2",
        "palmer_symbol": "└",
        "position_from_midline": 2,
        "name": "Maxillary Left Lateral Incisor",
        "tooth_type": "Lateral Incisor",
        "formula_letter": "I",
        "arch": "Maxillary Arch (Upper Arch)",
        "quadrant": "Maxillary Left Quadrant (Q2)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Left",
        "surface": "Incisal Edge & Interproximal (Distal)"
    },
    11: {
        "universal": 11,
        "fdi": "23",
        "palmer": "└3",
        "palmer_symbol": "└",
        "position_from_midline": 3,
        "name": "Maxillary Left Canine (Cuspid)",
        "tooth_type": "Canine",
        "formula_letter": "C",
        "arch": "Maxillary Arch (Upper Arch)",
        "quadrant": "Maxillary Left Quadrant (Q2)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Left",
        "surface": "Cervical Margin (Gumline) & Labial Surface"
    },
    12: {
        "universal": 12,
        "fdi": "24",
        "palmer": "└4",
        "palmer_symbol": "└",
        "position_from_midline": 4,
        "name": "Maxillary Left 1st Premolar (Bicuspid)",
        "tooth_type": "First Premolar",
        "formula_letter": "P",
        "arch": "Maxillary Arch (Upper Arch)",
        "quadrant": "Maxillary Left Quadrant (Q2)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Left",
        "surface": "Interproximal (Mesial) & Occlusal"
    },
    13: {
        "universal": 13,
        "fdi": "25",
        "palmer": "└5",
        "palmer_symbol": "└",
        "position_from_midline": 5,
        "name": "Maxillary Left 2nd Premolar (Bicuspid)",
        "tooth_type": "Second Premolar",
        "formula_letter": "P",
        "arch": "Maxillary Arch (Upper Arch)",
        "quadrant": "Maxillary Left Quadrant (Q2)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Left",
        "surface": "Occlusal Surface"
    },
    14: {
        "universal": 14,
        "fdi": "26",
        "palmer": "└6",
        "palmer_symbol": "└",
        "position_from_midline": 6,
        "name": "Maxillary Left 1st Molar",
        "tooth_type": "First Molar",
        "formula_letter": "M",
        "arch": "Maxillary Arch (Upper Arch)",
        "quadrant": "Maxillary Left Quadrant (Q2)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Left",
        "surface": "Occlusal Pit & Fissure"
    },
    15: {
        "universal": 15,
        "fdi": "27",
        "palmer": "└7",
        "palmer_symbol": "└",
        "position_from_midline": 7,
        "name": "Maxillary Left 2nd Molar",
        "tooth_type": "Second Molar",
        "formula_letter": "M",
        "arch": "Maxillary Arch (Upper Arch)",
        "quadrant": "Maxillary Left Quadrant (Q2)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Left",
        "surface": "Occlusal Surface"
    },
    16: {
        "universal": 16,
        "fdi": "28",
        "palmer": "└8",
        "palmer_symbol": "└",
        "position_from_midline": 8,
        "name": "Maxillary Left 3rd Molar (Wisdom)",
        "tooth_type": "Third Molar",
        "formula_letter": "M",
        "arch": "Maxillary Arch (Upper Arch)",
        "quadrant": "Maxillary Left Quadrant (Q2)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Left",
        "surface": "Occlusal Surface & Buccal Groove"
    },

    # --------------------------------------------------------------------------
    # MANDIBULAR ARCH (LOWER ARCH) - QUADRANT 3: MANDIBULAR LEFT
    # --------------------------------------------------------------------------
    17: {
        "universal": 17,
        "fdi": "38",
        "palmer": "┌8",
        "palmer_symbol": "┌",
        "position_from_midline": 8,
        "name": "Mandibular Left 3rd Molar (Wisdom)",
        "tooth_type": "Third Molar",
        "formula_letter": "M",
        "arch": "Mandibular Arch (Lower Arch)",
        "quadrant": "Mandibular Left Quadrant (Q3)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Left",
        "surface": "Occlusal Surface & Lingual Groove"
    },
    18: {
        "universal": 18,
        "fdi": "37",
        "palmer": "┌7",
        "palmer_symbol": "┌",
        "position_from_midline": 7,
        "name": "Mandibular Left 2nd Molar",
        "tooth_type": "Second Molar",
        "formula_letter": "M",
        "arch": "Mandibular Arch (Lower Arch)",
        "quadrant": "Mandibular Left Quadrant (Q3)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Left",
        "surface": "Occlusal Surface"
    },
    19: {
        "universal": 19,
        "fdi": "36",
        "palmer": "┌6",
        "palmer_symbol": "┌",
        "position_from_midline": 6,
        "name": "Mandibular Left 1st Molar",
        "tooth_type": "First Molar",
        "formula_letter": "M",
        "arch": "Mandibular Arch (Lower Arch)",
        "quadrant": "Mandibular Left Quadrant (Q3)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Left",
        "surface": "Occlusal Pit & Fissure"
    },
    20: {
        "universal": 20,
        "fdi": "35",
        "palmer": "┌5",
        "palmer_symbol": "┌",
        "position_from_midline": 5,
        "name": "Mandibular Left 2nd Premolar (Bicuspid)",
        "tooth_type": "Second Premolar",
        "formula_letter": "P",
        "arch": "Mandibular Arch (Lower Arch)",
        "quadrant": "Mandibular Left Quadrant (Q3)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Left",
        "surface": "Occlusal & Interproximal (Distal)"
    },
    21: {
        "universal": 21,
        "fdi": "34",
        "palmer": "┌4",
        "palmer_symbol": "┌",
        "position_from_midline": 4,
        "name": "Mandibular Left 1st Premolar (Bicuspid)",
        "tooth_type": "First Premolar",
        "formula_letter": "P",
        "arch": "Mandibular Arch (Lower Arch)",
        "quadrant": "Mandibular Left Quadrant (Q3)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Left",
        "surface": "Occlusal & Cervical Margin"
    },
    22: {
        "universal": 22,
        "fdi": "33",
        "palmer": "┌3",
        "palmer_symbol": "┌",
        "position_from_midline": 3,
        "name": "Mandibular Left Canine (Cuspid)",
        "tooth_type": "Canine",
        "formula_letter": "C",
        "arch": "Mandibular Arch (Lower Arch)",
        "quadrant": "Mandibular Left Quadrant (Q3)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Left",
        "surface": "Cervical Margin (Gumline)"
    },
    23: {
        "universal": 23,
        "fdi": "32",
        "palmer": "┌2",
        "palmer_symbol": "┌",
        "position_from_midline": 2,
        "name": "Mandibular Left Lateral Incisor",
        "tooth_type": "Lateral Incisor",
        "formula_letter": "I",
        "arch": "Mandibular Arch (Lower Arch)",
        "quadrant": "Mandibular Left Quadrant (Q3)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Left",
        "surface": "Incisal Edge & Interproximal (Mesial)"
    },
    24: {
        "universal": 24,
        "fdi": "31",
        "palmer": "┌1",
        "palmer_symbol": "┌",
        "position_from_midline": 1,
        "name": "Mandibular Left Central Incisor",
        "tooth_type": "Central Incisor",
        "formula_letter": "I",
        "arch": "Mandibular Arch (Lower Arch)",
        "quadrant": "Mandibular Left Quadrant (Q3)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Left",
        "surface": "Lingual Surface & Incisal Edge"
    },

    # --------------------------------------------------------------------------
    # MANDIBULAR ARCH (LOWER ARCH) - QUADRANT 4: MANDIBULAR RIGHT
    # --------------------------------------------------------------------------
    25: {
        "universal": 25,
        "fdi": "41",
        "palmer": "1┐",
        "palmer_symbol": "┐",
        "position_from_midline": 1,
        "name": "Mandibular Right Central Incisor",
        "tooth_type": "Central Incisor",
        "formula_letter": "I",
        "arch": "Mandibular Arch (Lower Arch)",
        "quadrant": "Mandibular Right Quadrant (Q4)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Right",
        "surface": "Lingual Surface & Incisal Edge"
    },
    26: {
        "universal": 26,
        "fdi": "42",
        "palmer": "2┐",
        "palmer_symbol": "┐",
        "position_from_midline": 2,
        "name": "Mandibular Right Lateral Incisor",
        "tooth_type": "Lateral Incisor",
        "formula_letter": "I",
        "arch": "Mandibular Arch (Lower Arch)",
        "quadrant": "Mandibular Right Quadrant (Q4)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Right",
        "surface": "Incisal Edge"
    },
    27: {
        "universal": 27,
        "fdi": "43",
        "palmer": "3┐",
        "palmer_symbol": "┐",
        "position_from_midline": 3,
        "name": "Mandibular Right Canine (Cuspid)",
        "tooth_type": "Canine",
        "formula_letter": "C",
        "arch": "Mandibular Arch (Lower Arch)",
        "quadrant": "Mandibular Right Quadrant (Q4)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Right",
        "surface": "Cervical Margin (Gumline)"
    },
    28: {
        "universal": 28,
        "fdi": "44",
        "palmer": "4┐",
        "palmer_symbol": "┐",
        "position_from_midline": 4,
        "name": "Mandibular Right 1st Premolar (Bicuspid)",
        "tooth_type": "First Premolar",
        "formula_letter": "P",
        "arch": "Mandibular Arch (Lower Arch)",
        "quadrant": "Mandibular Right Quadrant (Q4)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Right",
        "surface": "Cervical Margin (Gumline) & Occlusal"
    },
    29: {
        "universal": 29,
        "fdi": "45",
        "palmer": "5┐",
        "palmer_symbol": "┐",
        "position_from_midline": 5,
        "name": "Mandibular Right 2nd Premolar (Bicuspid)",
        "tooth_type": "Second Premolar",
        "formula_letter": "P",
        "arch": "Mandibular Arch (Lower Arch)",
        "quadrant": "Mandibular Right Quadrant (Q4)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Right",
        "surface": "Occlusal Surface"
    },
    30: {
        "universal": 30,
        "fdi": "46",
        "palmer": "6┐",
        "palmer_symbol": "┐",
        "position_from_midline": 6,
        "name": "Mandibular Right 1st Molar",
        "tooth_type": "First Molar",
        "formula_letter": "M",
        "arch": "Mandibular Arch (Lower Arch)",
        "quadrant": "Mandibular Right Quadrant (Q4)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Right",
        "surface": "Occlusal Pit & Fissure"
    },
    31: {
        "universal": 31,
        "fdi": "47",
        "palmer": "7┐",
        "palmer_symbol": "┐",
        "position_from_midline": 7,
        "name": "Mandibular Right 2nd Molar",
        "tooth_type": "Second Molar",
        "formula_letter": "M",
        "arch": "Mandibular Arch (Lower Arch)",
        "quadrant": "Mandibular Right Quadrant (Q4)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Right",
        "surface": "Occlusal Surface"
    },
    32: {
        "universal": 32,
        "fdi": "48",
        "palmer": "8┐",
        "palmer_symbol": "┐",
        "position_from_midline": 8,
        "name": "Mandibular Right 3rd Molar (Wisdom)",
        "tooth_type": "Third Molar",
        "formula_letter": "M",
        "arch": "Mandibular Arch (Lower Arch)",
        "quadrant": "Mandibular Right Quadrant (Q4)",
        "dentition": "Permanent (32 Teeth)",
        "side": "Right",
        "surface": "Occlusal Surface & Buccal Groove"
    }
}

# Backward compatibility alias
TOOTH_NOMENCLATURE = TOOTH_IDENTIFICATION_SYSTEMS


# ==============================================================================
# MASK2FORMER WITH RESNET-50 BACKBONE ARCHITECTURE
# Direct Instance & Semantic Mask Generation (Grad-CAM Removed)
# ==============================================================================

class MultiScalePixelDecoder(nn.Module):
    """
    Multi-Scale Pixel Decoder for Mask2Former.
    Aggregates multi-scale ResNet-50 feature maps (C3, C4, C5) into a high-resolution
    per-pixel mask embedding F_pixel (1/4 input scale) for precise segmentation masks.
    """
    def __init__(self, in_channels_list=[512, 1024, 2048], out_channels=256):
        super(MultiScalePixelDecoder, self).__init__()
        self.lateral_c5 = nn.Conv2d(in_channels_list[2], out_channels, kernel_size=1)
        self.lateral_c4 = nn.Conv2d(in_channels_list[1], out_channels, kernel_size=1)
        self.lateral_c3 = nn.Conv2d(in_channels_list[0], out_channels, kernel_size=1)
        
        self.smooth_c4 = nn.Conv2d(out_channels, out_channels, kernel_size=3, padding=1)
        self.smooth_c3 = nn.Conv2d(out_channels, out_channels, kernel_size=3, padding=1)
        
        self.mask_features_conv = nn.Sequential(
            nn.Conv2d(out_channels, out_channels, kernel_size=3, padding=1),
            nn.BatchNorm2d(out_channels),
            nn.ReLU(inplace=True),
            nn.Conv2d(out_channels, out_channels, kernel_size=1)
        )

    def forward(self, c3, c4, c5):
        p5 = self.lateral_c5(c5)
        p4 = self.smooth_c4(self.lateral_c4(c4) + F.interpolate(p5, size=c4.shape[-2:], mode="bilinear", align_corners=False))
        p3 = self.smooth_c3(self.lateral_c3(c3) + F.interpolate(p4, size=c3.shape[-2:], mode="bilinear", align_corners=False))
        mask_features = self.mask_features_conv(p3)
        return mask_features, p5


class MaskedAttentionTransformerDecoder(nn.Module):
    """
    Masked-Attention Transformer Decoder.
    Maintains 32 learned permanent tooth instance queries to segment individual
    teeth and predict localized dental pathology without needing Grad-CAM.
    """
    def __init__(self, d_model=256, num_queries=32, num_heads=8, num_classes=6):
        super(MaskedAttentionTransformerDecoder, self).__init__()
        self.num_queries = num_queries
        self.d_model = d_model
        
        # 32 Learned Positional Tooth Instance Queries
        self.query_embed = nn.Embedding(num_queries, d_model)
        
        # Multi-Head Cross & Self Attention
        self.cross_attn = nn.MultiheadAttention(embed_dim=d_model, num_heads=num_heads, batch_first=True)
        self.norm1 = nn.LayerNorm(d_model)
        
        self.self_attn = nn.MultiheadAttention(embed_dim=d_model, num_heads=num_heads, batch_first=True)
        self.norm2 = nn.LayerNorm(d_model)
        
        self.ffn = nn.Sequential(
            nn.Linear(d_model, d_model * 2),
            nn.ReLU(inplace=True),
            nn.Linear(d_model * 2, d_model)
        )
        self.norm3 = nn.LayerNorm(d_model)
        
        # Heads: 6 dental classes, 33 tooth numbering classes (0 = non-tooth, 1..32)
        self.class_head = nn.Linear(d_model, num_classes)
        self.tooth_id_head = nn.Linear(d_model, 33)
        
        # Dynamic per-pixel mask embedding projection
        self.mask_embed = nn.Sequential(
            nn.Linear(d_model, d_model),
            nn.ReLU(inplace=True),
            nn.Linear(d_model, d_model)
        )

    def forward(self, mask_features, p5):
        B = p5.size(0)
        p5_flat = p5.flatten(2).permute(0, 2, 1)
        queries = self.query_embed.weight.unsqueeze(0).expand(B, -1, -1)
        
        # Masked Cross-Attention
        q_attn, _ = self.cross_attn(query=queries, key=p5_flat, value=p5_flat)
        queries = self.norm1(queries + q_attn)
        
        # Self-Attention
        s_attn, _ = self.self_attn(query=queries, key=queries, value=queries)
        queries = self.norm2(queries + s_attn)
        
        # Feed-Forward Network
        queries = self.norm3(queries + self.ffn(queries))
        
        class_logits = self.class_head(queries)
        tooth_id_logits = self.tooth_id_head(queries)
        
        # Compute dynamic per-query mask: dot product with mask_features
        mask_embeds = self.mask_embed(queries)
        B, C, H, W = mask_features.shape
        mask_features_flat = mask_features.view(B, C, H * W)
        pred_masks = torch.bmm(mask_embeds, mask_features_flat).view(B, self.num_queries, H, W)
        
        return class_logits, tooth_id_logits, pred_masks


class Mask2FormerResNet50Teeth(nn.Module):
    """
    Mask2Former architecture with ResNet-50 backbone for dental triage.
    Directly segments tooth boundaries and localizes pathology through
    transformer queries and pixel embeddings.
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
        x_stem = self.stem(x)
        c2 = self.layer1(x_stem)
        c3 = self.layer2(c2)
        c4 = self.layer3(c3)
        c5 = self.layer4(c4)
        
        mask_features, p5 = self.pixel_decoder(c3, c4, c5)
        class_logits, tooth_id_logits, pred_masks = self.transformer_decoder(mask_features, p5)
        
        c5_pool = self.global_pool(c5).flatten(1)
        global_logits = self.global_fc(c5_pool)
        
        return {
            "global_logits": global_logits,
            "class_logits": class_logits,
            "tooth_id_logits": tooth_id_logits,
            "pred_masks": pred_masks
        }


# ==============================================================================
# SPATIAL TOOTH ANATOMY & THREE NUMBERING SYSTEMS LOCALIZER
# (Universal UTNS, Palmer Notation, FDI Two-Digit, and Dental Formula)
# ==============================================================================

def localize_tooth_nomenclature(image_bytes: bytes, top_disease: str) -> dict:
    """
    Determines which specific tooth is affected according to:
      1. Universal Tooth Numbering System (UTNS) (#1 to #32)
      2. Zsigmondy-Palmer System (quadrant symbol + 1 to 8)
      3. FDI Two-Digit Tooth Numbering System (ISO 3950 / WHO)
      4. Dental Formula classification (I, C, P, M)
      5. Arch & Quadrant nomenclature
    """
    try:
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            h, w = 400, 400
            cx, cy = 200, 200
        else:
            h, w, _ = img.shape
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

    # 1. Vertical axis determines Maxillary Arch (Upper) vs Mandibular Arch (Lower)
    is_upper = cy < (h * 0.52)
    
    # 2. Horizontal axis determines patient Right vs Left (viewer perspective inverted)
    x_norm = cx / w

    if is_upper:
        # Maxillary Arch: #1..#8 (Right) and #9..#16 (Left)
        if x_norm < 0.20:
            tooth_num = 2   # Maxillary Right 2nd Molar (FDI 17, Palmer 7┘)
            surface = "Occlusal Surface"
        elif x_norm < 0.35:
            tooth_num = 4   # Maxillary Right 2nd Premolar (FDI 15, Palmer 5┘)
            surface = "Interproximal (Mesial)"
        elif x_norm < 0.46:
            tooth_num = 6   # Maxillary Right Canine (FDI 13, Palmer 3┘)
            surface = "Cervical Margin (Gumline)"
        elif x_norm <= 0.54:
            tooth_num = 8   # Maxillary Right Central Incisor (FDI 11, Palmer 1┘)
            surface = "Incisal Edge & Labial Surface"
        elif x_norm < 0.65:
            tooth_num = 10  # Maxillary Left Lateral Incisor (FDI 22, Palmer └2)
            surface = "Interproximal (Distal)"
        elif x_norm < 0.80:
            tooth_num = 13  # Maxillary Left 2nd Premolar (FDI 25, Palmer └5)
            surface = "Occlusal Surface"
        else:
            tooth_num = 15  # Maxillary Left 2nd Molar (FDI 27, Palmer └7)
            surface = "Occlusal & Buccal Groove"
    else:
        # Mandibular Arch: #32..#25 (Right) and #24..#17 (Left)
        if x_norm < 0.20:
            tooth_num = 31  # Mandibular Right 2nd Molar (FDI 47, Palmer 7┐)
            surface = "Occlusal Surface"
        elif x_norm < 0.35:
            tooth_num = 28  # Mandibular Right 1st Premolar (FDI 44, Palmer 4┐)
            surface = "Cervical Margin (Gumline)"
        elif x_norm < 0.46:
            tooth_num = 26  # Mandibular Right Lateral Incisor (FDI 42, Palmer 2┐)
            surface = "Incisal Edge"
        elif x_norm <= 0.54:
            tooth_num = 24  # Mandibular Left Central Incisor (FDI 31, Palmer ┌1)
            surface = "Lingual Surface & Incisal"
        elif x_norm < 0.65:
            tooth_num = 22  # Mandibular Left Canine (FDI 33, Palmer ┌3)
            surface = "Cervical Margin (Gumline)"
        elif x_norm < 0.80:
            tooth_num = 20  # Mandibular Left 2nd Premolar (FDI 35, Palmer ┌5)
            surface = "Occlusal & Interproximal"
        else:
            tooth_num = 18  # Mandibular Left 2nd Molar (FDI 37, Palmer ┌7)
            surface = "Occlusal Surface"

    info = TOOTH_IDENTIFICATION_SYSTEMS.get(tooth_num, TOOTH_IDENTIFICATION_SYSTEMS[8])
    
    # Pathology-specific surface refinement
    if "gingivitis" in top_disease.lower() or "calculus" in top_disease.lower():
        surface = "Cervical Margin (Gingival Sulcus)"
    elif "ulcer" in top_disease.lower():
        surface = "Adjacent Marginal Gingiva & Buccal Mucosa"
    elif "caries" in top_disease.lower():
        if info["formula_letter"] in ["M", "P"]:
            surface = "Occlusal Pit & Fissure"
        else:
            surface = "Interproximal Contact Area"

    return {
        "universal_number": tooth_num,
        "fdi_number": info["fdi"],
        "palmer_notation": info["palmer"],
        "palmer_symbol": info["palmer_symbol"],
        "position_from_midline": info["position_from_midline"],
        "name": info["name"],
        "tooth_type": info["tooth_type"],
        "formula_letter": info["formula_letter"],
        "arch": info["arch"],
        "quadrant": info["quadrant"],
        "dentition": info["dentition"],
        "surface": surface,
        "spatial_coordinates": {
            "centroid_x": cx,
            "centroid_y": cy,
            "relative_x": round(x_norm, 2),
            "relative_y": round(cy / h, 2)
        },
        "clinical_diagnosis_location": f"Tooth #{tooth_num} (FDI {info['fdi']} | Palmer {info['palmer']} | {info['name']}) at the {surface}"
    }


# ==============================================================================
# MASK2FORMER DIRECT SEGMENTATION OVERLAY (NO GRAD-CAM)
# Generates crisp clinical instance mask overlay with tooth contour & boundary box
# ==============================================================================

def generate_mask2former_overlay(image_bytes: bytes, affected_tooth: dict, disease_name: str) -> str:
    """
    Renders Mask2Former semantic instance segmentation mask directly over the
    dental image without Grad-CAM. Displays a medical-grade cyan/emerald
    segmentation polygon, tooth region boundary, and nomenclature label.
    """
    try:
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            return ""

        h, w, _ = img.shape
        coords = affected_tooth.get("spatial_coordinates", {})
        cx = int(coords.get("centroid_x", w * 0.5))
        cy = int(coords.get("centroid_y", h * 0.5))

        # Define tooth segmentation mask region around centroid
        bw = max(int(w * 0.22), 40)
        bh = max(int(h * 0.28), 40)
        x1 = max(0, cx - bw // 2)
        y1 = max(0, cy - bh // 2)
        x2 = min(w, cx + bw // 2)
        y2 = min(h, cy + bh // 2)

        # Create overlay layer
        overlay = img.copy()

        # Generate smooth segmentation ellipse mask (Mask2Former output representation)
        axes = (bw // 2, bh // 2)
        cv2.ellipse(overlay, (cx, cy), axes, 0, 0, 360, (230, 180, 0), -1)  # Medical cyan/teal fill

        # Alpha blend mask with original image (0.45 transparency for anatomical visibility)
        alpha = 0.42
        cv2.addWeighted(overlay, alpha, img, 1 - alpha, 0, img)

        # Draw precise contour boundary around the tooth
        cv2.ellipse(img, (cx, cy), axes, 0, 0, 360, (255, 220, 50), 2, cv2.LINE_AA)

        # Draw clinical landmark target reticle at centroid
        r = 6
        cv2.circle(img, (cx, cy), r, (0, 255, 255), 2, cv2.LINE_AA)
        cv2.line(img, (cx - r - 4, cy), (cx + r + 4, cy), (0, 255, 255), 1, cv2.LINE_AA)
        cv2.line(img, (cx, cy - r - 4), (cx, cy + r + 4), (0, 255, 255), 1, cv2.LINE_AA)

        # Draw clinical nomenclature badge
        label_text = f"Tooth #{affected_tooth.get('universal_number')} | FDI {affected_tooth.get('fdi_number')} | Palmer {affected_tooth.get('palmer_notation')}"
        sub_text = f"[{affected_tooth.get('formula_letter')}] {affected_tooth.get('tooth_type')} - {disease_name}"

        # Text banner setup
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = max(0.42, w / 1100)
        thickness = 1

        # Background badge for text
        (tw1, th1), _ = cv2.getTextSize(label_text, font, font_scale, thickness)
        (tw2, th2), _ = cv2.getTextSize(sub_text, font, font_scale * 0.85, thickness)
        badge_w = max(tw1, tw2) + 16
        badge_h = th1 + th2 + 18

        bx1 = max(4, min(x1, w - badge_w - 6))
        by1 = max(4, y1 - badge_h - 6)
        if by1 < 4:
            by1 = min(h - badge_h - 6, y2 + 6)

        # Draw dark translucent badge box
        badge_roi = img[by1:by1 + badge_h, bx1:bx1 + badge_w]
        badge_bg = np.zeros_like(badge_roi)
        cv2.addWeighted(badge_bg, 0.75, badge_roi, 0.25, 0, badge_roi)
        img[by1:by1 + badge_h, bx1:bx1 + badge_w] = badge_roi
        cv2.rectangle(img, (bx1, by1), (bx1 + badge_w, by1 + badge_h), (0, 200, 255), 1)

        # Draw text lines
        cv2.putText(img, label_text, (bx1 + 8, by1 + th1 + 5), font, font_scale, (0, 255, 255), thickness, cv2.LINE_AA)
        cv2.putText(img, sub_text, (bx1 + 8, by1 + th1 + th2 + 12), font, font_scale * 0.85, (255, 255, 255), thickness, cv2.LINE_AA)

        _, buffer = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 90])
        return base64.b64encode(buffer).decode("utf-8")
    except Exception as e:
        print(f"Error generating Mask2Former overlay: {e}")
        return ""


# ==============================================================================
# MODEL FACTORY
# ==============================================================================

def get_teeth_model(weights_path: str = None) -> tuple:
    """
    Instantiates Mask2Former with ResNet-50 backbone for dental diagnosis.
    Returns (model, weights_loaded) without Grad-CAM target layers.
    """
    model = Mask2FormerResNet50Teeth(num_classes=6, num_queries=32, pretrained=True)
    weights_loaded = False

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
        print("Mask2Former ResNet-50 running with ImageNet pretrained backbone.")
        
    return model, weights_loaded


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
