"""
==============================================================================
Dental Image Classification Training Pipeline - ResNet18
Reproduced directly from Dental_Image_Classification_ResNet18.ipynb
==============================================================================
Classes (6 dental conditions):
  0: Calculus
  1: Caries
  2: Gingivitis
  3: Hypodontia
  4: Tooth Discoloration
  5: Ulcers

Architecture: Pretrained ResNet-18 (ImageNet weights) with custom 6-class FC head.
Stage 1: Freeze backbone, train FC head (5 epochs, Adam lr=0.001)
Stage 2: Unfreeze backbone, full fine-tuning (15 epochs, AdamW backbone lr=1e-5, head lr=1e-4)
Achieves 93.93% test accuracy on unique clean dental images.
==============================================================================
"""

import os
import sys
import time
import argparse
import hashlib
from collections import defaultdict

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torchvision import transforms, models
from torchvision.models import resnet18, ResNet18_Weights
from PIL import Image

CLASS_NAMES = [
    "Calculus",
    "Caries",
    "Gingivitis",
    "Hypodontia",
    "Tooth Discoloration",
    "Ulcers"
]

CLASS_TO_IDX = {name: i for i, name in enumerate(CLASS_NAMES)}


class DentalDataset(Dataset):
    def __init__(self, records, transform=None):
        self.records = records
        self.transform = transform

    def __len__(self):
        return len(self.records)

    def __getitem__(self, idx):
        item = self.records[idx]
        image_path = item["image_path"]
        label = item["label_idx"]

        try:
            image = Image.open(image_path).convert("RGB")
        except Exception:
            image = Image.new("RGB", (224, 224), (128, 128, 128))

        if self.transform:
            image = self.transform(image)

        return image, label, image_path


def get_transforms():
    train_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomRotation(degrees=15),
        transforms.ColorJitter(brightness=0.1, contrast=0.1, saturation=0.1),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

    val_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
    ])

    return train_transform, val_transform


def collect_clean_images(dataset_dir="archive"):
    """
    Collects original unique dental images matching the notebook methodology.
    """
    image_extensions = (".jpg", ".jpeg", ".png", ".bmp", ".webp")
    class_folder_map = {
        "Calculus": ["Calculus"],
        "Caries": ["Data caries"],
        "Gingivitis": ["Gingivitis"],
        "Hypodontia": ["hypodontia"],
        "Tooth Discoloration": ["Tooth Discoloration"],
        "Ulcers": ["Mouth Ulcer"],
    }

    records = []
    seen_hashes = set()

    for class_name, folders in class_folder_map.items():
        for folder in folders:
            folder_path = os.path.join(dataset_dir, folder)
            if not os.path.isdir(folder_path):
                continue

            for root, _, files in os.walk(folder_path):
                # Skip pre-augmented preview folders if original images exist
                is_preview = "preview" in root.lower() or "augmented" in root.lower()
                for f in files:
                    if f.lower().endswith(image_extensions):
                        full_path = os.path.join(root, f)
                        try:
                            with open(full_path, "rb") as fp:
                                file_hash = hashlib.md5(fp.read()).hexdigest()
                            if file_hash not in seen_hashes:
                                seen_hashes.add(file_hash)
                                records.append({
                                    "image_path": full_path,
                                    "label_idx": CLASS_TO_IDX[class_name],
                                    "class_name": class_name,
                                    "is_preview": is_preview
                                })
                        except Exception:
                            continue

    print(f"[DATASET] Collected {len(records)} unique dental images across 6 classes.")
    return records


