from fastapi import APIRouter, File, UploadFile, HTTPException, Query
import torch
import torch.nn.functional as F
import os
from app.utils.image_processor import preprocess_xray_image, preprocess_skin_image, preprocess_teeth_image
from app.utils.gradcam import generate_gradcam_overlay, generate_mock_heatmap
from app.models.chexnet import get_chexnet_model, CHEXNET_CLASSES
from app.models.skin_model import get_skin_model, SKIN_CLASSES, SKIN_CLASSES_SHORT
from app.models.teeth_model import get_teeth_model, TEETH_CLASSES, TEETH_CLASSES_SHORT, localize_tooth_nomenclature, MODEL_VERSION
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
    teeth_model, teeth_weights_loaded = get_teeth_model(settings.TEETH_WEIGHTS_PATH)
except Exception as e:
    print(f"Error loading Teeth model: {e}")
    teeth_model, teeth_weights_loaded = None, False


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
    file: UploadFile = File(...)
):
    """
    Receives an oral image and classifies it across 6 dental conditions using ResNet-18.
    Outputs complete DentaScreen Dental Screening Report with FDI Tooth Odontogram.
    Grad-CAM is removed; clean uploaded photo is preserved.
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
                logits = teeth_model(input_tensor)
                if isinstance(logits, dict):
                    logits = logits.get("global_logits", logits)
                probs = F.softmax(logits, dim=1)[0].tolist()
        else:
            import random
            probs = [random.uniform(0.08, 0.35) for _ in range(6)]
            sum_probs = sum(probs)
            probs = [round(p / sum_probs, 4) for p in probs]
            
        predictions = []
        for idx, (name, short) in enumerate(zip(TEETH_CLASSES, TEETH_CLASSES_SHORT)):
            predictions.append({
                "index": idx,
                "disease": name,
                "short_code": short,
                "probability": round(probs[idx], 4),
                "percentage": round(probs[idx] * 100, 1)
            })
            
        sorted_preds = sorted(predictions, key=lambda x: x["probability"], reverse=True)
        top_pred = sorted_preds[0]
        
        # Localize exact tooth nomenclature (FDI two-digit ISO 3950 notation & Odontogram)
        affected_tooth = localize_tooth_nomenclature(image_bytes, top_pred["disease"])
        
        # Inconclusive check (matching DentaScreen logic when model confidence is low)
        is_inconclusive = top_pred["probability"] < 0.45
        if is_inconclusive:
            ai_heading = "Inconclusive"
            ai_description = (
                f"Closest match is {top_pred['disease']} with a low model score of {top_pred['percentage']}%. "
                f"A dentist needs to examine this."
            )
        else:
            ai_heading = top_pred["disease"]
            ai_description = (
                f"AI screening indicates {top_pred['disease']} with a model score of {top_pred['percentage']}%."
            )

        # Encode clean uploaded photo base64 (no Grad-CAM)
        clean_photo_base64 = f"data:image/jpeg;base64,{base64.b64encode(image_bytes).decode('utf-8')}"
            
        return {
            "predictions": sorted_preds,
            "top_prediction": top_pred,
            "severity": affected_tooth.get("overall_severity", "Moderate"),
            "ai_heading": ai_heading,
            "ai_description": ai_description,
            "is_inconclusive": is_inconclusive,
            "clean_photo": clean_photo_base64,
            "visual_explainability": clean_photo_base64,
            "affected_tooth": affected_tooth,
            "affected_teeth": affected_tooth.get("affected_teeth", []),
            "affected_tooth_fdi": affected_tooth.get("affected_tooth_fdi", "16, 26, 36"),
            "model_version": MODEL_VERSION,
            "is_simulated": is_simulated,
            "clinical_advisory": (
                "The model chooses between these six conditions only. It cannot recognise a healthy mouth, "
                "so a healthy photo is still matched to one of them. It does not assess severity or identify tooth numbers."
            )
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Inference failed: {str(e)}")
