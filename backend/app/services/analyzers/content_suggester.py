"""
Content Suggester - AI-powered content suggestions
"""
from datetime import datetime
from typing import List, Dict
from app.services.ai.openai_service import OpenAIService
from app.models.product import Product
from app.schemas.generation import SuggestionResponse, SuggestionItem
from app.core.logging import logger


class ContentSuggester:
    """Generate AI-powered content suggestions for products"""

    def __init__(self):
        self.openai_service = OpenAIService()

    async def generate_suggestions(self, product: Product) -> SuggestionResponse:
        """
        Generate content suggestions for a product

        Args:
            product: Product model instance

        Returns:
            SuggestionResponse with AI-generated suggestions
        """
        try:
            logger.info(f"Generating content suggestions for: {product.name}")

            # Get suggestions from OpenAI
            suggestions_data = await self.openai_service.generate_content_suggestions(
                product_name=product.name,
                product_description=product.description or product.short_description or "",
                category=product.category
            )

            # Convert to SuggestionItem objects
            suggestion_items = []
            for idx, suggestion in enumerate(suggestions_data):
                item = SuggestionItem(
                    title=suggestion.get("title", f"Content Idea {idx + 1}"),
                    description=suggestion.get("description", ""),
                    content_type=suggestion.get("content_type", "blog"),
                    relevance_score=self._calculate_relevance_score(suggestion, product),
                    key_points=suggestion.get("key_points", []),
                    suggested_tone=self._determine_tone(product, suggestion),
                    estimated_engagement=suggestion.get("engagement_potential", "medium")
                )
                suggestion_items.append(item)

            # Sort by relevance score
            suggestion_items.sort(key=lambda x: x.relevance_score, reverse=True)

            return SuggestionResponse(
                product_id=product.id,
                product_name=product.name,
                suggestions=suggestion_items,
                generated_at=datetime.utcnow()
            )

        except Exception as e:
            logger.error(f"Failed to generate suggestions: {str(e)}")
            raise

    def _calculate_relevance_score(self, suggestion: Dict, product: Product) -> float:
        """Calculate relevance score for a suggestion"""
        score = 0.5  # Base score

        # Higher score for high engagement potential
        engagement = suggestion.get("engagement_potential", "medium").lower()
        if engagement == "high":
            score += 0.3
        elif engagement == "medium":
            score += 0.15

        # Bonus for matching category
        if product.category and product.category.lower() in suggestion.get("description", "").lower():
            score += 0.1

        # Bonus for actionable content
        if len(suggestion.get("key_points", [])) >= 3:
            score += 0.1

        return min(score, 1.0)  # Cap at 1.0

    def _determine_tone(self, product: Product, suggestion: Dict) -> str:
        """Determine appropriate tone based on product and suggestion"""
        content_type = suggestion.get("content_type", "").lower()

        # Instagram and social media are more casual
        if content_type in ["instagram", "social", "twitter"]:
            return "friendly"

        # Blogs can vary by category
        if product.category:
            category_lower = product.category.lower()
            if any(keyword in category_lower for keyword in ["tech", "business", "professional"]):
                return "professional"
            elif any(keyword in category_lower for keyword in ["fashion", "lifestyle", "beauty"]):
                return "casual"

        return "professional"  # Default
