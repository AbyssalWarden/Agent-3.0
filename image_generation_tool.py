import os
import requests
from llama_index.core.tools import FunctionTool
from PIL import Image
from io import BytesIO

# Your Stable Diffusion API key (replace with your actual key)
STABLE_DIFFUSION_API_KEY = os.getenv("sk-Ur1A6AXmwYx7jjyR8iHrK3pWEYsTiZFYmtuhuF536WAuhp65")

def generate_stable_diffusion_image(prompt: str, size="1024x1024"):
    """
    Generates an image using Stable Diffusion via the API.
    
    Args:
        prompt (str): The text description to generate the image.
        size (str): The desired image size (default: "1024x1024").
    
    Returns:
        dict: Result with image path or error.
    """
    try:
        # API endpoint for Stable Diffusion image generation
        url = "https://api.stablediffusionapi.com/v3/text2img"
        
        # Headers including the API key
        headers = {
            "Authorization": f"Bearer {STABLE_DIFFUSION_API_KEY}",
            "Content-Type": "application/json"
        }

        # Extract width and height from the size string (e.g., "1024x1024")
        width, height = map(int, size.split('x'))

        # Payload for the API request
        data = {
            "prompt": prompt,
            "width": width,
            "height": height,
            "samples": 1,  # Number of images to generate
            "seed": 42,    # Random seed for reproducibility (optional)
            "num_inference_steps": 50,  # Number of steps for generation quality (optional)
        }

        # Make the POST request to Stable Diffusion API
        response = requests.post(url, headers=headers, json=data)

        if response.status_code == 200:
            # Extract the image URL or base64 encoded image data from the response
            image_data = response.json()

            # Check if the image was successfully returned
            if "image_url" in image_data:
                image_url = image_data["image_url"]
                
                # Download the image from the URL
                image_response = requests.get(image_url)
                
                if image_response.status_code == 200:
                    # Open the image and save it to local directory
                    image = Image.open(BytesIO(image_response.content))

                    # Ensure the output directory exists
                    if not os.path.exists("output"):
                        os.makedirs("output")

                    # Save the image locally
                    image_path = "output/stable_diffusion_image_large.png"
                    image.save(image_path)

                    print(f"Image successfully generated and saved to {image_path}")

                    return {"image_path": image_path, "image_url": image_url}  # Return the image path and URL
                else:
                    return {"error": "Failed to download the generated image."}
            else:
                return {"error": "Failed to get image URL from API response."}
        else:
            return {"error": f"API request failed with status code: {response.status_code}"}

    except Exception as e:
        print(f"Error generating image: {str(e)}")
        return {"error": str(e)}

# Wrap the function in FunctionTool for integration
image_generation_tool = FunctionTool.from_defaults(
    fn=generate_stable_diffusion_image,
    name="image_generation_tool",
    description="Generates images based on a text prompt using Stable Diffusion."
)
# TEMPORARY PAUSE