from fastapi import APIRouter, File, UploadFile, HTTPException, Query
import torch
import torch.nn.functional as F
import os
from app.utils.image_processor import preprocess_xray_image, preprocess_skin_image, preprocess_teeth_image
from app.utils.gradcam import generate_gradcam_overlay, generate_mock_heatmap
from app.models.chexnet import get_chexnet_model, CHEXNET_CLASSES
from app.models.skin_model import get_skin_model, SKIN_CLASSES, SKIN_CLASSES_SHORT
from app.models.teeth_model import get_teeth_model, TEETH_CLASSES, TEETH_CLASSES_SHORT, localize_tooth_nomenclature
from app.core.config import settings

router = APIRouter()

# Load models globally and track weight status
print("Initializing models...")
try:
    chexnet_model, xray_target_layer, xray_weights_loaded = get_chexnet_model(settings.CHEXNET_WEIGHTS_PATH)
except Exception as e:
    print(f"Error loading CheXNet model: {e}")
    chexnet_model, xray_target_layer, xray_weights_loaded = None, None, False

try:
    skin_model, skin_target_layer, skin_weights_loaded = get_skin_model(settings.SKIN_WEIGHTS_PATH)
except Exception as e:
    print(f"Error loading Skin model: {e}")
    skin_model, skin_target_layer, skin_weights_loaded = None, None, False

try:
    teeth_model, teeth_target_layer, teeth_weights_loaded = get_teeth_model(settings.TEETH_WEIGHTS_PATH)
except Exception as e:
    print(f"Error loading Teeth model: {e}")
    teeth_model, teeth_target_layer, teeth_weights_loaded = None, None, False


SIMULATION_DISCLAIMER = (
    "CLINICAL ADVISORY: System is operating in simulation mode because trained weight checkpoints (.pth) "
    "are not mounted. Diagnostic predictions and heatmaps are synthetic and must NOT be used for clinical decision making."
)

