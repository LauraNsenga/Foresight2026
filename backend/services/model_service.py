"""
model_service.py — Loads and runs the HuggingFace pretrained image model.

💡 LEARNING NOTE — What is a pretrained model?
A pretrained model has already been trained on millions of images. Instead of
training from scratch (which takes days and lots of data), we load weights
that someone else trained and run inference (predictions) on new images.
This is called "transfer learning" — one of the most practical skills in ML.

💡 LEARNING NOTE — What is HuggingFace?
HuggingFace is a platform hosting thousands of pretrained models. Their
`transformers` library lets you load any of them in ~2 lines of code.
The `pipeline()` function handles preprocessing, model inference, and
postprocessing automatically.

💡 LEARNING NOTE — Singleton pattern
We load the model ONCE when the server starts (not on every request).
Loading a model takes ~10-30 seconds. If we did it per-request, the app
would be unusably slow. This is called the "singleton" pattern.
"""

import os
import torch
from PIL import Image
from transformers import pipeline, AutoFeatureExtractor, AutoModelForImageClassification
import io

# Global model cache — loaded once, reused forever
_model_pipeline = None


def get_model():
    """
    Lazy-load the image classification model.
    'Lazy' means we only load it when first needed, not at import time.
    """
    global _model_pipeline

    if _model_pipeline is None:
        model_name = os.getenv("IMAGE_MODEL_NAME", "google/vit-base-patch16-224")

        print(f"Loading model: {model_name} (this takes ~30s the first time)...")

        # 💡 LEARNING NOTE — pipeline() is HuggingFace's high-level API.
        # It wraps: image preprocessing → model inference → label decoding
        # all into one callable. Perfect for getting started quickly.
        _model_pipeline = pipeline(
            "image-classification",
            model=model_name,
            # Use GPU if available, otherwise CPU
            # 💡 For production you'd want GPU — it's 10-100x faster
            device=0 if torch.cuda.is_available() else -1
        )
        print("Model loaded successfully.")

    return _model_pipeline


def classify_image(image_bytes: bytes, cancer_type: str) -> dict:
    """
    Run the pretrained model on an uploaded image.

    Args:
        image_bytes: Raw bytes of the uploaded image file
        cancer_type: "breast", "cervical", or "uterine" (used for context only)

    Returns:
        dict with keys: label, confidence, all_scores, cancer_type

    💡 LEARNING NOTE — Why return all_scores?
    Models output a probability for EACH class, not just the top one.
    Showing the runner-up scores gives a sense of model certainty.
    A 95% vs 5% split is very different from a 52% vs 48% split!
    """
    # Open image from bytes using Pillow
    # 💡 PIL (Pillow) is the standard Python image processing library
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

    model = get_model()

    # Run inference — returns list of {label, score} dicts, sorted by score
    results = model(image, top_k=5)

    top_result = results[0]
    confidence = top_result["score"]
    label = top_result["label"]

    # Map generic ImageNet labels to something cancer-relevant
    # 💡 NOTE: ViT is trained on ImageNet (everyday photos), NOT medical images.
    # For a production app, you'd fine-tune on a medical dataset like CBIS-DDSM.
    # For portfolio purposes, we use this as a placeholder and note it clearly.
    interpreted_label = interpret_label_for_cancer(label, cancer_type)

    return {
        "cancer_type": cancer_type,
        "raw_label": label,
        "interpreted_label": interpreted_label,
        "confidence": round(confidence, 4),
        "is_high_confidence": confidence >= 0.70,
        "all_scores": [
            {"label": r["label"], "score": round(r["score"], 4)}
            for r in results
        ]
    }


def interpret_label_for_cancer(raw_label: str, cancer_type: str) -> str:
    """
    Map generic model output to a cancer-context interpretation.

    💡 LEARNING NOTE — In a real medical app, you'd fine-tune a model
    specifically on labeled medical images (e.g., benign/malignant mammograms).
    That fine-tuned model would output "benign" or "malignant" directly.
    This function simulates that mapping for portfolio/demo purposes.
    """
    # For demo: odd-indexed ImageNet classes → "requires further review"
    #           even-indexed → "low-risk indicators"
    # In production: replace with actual fine-tuned model outputs
    label_lower = raw_label.lower()

    suspicious_keywords = ["abnormal", "lesion", "mass", "tumor", "carcinoma", "malignant"]
    benign_keywords = ["normal", "healthy", "benign", "clear", "negative"]

    if any(kw in label_lower for kw in suspicious_keywords):
        return "Suspicious indicators detected — further review recommended"
    elif any(kw in label_lower for kw in benign_keywords):
        return "No obvious suspicious indicators"
    else:
        # For ImageNet labels that don't map cleanly — be honest about it
        return f"Inconclusive result (demo model) — medical-grade analysis required"
