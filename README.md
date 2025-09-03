# 🚦 Traffic Sign Recognition App

A powerful Flutter mobile application that leverages machine learning to identify and classify traffic signs in real-time. Built with a clean, intuitive interface and seamless camera integration for accurate traffic sign detection on-the-go.

## 🌟 Features

- **📱 Real-time Camera Integration**: Capture traffic signs instantly using your device's camera
- **🖼️ Gallery Support**: Upload and analyze existing images from your photo gallery
- **🎯 AI-Powered Recognition**: Advanced machine learning model for accurate traffic sign classification
- **📊 Confidence Scoring**: View prediction confidence levels and top 3 alternative predictions
- **🔄 Recapture Functionality**: Easily take multiple photos with one-tap recapture
- **🎨 Modern UI/UX**: Clean, Material Design 3 interface with intuitive navigation
- **⚡ Fast Processing**: Quick image analysis with real-time results

## 🛠️ Tech Stack

- **Frontend**: Flutter/Dart
- **Camera**: `camera` package for Flutter
- **Image Processing**: `image_picker` package
- **HTTP Client**: `http` package for API communication
- **Backend API**: FastAPI (Python) - 
- **DL Model**: Custom trained traffic sign classification model

## 📋 Prerequisites

Before running this application, ensure you have:

- Flutter SDK (>=3.0.0)
- Dart SDK (>=2.19.0)
- Android Studio / Xcode for device testing
- A running FastAPI backend server (see [Backend Setup](#backend-setup))

## 🚀 Installation

### 1. Clone the Repository
```bash
git clone https://github.com/yourusername/traffic-sign-recognition-app.git
cd traffic-sign-recognition-app
```

### 2. Install Dependencies
```bash
flutter pub get
```

### 3. Configure API Endpoint
Update the API URL in `lib/main.dart`:
```dart
// Line 66 - Update this URL to match your FastAPI server
final String apiUrl = "http://YOUR_SERVER_IP:8000";
```

### 4. Run the Application
```bash
# For development
flutter run

# For release build
flutter build apk --release
```

## 🔧 Backend Setup

This app requires a FastAPI backend server for traffic sign classification. The backend should provide:

### Required API Endpoint:
```
POST /predict-base64
Content-Type: application/json

Request Body:
{
  "image": "base64_encoded_image_string"
}

Response:
{
  "prediction": {
    "class_name": "Stop Sign",
    "confidence": 0.95
  },
  "top_3_predictions": [
    {
      "class_name": "Stop Sign",
      "confidence": 0.95
    },
    {
      "class_name": "Yield Sign",
      "confidence": 0.03
    },
    {
      "class_name": "Speed Limit Sign",
      "confidence": 0.02
    }
  ]
}
```

### Quick Backend Setup:
```python
# Example FastAPI server structure
from fastapi import FastAPI
from pydantic import BaseModel
import base64

app = FastAPI()

class ImageRequest(BaseModel):
    image: str

@app.post("/predict-base64")
async def predict_traffic_sign(request: ImageRequest):
    # Your ML model prediction logic here
    return {
        "prediction": {"class_name": "Stop Sign", "confidence": 0.95},
        "top_3_predictions": [...]
    }
```

## 📱 Usage

1. **Launch the App**: Open the application on your mobile device
2. **Grant Permissions**: Allow camera and storage permissions when prompted
3. **Capture Image**: 
   - Tap "Take Photo" to capture using camera
   - Tap "From Gallery" to select existing image
4. **View Results**: See the predicted traffic sign with confidence score
5. **Recapture**: Use "Take Another" to capture additional images
6. **Analyze Again**: Re-analyze the same image if needed


## 🔧 Configuration

### Android Permissions
Add to `android/app/src/main/AndroidManifest.xml`:
```xml
<uses-permission android:name="android.permission.CAMERA" />
<uses-permission android:name="android.permission.READ_EXTERNAL_STORAGE" />
<uses-permission android:name="android.permission.INTERNET" />
```

### iOS Permissions
Add to `ios/Runner/Info.plist`:
```xml
<key>NSCameraUsageDescription</key>
<string>This app needs camera access to capture traffic signs</string>
<key>NSPhotoLibraryUsageDescription</key>
<string>This app needs photo library access to select images</string>
```



### Development Guidelines:
- Follow Flutter/Dart style conventions
- Add comments for complex logic
- Test on both Android and iOS devices
- Ensure responsive design across screen sizes



## 🐛 Bug Reports

If you encounter any issues, please [create an issue](https://github.com/shahzad885/GTSRB-With-Flutter-Fastapi/issues) with:
- Device information (OS version, Flutter version)
- Steps to reproduce the bug
- Expected vs actual behavior
- Screenshots (if applicable)

## 🔮 Future Enhancements

- [ ] Offline model support
- [ ] Multiple language support
- [ ] Traffic sign information database
- [ ] History of captured signs
- [ ] Batch image processing
- [ ] Export results to PDF/CSV
- [ ] Dark mode theme
- [ ] GPS location tagging


## ⭐ Acknowledgments

- Flutter team for the amazing framework
- Contributors to the camera and image_picker packages
- Open source DL models and datasets used for training
- Community feedback and testing

---

**Made with ❤️ using Flutter**

[![Flutter](https://img.shields.io/badge/Flutter-02569B?style=for-the-badge&logo=flutter&logoColor=white)](https://flutter.dev)
[![Dart](https://img.shields.io/badge/Dart-0175C2?style=for-the-badge&logo=dart&logoColor=white)](https://dart.dev)
[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge&logo=fastapi)](https://fastapi.tiangolo.com)
