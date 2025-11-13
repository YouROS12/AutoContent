"""
Google Gemini Service for Nano Banana (Image Generation)
"""
import google.generativeai as genai
from typing import Optional, Dict
import base64
from io import BytesIO
from PIL import Image
from app.core.config import settings
from app.core.logging import logger


class GeminiService:
    """Service for interacting with Google Gemini API (Nano Banana)"""

    def __init__(self):
        genai.configure(api_key=settings.GOOGLE_API_KEY)
        self.model_name = settings.GEMINI_MODEL

    async def generate_image(
        self,
        prompt: str,
        negative_prompt: Optional[str] = None,
        aspect_ratio: str = "1:1",
        number_of_images: int = 1
    ) -> List[bytes]:
        """
        Generate images using Gemini (Nano Banana)

        Args:
            prompt: Text description of the image to generate
            negative_prompt: Things to avoid in the image
            aspect_ratio: Image aspect ratio (1:1, 16:9, 9:16, 4:3)
            number_of_images: Number of images to generate (1-4)

        Returns:
            List of image data as bytes
        """
        try:
            model = genai.GenerativeModel(self.model_name)

            # Build the prompt
            full_prompt = prompt
            if negative_prompt:
                full_prompt += f"\n\nNegative prompt: {negative_prompt}"

            # Generate image
            response = model.generate_content(
                full_prompt,
                generation_config={
                    "candidate_count": number_of_images,
                    "aspect_ratio": aspect_ratio
                }
            )

            images = []
            for candidate in response.candidates:
                if hasattr(candidate, 'image'):
                    # Get image data
                    image_data = candidate.image.data
                    images.append(image_data)

            return images

        except Exception as e:
            logger.error(f"Gemini API error: {str(e)}")
            raise Exception(f"Failed to generate image: {str(e)}")

    async def edit_image(
        self,
        image_path: str,
        prompt: str,
        mask_path: Optional[str] = None
    ) -> bytes:
        """
        Edit an existing image using Gemini

        Args:
            image_path: Path to the image to edit
            prompt: Description of the changes to make
            mask_path: Optional mask image to specify edit region

        Returns:
            Edited image data as bytes
        """
        try:
            model = genai.GenerativeModel(self.model_name)

            # Load image
            with Image.open(image_path) as img:
                # Convert to bytes
                img_byte_arr = BytesIO()
                img.save(img_byte_arr, format=img.format or 'PNG')
                img_bytes = img_byte_arr.getvalue()

            # Load mask if provided
            mask_bytes = None
            if mask_path:
                with Image.open(mask_path) as mask:
                    mask_byte_arr = BytesIO()
                    mask.save(mask_byte_arr, format=mask.format or 'PNG')
                    mask_bytes = mask_byte_arr.getvalue()

            # Edit image
            response = model.generate_content([
                {"mime_type": "image/png", "data": img_bytes},
                prompt
            ])

            # Get edited image
            if hasattr(response, 'image'):
                return response.image.data

            raise Exception("No image returned from Gemini")

        except Exception as e:
            logger.error(f"Image editing error: {str(e)}")
            raise Exception(f"Failed to edit image: {str(e)}")

    async def generate_product_image_enhancement(
        self,
        product_name: str,
        product_description: str,
        style: str = "professional"
    ) -> str:
        """
        Generate a prompt for creating product imagery

        Args:
            product_name: Name of the product
            product_description: Description of the product
            style: Visual style (professional, vibrant, minimal, elegant)

        Returns:
            Optimized prompt for image generation
        """
        style_descriptions = {
            "professional": "professional studio lighting, clean background, high-quality commercial photography",
            "vibrant": "vibrant colors, energetic composition, eye-catching design, modern aesthetic",
            "minimal": "minimal design, clean lines, white space, simple composition",
            "elegant": "elegant presentation, luxury feel, sophisticated styling, premium quality"
        }

        style_desc = style_descriptions.get(style, style_descriptions["professional"])

        prompt = f"""
        {product_name}: {product_description}

        Visual style: {style_desc}

        High resolution, 4K quality, product photography, professional marketing image,
        detailed textures, perfect lighting, commercial use, Instagram-ready
        """

        return prompt.strip()

    async def blend_images(
        self,
        image_paths: List[str],
        prompt: str
    ) -> bytes:
        """
        Blend multiple images together using Gemini

        Args:
            image_paths: List of image paths to blend
            prompt: Description of how to blend the images

        Returns:
            Blended image data as bytes
        """
        try:
            model = genai.GenerativeModel(self.model_name)

            # Load all images
            image_data_list = []
            for image_path in image_paths:
                with Image.open(image_path) as img:
                    img_byte_arr = BytesIO()
                    img.save(img_byte_arr, format=img.format or 'PNG')
                    img_bytes = img_byte_arr.getvalue()
                    image_data_list.append({"mime_type": "image/png", "data": img_bytes})

            # Add prompt
            content = image_data_list + [prompt]

            # Blend images
            response = model.generate_content(content)

            if hasattr(response, 'image'):
                return response.image.data

            raise Exception("No blended image returned from Gemini")

        except Exception as e:
            logger.error(f"Image blending error: {str(e)}")
            raise Exception(f"Failed to blend images: {str(e)}")
