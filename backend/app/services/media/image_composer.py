"""
Image Composer - Combine product images with templates
"""
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
from typing import Dict, Optional, Tuple
import os
from app.core.config import settings
from app.core.logging import logger


class ImageComposer:
    """Compose final images by combining templates with product images"""

    def __init__(self):
        self.output_dir = settings.OUTPUT_DIR

    async def compose_instagram_post(
        self,
        template_path: str,
        product_image_path: str,
        text_overlay: Optional[str] = None,
        config: Optional[Dict] = None
    ) -> str:
        """
        Compose an Instagram post by combining template and product image

        Args:
            template_path: Path to template image
            product_image_path: Path to product image
            text_overlay: Optional text to overlay
            config: Configuration dict for composition

        Returns:
            Path to the composed image
        """
        try:
            logger.info("Composing Instagram post image")

            # Load template
            template = Image.open(template_path).convert("RGBA")

            # Load product image
            product_img = Image.open(product_image_path).convert("RGBA")

            # Get config or use defaults
            config = config or {}
            target_size = config.get("target_size", (1080, 1080))
            product_placement = config.get("product_placement", "center")
            product_area = config.get("product_area", {
                "x": 0,
                "y": 200,
                "width": 1080,
                "height": 700
            })

            # Resize template to target size
            template = template.resize(target_size, Image.LANCZOS)

            # Resize and place product image
            product_img = self._resize_and_fit(
                product_img,
                (product_area["width"], product_area["height"])
            )

            # Calculate position
            x_pos = product_area["x"]
            y_pos = product_area["y"]

            if product_placement == "center":
                x_pos = (target_size[0] - product_img.width) // 2
                y_pos = product_area["y"] + (product_area["height"] - product_img.height) // 2

            # Composite images
            template.paste(product_img, (x_pos, y_pos), product_img)

            # Add text overlay if provided
            if text_overlay:
                template = self._add_text_overlay(template, text_overlay, config)

            # Apply filters if specified
            if config.get("filters"):
                template = self._apply_filters(template, config["filters"])

            # Convert to RGB for saving as JPEG
            final_image = template.convert("RGB")

            # Save composed image
            output_filename = f"instagram_post_{os.path.basename(product_image_path)}"
            output_path = os.path.join(self.output_dir, "instagram", output_filename)
            os.makedirs(os.path.dirname(output_path), exist_ok=True)

            final_image.save(output_path, "JPEG", quality=95)

            logger.info(f"Composed image saved to: {output_path}")
            return output_path

        except Exception as e:
            logger.error(f"Failed to compose image: {str(e)}")
            raise

    def _resize_and_fit(self, image: Image.Image, target_size: Tuple[int, int]) -> Image.Image:
        """Resize image to fit within target size while maintaining aspect ratio"""
        image.thumbnail(target_size, Image.LANCZOS)
        return image

    def _add_text_overlay(
        self,
        image: Image.Image,
        text: str,
        config: Dict
    ) -> Image.Image:
        """Add text overlay to image"""
        draw = ImageDraw.Draw(image)

        # Get text configuration
        text_config = config.get("text_config", {})
        font_size = text_config.get("font_size", 48)
        text_color = text_config.get("color", "white")
        text_position = text_config.get("position", "bottom")

        # Try to load a font, fall back to default if not available
        try:
            font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", font_size)
        except:
            font = ImageFont.load_default()

        # Calculate text position
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        if text_position == "bottom":
            x = (image.width - text_width) // 2
            y = image.height - text_height - 50
        elif text_position == "top":
            x = (image.width - text_width) // 2
            y = 50
        else:  # center
            x = (image.width - text_width) // 2
            y = (image.height - text_height) // 2

        # Add shadow for better readability
        shadow_offset = 2
        draw.text((x + shadow_offset, y + shadow_offset), text, font=font, fill="black")
        draw.text((x, y), text, font=font, fill=text_color)

        return image

    def _apply_filters(self, image: Image.Image, filters: list) -> Image.Image:
        """Apply filters to image"""
        for filter_name in filters:
            if filter_name == "enhance":
                enhancer = ImageEnhance.Color(image)
                image = enhancer.enhance(1.2)
            elif filter_name == "sharpen":
                enhancer = ImageEnhance.Sharpness(image)
                image = enhancer.enhance(1.5)
            elif filter_name == "vibrant":
                enhancer = ImageEnhance.Color(image)
                image = enhancer.enhance(1.4)
            elif filter_name == "brighten":
                enhancer = ImageEnhance.Brightness(image)
                image = enhancer.enhance(1.1)

        return image
