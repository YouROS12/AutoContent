"""
Instagram Post Generator
"""
from typing import Dict, Optional, List
from app.services.ai.openai_service import OpenAIService
from app.models.product import Product
from app.core.logging import logger


class InstagramGenerator:
    """Generate Instagram posts for products"""

    def __init__(self):
        self.openai_service = OpenAIService()

    async def generate_instagram_post(
        self,
        product: Product,
        tone: str = "friendly",
        include_hashtags: bool = True,
        max_hashtags: int = 10,
        template_id: Optional[int] = None
    ) -> Dict[str, any]:
        """
        Generate Instagram post content for a product

        Args:
            product: Product model instance
            tone: Writing tone
            include_hashtags: Whether to include hashtags
            max_hashtags: Maximum number of hashtags
            template_id: Template to use for image composition

        Returns:
            Dictionary containing Instagram post content
        """
        try:
            logger.info(f"Generating Instagram post for product: {product.name}")

            # Generate caption using OpenAI
            caption_data = await self.openai_service.generate_instagram_caption(
                product_name=product.name,
                product_description=product.description or product.short_description or "",
                tone=tone,
                include_hashtags=include_hashtags,
                max_hashtags=max_hashtags
            )

            # Build complete post data
            post_data = {
                "product_id": product.id,
                "product_name": product.name,
                "caption": caption_data.get("caption", ""),
                "hashtags": caption_data.get("hashtags", []),
                "call_to_action": caption_data.get("call_to_action", ""),
                "template_id": template_id,
                "product_image": product.featured_image or (product.images[0] if product.images else None),
                "image_composition_config": self._get_composition_config(product)
            }

            logger.info(f"Successfully generated Instagram post for {product.name}")
            return post_data

        except Exception as e:
            logger.error(f"Failed to generate Instagram post: {str(e)}")
            raise

    def _get_composition_config(self, product: Product) -> Dict:
        """Get configuration for image composition"""
        config = {
            "text_overlay": True,
            "product_placement": "center",
            "add_branding": True,
            "filters": ["enhance", "sharpen"],
            "target_size": (1080, 1080)  # Instagram square format
        }

        # Adjust based on product category
        if product.category:
            if "fashion" in product.category.lower():
                config["filters"].append("vibrant")
            elif "tech" in product.category.lower():
                config["filters"].append("modern")

        return config

    def _generate_hashtag_suggestions(self, product: Product) -> List[str]:
        """Generate relevant hashtags based on product"""
        hashtags = []

        # Add product name hashtag
        product_name_tag = product.name.replace(" ", "").lower()
        hashtags.append(f"#{product_name_tag}")

        # Add category hashtags
        if product.category:
            hashtags.append(f"#{product.category.replace(' ', '').lower()}")

        # Add brand hashtags
        if product.brand:
            hashtags.append(f"#{product.brand.replace(' ', '').lower()}")

        # Add generic hashtags
        hashtags.extend([
            "#shopnow",
            "#newproduct",
            "#musthave",
            "#shopping"
        ])

        return hashtags[:10]  # Limit to 10
