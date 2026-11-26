"""
==============================================================================
AI-Based Medical Image Diagnosis & Triage Support System
TRAINING PIPELINE: Mask2Former with ResNet-50 Backbone for Dental Pathology
& Universal / FDI Tooth Nomenclature Localization
==============================================================================
This script trains and fine-tunes the Mask2Former (ResNet-50) model on the
12,320 dental pathology images located in the `archive/` directory.

Architecture:
  - Backbone: ResNet-50 (extracting multi-scale stages C2, C3, C4, C5)
  - Pixel Decoder: MultiScalePixelDecoder (FPN lateral + smooth convs -> 1/4 resolution)
  - Transformer Decoder: MaskedAttentionTransformerDecoder (32 tooth queries)
  - Heads: Multi-task Pathology Classification (6 classes) + Tooth Numbering (1..32)

Dataset Classes (archive/):
  0: Dental Calculus (Calculus)
  1: Dental Caries (Data caries)
  2: Gingivitis (Gingivitis)
  3: Mouth Ulcer (Mouth Ulcer)
  4: Tooth Discoloration (Tooth Discoloration)
  5: Hypodontia (hypodontia)
==============================================================================
"""

import os
import sys
import time
import argparse
import glob
from pathlib import Path

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import Dataset, DataLoader, random_split
from torchvision import transforms
from PIL import Image

# Import Mask2Former architecture and Tooth Nomenclature dictionary
from app.models.teeth_model import Mask2FormerResNet50Teeth, TOOTH_NOMENCLATURE, TEETH_CLASSES

# Define directory mappings in `archive/`
DATASET_CLASS_MAPPING = [
    {"name": "Dental Calculus", "folder": "Calculus", "class_idx": 0},
    {"name": "Dental Caries", "folder": "Data caries", "class_idx": 1},
    {"name": "Gingivitis", "folder": "Gingivitis", "class_idx": 2},
    {"name": "Mouth Ulcer", "folder": "Mouth Ulcer", "class_idx": 3},
    {"name": "Tooth Discoloration", "folder": "Tooth Discoloration", "class_idx": 4},
    {"name": "Hypodontia", "folder": "hypodontia", "class_idx": 5},
]


class DentalTriageDataset(Dataset):
    """
    Loads dental triage images from `archive/` subfolders with validation and transforms.
    """
    def __init__(self, root_dir: str, transform=None):
        self.root_dir = root_dir
        self.transform = transform
        self.samples = []

        valid_exts = {".jpg", ".jpeg", ".png", ".bmp"}
        for item in DATASET_CLASS_MAPPING:
            folder_path = os.path.join(root_dir, item["folder"])
            if not os.path.isdir(folder_path):
                continue
            
            for file_name in os.listdir(folder_path):
                ext = os.path.splitext(file_name)[1].lower()
                if ext in valid_exts:
                    full_path = os.path.join(folder_path, file_name)
                    self.samples.append((full_path, item["class_idx"]))

        print(f"[DATASET] Loaded {len(self.samples)} dental images from {root_dir}")

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        img_path, label = self.samples[idx]
        try:
            image = Image.open(img_path).convert("RGB")
        except Exception:
            # Fallback for corrupt images
            image = Image.new("RGB", (224, 224), (128, 128, 128))

        if self.transform:
            image = self.transform(image)

        return image, label, img_path