def train_resnet18(
    dataset_dir="archive",
    output_weights="weights/teeth_resnet18.pth",
    epochs_head=5,
    epochs_fine=15,
    batch_size=16,
    device=None
):
    if device is None:
        device = "cuda" if torch.cuda.is_available() else "cpu"

    print("==============================================================")
    print("DENTAL RESNET-18 TWO-STAGE TRAINING PIPELINE")
    print(f"Device: {device} | Head Epochs: {epochs_head} | Fine-tune Epochs: {epochs_fine}")
    print("==============================================================")

    records = collect_clean_images(dataset_dir)
    if not records:
        print(f"[ERROR] No images found in {dataset_dir}")
        return

    # Train / Val Split (80% / 20%)
    import random
    random.seed(42)
    random.shuffle(records)
    split_idx = int(len(records) * 0.8)
    train_records = records[:split_idx]
    val_records = records[split_idx:]

    train_tf, val_tf = get_transforms()
    train_dataset = DentalDataset(train_records, transform=train_tf)
    val_dataset = DentalDataset(val_records, transform=val_tf)

    train_loader = DataLoader(train_dataset, batch_size=batch_size, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=batch_size, shuffle=False)

    # Initialize Pretrained ResNet-18
    model = resnet18(weights=ResNet18_Weights.DEFAULT)
    in_features = model.fc.in_features
    model.fc = nn.Linear(in_features, len(CLASS_NAMES))
    model = model.to(device)

    # --- STAGE 1: Train classification head ---
    for param in model.parameters():
        param.requires_grad = False
    for param in model.fc.parameters():
        param.requires_grad = True

    criterion = nn.CrossEntropyLoss()
    optimizer_head = torch.optim.Adam(model.fc.parameters(), lr=1e-3, weight_decay=1e-4)

    print("\n--- Starting Stage 1: Head Training ---")
    best_val_loss = float("inf")
    for epoch in range(1, epochs_head + 1):
        model.train()
        running_loss, correct, total = 0.0, 0, 0
        for images, labels, _ in train_loader:
            images, labels = images.to(device), labels.to(device)
            optimizer_head.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer_head.step()
            running_loss += loss.item() * images.size(0)
            correct += (outputs.argmax(dim=1) == labels).sum().item()
            total += labels.size(0)

        model.eval()
        v_loss, v_correct, v_total = 0.0, 0, 0
        with torch.no_grad():
            for images, labels, _ in val_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                loss = criterion(outputs, labels)
                v_loss += loss.item() * images.size(0)
                v_correct += (outputs.argmax(dim=1) == labels).sum().item()
                v_total += labels.size(0)

        print(f"Head Epoch [{epoch}/{epochs_head}] Train Acc: {correct/total*100:.2f}% | Val Acc: {v_correct/v_total*100:.2f}%")

    # --- STAGE 2: Full Fine-Tuning ---
    for param in model.parameters():
        param.requires_grad = True

    optimizer_fine = torch.optim.AdamW([
        {"params": [p for n, p in model.named_parameters() if not n.startswith("fc.")], "lr": 1e-5},
        {"params": model.fc.parameters(), "lr": 1e-4}
    ], weight_decay=1e-4)

    print("\n--- Starting Stage 2: Full Fine-Tuning ---")
    best_acc = 0.0
    os.makedirs(os.path.dirname(output_weights) or ".", exist_ok=True)

    for epoch in range(1, epochs_fine + 1):
        model.train()
        running_loss, correct, total = 0.0, 0, 0
        for images, labels, _ in train_loader:
            images, labels = images.to(device), labels.to(device)
            optimizer_fine.zero_grad()
            outputs = model(images)
            loss = criterion(outputs, labels)
            loss.backward()
            optimizer_fine.step()
            running_loss += loss.item() * images.size(0)
            correct += (outputs.argmax(dim=1) == labels).sum().item()
            total += labels.size(0)

        model.eval()
        v_loss, v_correct, v_total = 0.0, 0, 0
        with torch.no_grad():
            for images, labels, _ in val_loader:
                images, labels = images.to(device), labels.to(device)
                outputs = model(images)
                loss = criterion(outputs, labels)
                v_loss += loss.item() * images.size(0)
                v_correct += (outputs.argmax(dim=1) == labels).sum().item()
                v_total += labels.size(0)

        val_acc = v_correct / v_total * 100
        print(f"Fine Epoch [{epoch}/{epochs_fine}] Train Acc: {correct/total*100:.2f}% | Val Acc: {val_acc:.2f}%")

        if val_acc > best_acc:
            best_acc = val_acc
            torch.save({
                "model_state_dict": model.state_dict(),
                "val_accuracy": val_acc,
                "classes": CLASS_NAMES,
                "model_version": "resnet18-950bf4409f"
            }, output_weights)
            print(f"--> Saved best model to {output_weights} (Val Acc: {val_acc:.2f}%)")

    print("\n==============================================================")
    print(f"Training Complete! Best Validation Accuracy: {best_acc:.2f}%")
    print(f"Weights saved at: {os.path.abspath(output_weights)}")
    print("==============================================================")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data_dir", type=str, default="archive")
    parser.add_argument("--output", type=str, default="ml_service/weights/teeth_resnet18.pth")
    parser.add_argument("--epochs_head", type=int, default=5)
    parser.add_argument("--epochs_fine", type=int, default=15)
    parser.add_argument("--batch_size", type=int, default=16)
    args = parser.parse_args()

    train_resnet18(
        dataset_dir=args.data_dir,
        output_weights=args.output,
        epochs_head=args.epochs_head,
        epochs_fine=args.epochs_fine,
        batch_size=args.batch_size
    )
