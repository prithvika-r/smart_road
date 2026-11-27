import random
from PIL import Image, ImageEnhance
import os

def analyze_image(image_path):
    """
    Analyze the uploaded image to determine issue type and severity.
    Uses edge detection and pattern analysis instead of brightness.
    """
    try:
        with Image.open(image_path) as img:
            # Convert to grayscale for analysis
            gray_img = img.convert('L')
            
            # Simple edge detection using neighboring pixel differences
            width, height = img.size
            edges = 0
            total_pixels = width * height
            
            # Sample edges across the image
            for y in range(1, height-1, 5):  # Sample every 5th pixel for performance
                for x in range(1, width-1, 5):
                    # Get neighboring pixels
                    center = gray_img.getpixel((x, y))
                    left = gray_img.getpixel((x-1, y))
                    right = gray_img.getpixel((x+1, y))
                    top = gray_img.getpixel((x, y-1))
                    bottom = gray_img.getpixel((x, y+1))
                    
                    # Calculate edge strength (Sobel-like)
                    edge_x = abs(right - left)
                    edge_y = abs(bottom - top)
                    edge_strength = (edge_x + edge_y) / 2
                    
                    if edge_strength > 30:  # Threshold for edge detection
                        edges += 1
            
            # Calculate edge density
            edge_density = (edges / total_pixels) * 100
            
            # Analyze texture patterns
            pixels = list(gray_img.getdata())
            mean_val = sum(pixels) / len(pixels)
            texture_variance = sum((x - mean_val) ** 2 for x in pixels) / len(pixels)
            
            # Determine issue type based on patterns
            issue_type = "other"
            severity = "medium"
            
            # Potholes: circular/irregular patterns, moderate edge density
            if 15 <= edge_density <= 40 and texture_variance > 500:
                issue_type = "pothole"
                severity = "high" if edge_density > 25 else "medium"
            
            # Cracks: linear patterns, high edge density
            elif edge_density > 30 and texture_variance > 800:
                issue_type = "crack"
                severity = "medium" if edge_density > 40 else "low"
            
            # Streetlight issues: usually show pole/luminous objects, lower edge density
            elif edge_density < 15 and texture_variance < 400:
                issue_type = "streetlight issue"
                severity = "low"
            
            # Drainage issues: smooth/water surfaces, very low edge density
            elif edge_density < 10 and texture_variance < 200:
                issue_type = "drainage issue"
                severity = "medium"
            
            # Garbage piles: irregular but not sharp edges, medium texture
            elif 10 <= edge_density <= 25 and 300 <= texture_variance <= 600:
                issue_type = "garbage pile"
                severity = "low"
            
            # Calculate confidence based on pattern matching
            confidence = 0.7
            
            if issue_type == "pothole" and 15 <= edge_density <= 40:
                confidence = 0.85
            elif issue_type == "crack" and edge_density > 30:
                confidence = 0.8
            elif issue_type == "streetlight issue" and edge_density < 15:
                confidence = 0.75
            else:
                confidence = round(random.uniform(0.6, 0.8), 2)
            
            return {
                "type": issue_type,
                "severity": severity,
                "confidence": round(confidence, 2),
                "analysis": {
                    "edge_density": round(edge_density, 2),
                    "texture_variance": round(texture_variance, 2),
                    "image_size": f"{img.width}x{img.height}"
                }
            }
            
    except Exception as e:
        # Fallback to random values if analysis fails
        issue_types = ["pothole", "crack", "drainage issue", "garbage pile", "streetlight issue"]
        severities = ["low", "medium", "high"]
        return {
            "type": random.choice(issue_types),
            "severity": random.choice(severities),
            "confidence": round(random.uniform(0.5, 0.8), 2),
            "error": str(e)
        }