@router.post("/predict/xray")
async def predict_xray(
    file: UploadFile = File(...),
    target_class_idx: int = Query(None, description="Index of target disease for Grad-CAM overlay")
):
    """
    Receives a chest X-ray image and predicts the probability of 14 pathologies.
    Returns prediction probabilities, severity assessment, and a Grad-CAM overlay image.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded")
        
    try:
        image_bytes = await file.read()
        if len(image_bytes) == 0:
            raise HTTPException(status_code=400, detail="Uploaded file is empty (0 bytes)")
        
        is_simulated = not xray_weights_loaded
        
        # Run inference if weights are loaded
        if xray_weights_loaded and chexnet_model is not None:
            input_tensor = preprocess_xray_image(image_bytes)
            with torch.no_grad():
                chexnet_model.eval()
                # Forward pass outputs unnormalized logits; apply Sigmoid for multi-label probabilities
                logits = chexnet_model(input_tensor)
                probs = torch.sigmoid(logits)[0].tolist()
        else:
            # Calibrated baseline simulation for pipeline verification
            import random
            probs = [round(random.uniform(0.02, 0.35), 4) for _ in range(14)]
            probs[6] = round(random.uniform(0.35, 0.72), 4)  # Pneumonia
            probs[1] = round(random.uniform(0.15, 0.55), 4)  # Cardiomegaly
            
        # Map predictions to class labels
        predictions = []
        for idx, name in enumerate(CHEXNET_CLASSES):
            predictions.append({
                "index": idx,
                "disease": name,
                "probability": round(probs[idx], 4)
            })
            
        sorted_preds = sorted(predictions, key=lambda x: x["probability"], reverse=True)
        top_pred = sorted_preds[0]
        
        gcam_class_idx = target_class_idx if target_class_idx is not None else top_pred["index"]
        
        if xray_weights_loaded and chexnet_model is not None and xray_target_layer is not None:
            heatmap_base64 = generate_gradcam_overlay(
                image_bytes, chexnet_model, xray_target_layer, gcam_class_idx, "xray", CHEXNET_CLASSES[gcam_class_idx]
            )
        else:
            heatmap_base64 = generate_mock_heatmap(image_bytes, "xray", CHEXNET_CLASSES[gcam_class_idx])
            
        # Determine Severity Level
        critical_diseases = {"Pneumonia", "Pneumothorax", "Edema", "Cardiomegaly"}
        max_critical_prob = max([p["probability"] for p in predictions if p["disease"] in critical_diseases])
        max_any_prob = max([p["probability"] for p in predictions])
        
        if max_critical_prob > 0.45 or max_any_prob > 0.65:
            severity = "High"
        elif max_critical_prob > 0.25 or max_any_prob > 0.35:
            severity = "Medium"
        else:
            severity = "Low"
            
        return {
            "predictions": predictions,
            "top_prediction": top_pred,
            "severity": severity,
            "visual_explainability": heatmap_base64,
            "visualized_class": CHEXNET_CLASSES[gcam_class_idx],
            "is_simulated": is_simulated,
            "clinical_advisory": SIMULATION_DISCLAIMER if is_simulated else "Clinical decision-support aid. Requires clinician validation."
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference failed: {str(e)}")

@router.post("/predict/skin")
async def predict_skin(
    file: UploadFile = File(...),
    target_class_idx: int = Query(None, description="Index of target disease for Grad-CAM overlay")
):
    """
    Receives a skin lesion image and classifies it into 1 of 7 categories.
    Returns prediction probabilities, severity assessment, and a Grad-CAM overlay image.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded")
        
    try:
        image_bytes = await file.read()
        if len(image_bytes) == 0:
            raise HTTPException(status_code=400, detail="Uploaded file is empty (0 bytes)")
        
        is_simulated = not skin_weights_loaded
        
        if skin_weights_loaded and skin_model is not None:
            input_tensor = preprocess_skin_image(image_bytes)
            with torch.no_grad():
                skin_model.eval()
                logits = skin_model(input_tensor)
                probs = F.softmax(logits, dim=1)[0].tolist()
        else:
            import random
            probs = [random.uniform(0.01, 0.2) for _ in range(7)]
            sum_probs = sum(probs)
            probs = [round(p / sum_probs, 4) for p in probs]
            
        predictions = []
        for idx, (name, short) in enumerate(zip(SKIN_CLASSES, SKIN_CLASSES_SHORT)):
            predictions.append({
                "index": idx,
                "disease": name,
                "short_code": short,
                "probability": round(probs[idx], 4)
            })
            
        sorted_preds = sorted(predictions, key=lambda x: x["probability"], reverse=True)
        top_pred = sorted_preds[0]
        
        gcam_class_idx = target_class_idx if target_class_idx is not None else top_pred["index"]
        
        if skin_weights_loaded and skin_model is not None and skin_target_layer is not None:
            heatmap_base64 = generate_gradcam_overlay(
                image_bytes, skin_model, skin_target_layer, gcam_class_idx, "skin", SKIN_CLASSES[gcam_class_idx]
            )
        else:
            heatmap_base64 = generate_mock_heatmap(image_bytes, "skin", SKIN_CLASSES[gcam_class_idx])
            
        # Determine Severity Level
        melanoma_prob = next(p["probability"] for p in predictions if p["short_code"] == "mel")
        bcc_prob = next(p["probability"] for p in predictions if p["short_code"] == "bcc")
        
        if melanoma_prob > 0.3 or bcc_prob > 0.4:
            severity = "High"
        elif melanoma_prob > 0.15 or bcc_prob > 0.2 or top_pred["short_code"] not in ["nv", "bkl"]:
            severity = "Medium"
        else:
            severity = "Low"
            
        return {
            "predictions": predictions,
            "top_prediction": top_pred,
            "severity": severity,
            "visual_explainability": heatmap_base64,
            "visualized_class": SKIN_CLASSES[gcam_class_idx],
            "is_simulated": is_simulated,
            "clinical_advisory": SIMULATION_DISCLAIMER if is_simulated else "Clinical decision-support aid. Requires clinician validation."
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference failed: {str(e)}")

@router.post("/predict/teeth")
async def predict_teeth(
    file: UploadFile = File(...),
    target_class_idx: int = Query(None, description="Index of target disease for Grad-CAM overlay")
):
    """
    Receives a teeth/oral image and predicts the probability of 6 conditions.
    Returns prediction probabilities, severity assessment, and a Grad-CAM overlay image.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file uploaded")
        
    try:
        image_bytes = await file.read()
        if len(image_bytes) == 0:
            raise HTTPException(status_code=400, detail="Uploaded file is empty (0 bytes)")
        
        is_simulated = not teeth_weights_loaded
        
        if teeth_weights_loaded and teeth_model is not None:
            input_tensor = preprocess_teeth_image(image_bytes)
            with torch.no_grad():
                teeth_model.eval()
                out = teeth_model(input_tensor)
                logits = out["global_logits"] if isinstance(out, dict) else out
                probs = F.softmax(logits, dim=1)[0].tolist()
        else:
            import random
            probs = [random.uniform(0.01, 0.2) for _ in range(6)]
            sum_probs = sum(probs)
            probs = [round(p / sum_probs, 4) for p in probs]
            
        predictions = []
        for idx, (name, short) in enumerate(zip(TEETH_CLASSES, TEETH_CLASSES_SHORT)):
            predictions.append({
                "index": idx,
                "disease": name,
                "short_code": short,
                "probability": round(probs[idx], 4)
            })
            
        sorted_preds = sorted(predictions, key=lambda x: x["probability"], reverse=True)
        top_pred = sorted_preds[0]
        
        # Localize exact tooth nomenclature (Universal #1-#32 and FDI notation)
        affected_tooth = localize_tooth_nomenclature(image_bytes, top_pred["disease"])
        
        gcam_class_idx = target_class_idx if target_class_idx is not None else top_pred["index"]
        
        if teeth_weights_loaded and teeth_model is not None and teeth_target_layer is not None:
            heatmap_base64 = generate_gradcam_overlay(
                image_bytes, teeth_model, teeth_target_layer, gcam_class_idx, "teeth", TEETH_CLASSES[gcam_class_idx]
            )
        else:
            heatmap_base64 = generate_mock_heatmap(image_bytes, "teeth", TEETH_CLASSES[gcam_class_idx])
            
        caries_prob = next(p["probability"] for p in predictions if p["short_code"] == "caries")
        ulcer_prob = next(p["probability"] for p in predictions if p["short_code"] == "ulcer")
        gingivitis_prob = next(p["probability"] for p in predictions if p["short_code"] == "gingivitis")
        
        if caries_prob > 0.4 or ulcer_prob > 0.4:
            severity = "High"
        elif gingivitis_prob > 0.35 or caries_prob > 0.2 or ulcer_prob > 0.2:
            severity = "Medium"
        else:
            severity = "Low"
            
        return {
            "predictions": predictions,
            "top_prediction": top_pred,
            "severity": severity,
            "visual_explainability": heatmap_base64,
            "visualized_class": TEETH_CLASSES[gcam_class_idx],
            "affected_tooth": affected_tooth,
            "is_simulated": is_simulated,
            "clinical_advisory": SIMULATION_DISCLAIMER if is_simulated else "Clinical decision-support aid. Requires clinician validation."
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference failed: {str(e)}")
