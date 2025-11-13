"""
OpenAI Service for text generation
"""
from openai import AsyncOpenAI
from typing import List, Dict, Optional
from app.core.config import settings
from app.core.logging import logger


class OpenAIService:
    """Service for interacting with OpenAI API"""

    def __init__(self):
        self.client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
        self.model = settings.OPENAI_MODEL
        self.max_tokens = settings.OPENAI_MAX_TOKENS

    async def generate_text(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ) -> str:
        """Generate text using OpenAI"""
        try:
            messages = []

            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})

            messages.append({"role": "user", "content": prompt})

            response = await self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens or self.max_tokens
            )

            return response.choices[0].message.content

        except Exception as e:
            logger.error(f"OpenAI API error: {str(e)}")
            raise Exception(f"Failed to generate text: {str(e)}")

    async def generate_blog_post(
        self,
        product_name: str,
        product_description: str,
        tone: str = "professional",
        custom_prompt: Optional[str] = None
    ) -> Dict[str, str]:
        """Generate a blog post for a product"""
        system_prompt = f"""You are an expert content writer specializing in product marketing.
        Write engaging, SEO-optimized blog posts in a {tone} tone."""

        if custom_prompt:
            prompt = custom_prompt
        else:
            prompt = f"""
            Write a comprehensive blog post about this product:

            Product Name: {product_name}
            Description: {product_description}

            The blog post should include:
            1. An attention-grabbing title
            2. A compelling introduction
            3. Main content highlighting key features and benefits
            4. A strong conclusion with a call-to-action
            5. SEO meta description (max 160 characters)
            6. 5-10 relevant keywords

            Format your response as JSON with the following structure:
            {{
                "title": "Blog post title",
                "introduction": "Introduction paragraph",
                "body": "Main content (multiple paragraphs)",
                "conclusion": "Conclusion paragraph",
                "meta_description": "SEO meta description",
                "keywords": ["keyword1", "keyword2", ...]
            }}
            """

        try:
            response = await self.generate_text(prompt, system_prompt)
            # Parse JSON response
            import json
            result = json.loads(response)
            return result
        except json.JSONDecodeError:
            # If response is not JSON, return as plain text
            return {
                "title": product_name,
                "body": response,
                "meta_description": product_description[:160],
                "keywords": []
            }

    async def generate_instagram_caption(
        self,
        product_name: str,
        product_description: str,
        tone: str = "friendly",
        include_hashtags: bool = True,
        max_hashtags: int = 10
    ) -> Dict[str, any]:
        """Generate Instagram caption for a product"""
        system_prompt = f"""You are a social media expert specializing in Instagram content.
        Write engaging, authentic captions in a {tone} tone that drive engagement."""

        prompt = f"""
        Create an Instagram caption for this product:

        Product Name: {product_name}
        Description: {product_description}

        Requirements:
        - Keep it concise and engaging (max 150 words)
        - Use emojis appropriately
        - Include a call-to-action
        {"- Suggest " + str(max_hashtags) + " relevant hashtags" if include_hashtags else "- Do not include hashtags"}

        Format your response as JSON:
        {{
            "caption": "The main caption text with emojis",
            "hashtags": ["hashtag1", "hashtag2", ...],
            "call_to_action": "CTA text"
        }}
        """

        try:
            response = await self.generate_text(prompt, system_prompt, temperature=0.8)
            import json
            result = json.loads(response)
            return result
        except json.JSONDecodeError:
            return {
                "caption": response,
                "hashtags": [],
                "call_to_action": "Shop now!"
            }

    async def generate_content_suggestions(
        self,
        product_name: str,
        product_description: str,
        category: Optional[str] = None
    ) -> List[Dict[str, any]]:
        """Generate content ideas for a product"""
        system_prompt = """You are a content strategy expert. Generate creative,
        data-driven content ideas that will engage audiences and drive conversions."""

        prompt = f"""
        Generate 5 diverse content ideas for this product:

        Product Name: {product_name}
        Description: {product_description}
        {f"Category: {category}" if category else ""}

        For each idea, provide:
        - Content type (blog, instagram, video, infographic, etc.)
        - Title/Hook
        - Brief description
        - Target audience
        - Estimated engagement potential (low/medium/high)
        - Key talking points (3-5 bullet points)

        Format as JSON array:
        [
            {{
                "content_type": "type",
                "title": "Title",
                "description": "Description",
                "target_audience": "Audience",
                "engagement_potential": "high/medium/low",
                "key_points": ["point1", "point2", ...]
            }},
            ...
        ]
        """

        try:
            response = await self.generate_text(prompt, system_prompt)
            import json
            suggestions = json.loads(response)
            return suggestions
        except Exception as e:
            logger.error(f"Failed to generate suggestions: {str(e)}")
            return []
