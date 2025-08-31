from fastapi import FastAPI, File, UploadFile, HTTPException # type: ignore
from fastapi.middleware.cors import CORSMiddleware # type: ignore
import tensorflow as tf # type: ignore
import numpy as np # type: ignore
import cv2 # type: ignore
from PIL import Image # type: ignore
import io
import base64
from typing import Dict, Any
import uvicorn # type: ignore
import os

# Initialize FastAPI app
app = FastAPI(
    title="GTSRB Traffic Sign Classifier API",
    description="API for German Traffic Sign Recognition using CNN",
    version="1.0.0"
)

# Add CORS middleware (allows Flutter app to connect)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with your Flutter app's domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables for model and class names
model = None
class_names = {}

def get_class_names():
    """Traffic sign class names mapping"""
    return {
        0: 'Speed limit (20km/h)', 1: 'Speed limit (30km/h)', 2: 'Speed limit (50km/h)',
        3: 'Speed limit (60km/h)', 4: 'Speed limit (70km/h)', 5: 'Speed limit (80km/h)',
        6: 'End of speed limit (80km/h)', 7: 'Speed limit (100km/h)', 8: 'Speed limit (120km/h)',
        9: 'No passing', 10: 'No passing for vehicles over 3.5 metric tons',
        11: 'Right-of-way at the next intersection', 12: 'Priority road', 13: 'Yield',
        14: 'Stop', 15: 'No vehicles', 16: 'Vehicles over 3.5 metric tons prohibited',
        17: 'No entry', 18: 'General caution', 19: 'Dangerous curve to the left',
        20: 'Dangerous curve to the right', 21: 'Double curve', 22: 'Bumpy road',
        23: 'Slippery road', 24: 'Road narrows on the right', 25: 'Road work',
        26: 'Traffic signals', 27: 'Pedestrians', 28: 'Children crossing',
        29: 'Bicycles crossing', 30: 'Beware of ice/snow', 31: 'Wild animals crossing',
        32: 'End of all speed and passing limits', 33: 'Turn right ahead',
        34: 'Turn left ahead', 35: 'Ahead only', 36: 'Go straight or right',
        37: 'Go straight or left', 38: 'Keep right', 39: 'Keep left',
        40: 'Roundabout mandatory', 41: 'End of no passing',
        42: 'End of no passing by vehicles over 3.5 metric tons'
    }

def load_model():
    """Load the trained GTSRB model"""
    global model, class_names
    
    # Update this path to where your model is saved
    model_path = "gtsrb_final_model.h5"  # Change this to your model path
    
    if not os.path.exists(model_path):
        raise Exception(f"Model file not found at {model_path}")
    
    print(f"Loading model from {model_path}...")
    model = tf.keras.models.load_model(model_path)
    class_names = get_class_names()
    print("✅ Model loaded successfully!")
    return model

def preprocess_image(image_data):
    """Preprocess image for prediction"""
    try:
        # Convert image data to PIL Image
        image = Image.open(io.BytesIO(image_data))
        
        # Convert to RGB if necessary
        if image.mode != 'RGB':
            image = image.convert('RGB')
        
        # Convert PIL to numpy array
        image_array = np.array(image)
        
        # Resize to 32x32 (same as training)
        image_resized = cv2.resize(image_array, (32, 32))
        
        # Normalize to [0,1]
        image_normalized = image_resized.astype('float32') / 255.0
        
        # Add batch dimension
        image_batch = np.expand_dims(image_normalized, axis=0)
        
        return image_batch
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error processing image: {str(e)}")

# API Endpoints

# Load model at startup 
@app.on_event("startup")
async def startup_event():
    """Load model when server starts"""
    try:
        load_model()
        print("🚀 FastAPI server started successfully!")
    except Exception as e:
        print(f"❌ Error loading model: {e}")