def get_transforms():
    """Returns training and validation image transformations."""
    train_transform = transforms.Compose([
        transforms.Resize((256, 256)),
        transforms.RandomResizedCrop(224, scale=(0.8, 1.0)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomRotation(degrees=15),
        transforms.ColorJitter(brightness=0.15, contrast=0.15, saturation=0.15),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

    return train_transform, val_transform


def train_mask2former(
    dataset_dir: str = "archive",
    output_weights_dir: str = "weights",
    epochs: int = 5,
    batch_size: int = 16,
    learning_rate: float = 1e-4,
    device: str = None
):
    """
    Executes training and fine-tuning for Mask2Former with ResNet-50.
    """
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"\n====================================================================")
    print(f"TRAINING MASK2FORMER (RESNET-50 BACKBONE) FOR DENTAL TRIAGE")
    print(f"Device: {device} | Epochs: {epochs} | Batch Size: {batch_size} | LR: {learning_rate}")
    print(f"====================================================================\n")

    # Ensure output weights directory exists
    os.makedirs(output_weights_dir, exist_ok=True)
    save_path = os.path.join(output_weights_dir, "teeth_mask2former_resnet50.pth")

    train_tf, val_tf = get_transforms()
    full_dataset = DentalTriageDataset(dataset_dir, transform=train_tf)

    if len(full_dataset) == 0:
        print(f"[ERROR] No images found in {dataset_dir}. Please check dataset path.")
        return

    # Train / Validation Split (85% train, 15% validation)
    val_size = int(len(full_dataset) * 0.15)
    train_size = len(full_dataset) - val_size
    train_data, val_data = random_split(
        full_dataset, 
        [train_size, val_size],
        generator=torch.Generator().manual_seed(42)
    )

    train_loader = DataLoader(train_data, batch_size=batch_size, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_data, batch_size=batch_size, shuffle=False, num_workers=0)

    print(f"[INFO] Train Samples: {len(train_data)} | Validation Samples: {len(val_data)}")

    # Initialize Mask2Former with ResNet-50 backbone
    model = Mask2FormerResNet50Teeth(num_classes=6, num_queries=32, pretrained=True)
    model = model.to(device)

    # Loss functions & Optimizer
    criterion = nn.CrossEntropyLoss()
    optimizer = optim.AdamW(model.parameters(), lr=learning_rate, weight_decay=1e-4)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=epochs, eta_min=1e-6)

    best_val_acc = 0.0

    for epoch in range(1, epochs + 1):
        start_time = time.time()
        model.train()
        running_loss = 0.0
        correct = 0
        total = 0

        for step, (images, labels, _) in enumerate(train_loader):
            images = images.to(device)
            labels = labels.to(device)

            optimizer.zero_grad()
            outputs = model(images)

            # Global pathology classification loss
            logits = outputs["global_logits"]
            loss = criterion(logits, labels)

            # Mask2Former query-level supervision
            query_logits = outputs["class_logits"].mean(dim=1)  # aggregate across 32 queries
            query_loss = criterion(query_logits, labels)
            total_loss = loss + 0.4 * query_loss

            total_loss.backward()
            optimizer.step()

            running_loss += total_loss.item() * images.size(0)
            _, preds = torch.max(logits, 1)
            correct += (preds == labels).sum().item()
            total += labels.size(0)

            if (step + 1) % 20 == 0 or (step + 1) == len(train_loader):
                batch_acc = (preds == labels).sum().item() / labels.size(0) * 100
                print(f"  Epoch [{epoch}/{epochs}] Step [{step + 1}/{len(train_loader)}] "
                      f"Loss: {total_loss.item():.4f} | Batch Acc: {batch_acc:.1f}%")

        scheduler.step()
        train_loss = running_loss / total
        train_acc = correct / total * 100

        # Validation Phase
        model.eval()
        val_loss = 0.0
        val_correct = 0
        val_total = 0

        with torch.no_grad():
            for images, labels, _ in val_loader:
                images = images.to(device)
                labels = labels.to(device)

                outputs = model(images)
                logits = outputs["global_logits"]
                loss = criterion(logits, labels)

                val_loss += loss.item() * images.size(0)
                _, preds = torch.max(logits, 1)
                val_correct += (preds == labels).sum().item()
                val_total += labels.size(0)

        val_loss = val_loss / val_total
        val_acc = val_correct / val_total * 100
        elapsed = time.time() - start_time

        print(f"\n--> Epoch {epoch}/{epochs} Complete in {elapsed:.1f}s")
        print(f"    Train Loss: {train_loss:.4f} | Train Acc: {train_acc:.2f}%")
        print(f"    Val Loss:   {val_loss:.4f} | Val Acc:   {val_acc:.2f}%\n")

        # Save model checkpoint
        if val_acc > best_val_acc:
            best_val_acc = val_acc
            torch.save(model.state_dict(), save_path)
            print(f"[CHECKPOINT] Model saved to {save_path} with Val Acc: {val_acc:.2f}%\n")

    print("====================================================================")
    print(f"TRAINING COMPLETE! Best Validation Accuracy: {best_val_acc:.2f}%")
    print(f"Weights saved at: {os.path.abspath(save_path)}")
    print("====================================================================")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train Mask2Former ResNet-50 on Dental Pathology Dataset")
    parser.add_argument("--data_dir", type=str, default="archive", help="Path to archive dataset directory")
    parser.add_argument("--weights_dir", type=str, default="weights", help="Directory to save model weights")
    parser.add_argument("--epochs", type=int, default=5, help="Number of training epochs")
    parser.add_argument("--batch_size", type=int, default=16, help="Batch size for training")
    parser.add_argument("--lr", type=float, default=1e-4, help="Learning rate")
    args = parser.parse_args()

    # Move working directory to ml_service if run from root
    if os.path.exists("ml_service"):
        # Running from project root
        os.chdir("ml_service")

    train_mask2former(
        dataset_dir=os.path.join("..", args.data_dir) if not os.path.exists(args.data_dir) else args.data_dir,
        output_weights_dir=args.weights_dir,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.lr
    )
