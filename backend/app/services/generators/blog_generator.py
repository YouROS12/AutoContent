"""
Blog Post Generator
"""
from typing import Dict, Optional
from app.services.ai.openai_service import OpenAIService
from app.models.product import Product
from app.core.logging import logger


class BlogGenerator:
    """Generate blog posts for products"""

    def __init__(self):
        self.openai_service = OpenAIService()

    async def generate_blog(
        self,
        product: Product,
        tone: str = "professional",
        custom_prompt: Optional[str] = None
    ) -> Dict[str, any]:
        """
        Generate a complete blog post for a product

        Args:
            product: Product model instance
            tone: Writing tone (professional, casual, friendly, etc.)
            custom_prompt: Custom prompt override

        Returns:
            Dictionary containing blog content
        """
        try:
            logger.info(f"Generating blog post for product: {product.name}")

            # Generate blog content using OpenAI
            blog_content = await self.openai_service.generate_blog_post(
                product_name=product.name,
                product_description=product.description or product.short_description or "",
                tone=tone,
                custom_prompt=custom_prompt
            )

            # Add product context
            blog_content["product_id"] = product.id
            blog_content["product_name"] = product.name
            blog_content["product_url"] = product.product_url
            blog_content["product_images"] = product.images

            # Generate suggested images
            blog_content["suggested_image_prompts"] = self._generate_image_prompts(product)

            logger.info(f"Successfully generated blog post for {product.name}")
            return blog_content

        except Exception as e:
            logger.error(f"Failed to generate blog: {str(e)}")
            raise

    def _generate_image_prompts(self, product: Product) -> list:
        """Generate image prompts for blog post"""
        prompts = [
            f"Hero image of {product.name}, professional product photography",
            f"{product.name} in use, lifestyle photography",
            f"Close-up detail shot of {product.name}",
        ]

        if product.category:
            prompts.append(f"{product.category} product showcase with {product.name}")

        return prompts