@app.get("/")
async def root():
    """Root endpoint - API info"""
    return {
        "message": "GTSRB Traffic Sign Classifier API",
        "status": "running",
        "model_loaded": model is not None,
        "total_classes": 43,
        "endpoints": {
            "predict": "/predict (POST with image file)",
            "predict_base64": "/predict-base64 (POST with base64 image)",
            "health": "/health",
            "classes": "/classes"
        }
    }

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "model_loaded": model is not None
    }

@app.get("/classes")
async def get_classes():
    """Get all traffic sign classes"""
    return {
        "classes": class_names,
        "total_classes": len(class_names)
    }

@app.post("/predict")
async def predict_traffic_sign(file: UploadFile = File(...)):
    """
    Predict traffic sign from uploaded image file
    
    Args:
        file: Image file (jpg, png, etc.)
    
    Returns:
        prediction: Class ID, name, and confidence
    """
    
    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    # Check file type
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="File must be an image")
    
    try:
        # Read image data
        image_data = await file.read()
        
        # Preprocess image
        processed_image = preprocess_image(image_data)
        
        # Make prediction
        predictions = model.predict(processed_image, verbose=0)
        
        # Get top prediction
        predicted_class = int(np.argmax(predictions[0]))
        confidence = float(predictions[0][predicted_class])
        
        # Get top 3 predictions
        top_3_indices = np.argsort(predictions[0])[-3:][::-1]
        top_3_predictions = []
        
        for idx in top_3_indices:
            top_3_predictions.append({
                "class_id": int(idx),
                "class_name": class_names.get(int(idx), f"Class {idx}"),
                "confidence": float(predictions[0][idx])
            })
        
        return {
            "success": True,
            "prediction": {
                "class_id": predicted_class,
                "class_name": class_names.get(predicted_class, f"Class {predicted_class}"),
                "confidence": confidence
            },
            "top_3_predictions": top_3_predictions,
            "file_info": {
                "filename": file.filename,
                "content_type": file.content_type,
                "file_size": len(image_data)
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")

@app.post("/predict-base64")
async def predict_from_base64(data: Dict[str, str]):
    """
    Predict traffic sign from base64 encoded image
    
    Args:
        data: Dictionary with 'image' key containing base64 string
    
    Returns:
        prediction: Class ID, name, and confidence
    """
    
    if model is None:
        raise HTTPException(status_code=500, detail="Model not loaded")
    
    try:
        # Get base64 image data
        base64_image = data.get('image', '')
        if not base64_image:
            raise HTTPException(status_code=400, detail="No image data provided")
        
        # Remove data URL prefix if present
        if base64_image.startswith('data:image'):
            base64_image = base64_image.split(',')[1]
        
        # Decode base64 to bytes
        image_data = base64.b64decode(base64_image)
        
        # Preprocess image
        processed_image = preprocess_image(image_data)
        
        # Make prediction
        predictions = model.predict(processed_image, verbose=0)
        
        # Get prediction results
        predicted_class = int(np.argmax(predictions[0]))
        confidence = float(predictions[0][predicted_class])
        
        # Get top 3 predictions
        top_3_indices = np.argsort(predictions[0])[-3:][::-1]
        top_3_predictions = []
        
        for idx in top_3_indices:
            top_3_predictions.append({
                "class_id": int(idx),
                "class_name": class_names.get(int(idx), f"Class {idx}"),
                "confidence": float(predictions[0][idx])
            })
        
        return {
            "success": True,
            "prediction": {
                "class_id": predicted_class,
                "class_name": class_names.get(predicted_class, f"Class {predicted_class}"),
                "confidence": confidence
            },
            "top_3_predictions": top_3_predictions
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction error: {str(e)}")


print("🔧 Loading model at startup...")
try:
    load_model()
    print("✅ Model loaded successfully!")
except Exception as e:
    print(f"❌ Error loading model: {e}")
    print("Make sure 'gtsrb_final_model.h5' is in the same directory as main.py")

# Print startup messages
print("🚀 FastAPI server is ready!")
print("🌐 To start server, run: uvicorn main:app --reload --host 0.0.0.0 --port 8000")
print("📚 API documentation will be at: http://localhost:8000/docs")
