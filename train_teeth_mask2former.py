"""
Convenience entry point to run Mask2Former (ResNet-50) dental training from the root directory.
Usage:
    python train_teeth_mask2former.py --epochs 5 --batch_size 16
"""
import sys
import os

# Add ml_service to path
sys.path.insert(0, os.path.abspath("ml_service"))

from ml_service.train_mask2former_teeth import train_mask2former

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Train Mask2Former ResNet-50 on Dental Pathology Dataset")
    parser.add_argument("--data_dir", type=str, default="archive", help="Path to archive dataset directory")
    parser.add_argument("--weights_dir", type=str, default="ml_service/weights", help="Directory to save model weights")
    parser.add_argument("--epochs", type=int, default=3, help="Number of training epochs")
    parser.add_argument("--batch_size", type=int, default=16, help="Batch size for training")
    parser.add_argument("--lr", type=float, default=1e-4, help="Learning rate")
    args = parser.parse_args()

    train_mask2former(
        dataset_dir=args.data_dir,
        output_weights_dir=args.weights_dir,
        epochs=args.epochs,
        batch_size=args.batch_size,
        learning_rate=args.lr
    )
