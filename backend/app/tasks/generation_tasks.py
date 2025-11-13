"""
Content Generation Tasks
"""
from celery import Task
from app.core.celery_app import celery_app
from app.core.logging import logger
from typing import Dict, List


class CallbackTask(Task):
    """Base task with progress tracking"""

    def on_success(self, retval, task_id, args, kwargs):
        logger.info(f"Task {task_id} succeeded with result: {retval}")

    def on_failure(self, exc, task_id, args, kwargs, einfo):
        logger.error(f"Task {task_id} failed with exception: {exc}")


@celery_app.task(bind=True, base=CallbackTask, name="generate_content")
def generate_content_task(self, request_data: Dict):
    """
    Background task to generate content

    Args:
        request_data: Dictionary with generation parameters
    """
    try:
        from app.services.generators.blog_generator import BlogGenerator
        from app.services.generators.instagram_generator import InstagramGenerator
        from app.models.product import Product
        from app.models.content import Content, ContentType, ContentStatus
        from app.core.database import AsyncSessionLocal
        import asyncio

        # Update progress
        self.update_state(
            state="PROGRESS",
            meta={"progress": 10, "current_step": "Initializing..."}
        )

        # Extract parameters
        product_ids = request_data.get("product_ids", [])
        content_type = request_data.get("content_type")
        template_id = request_data.get("template_id")
        tone = request_data.get("tone", "professional")

        logger.info(f"Generating {content_type} content for {len(product_ids)} products")

        # Use async context
        async def generate():
            async with AsyncSessionLocal() as db:
                results = []

                for idx, product_id in enumerate(product_ids):
                    # Update progress
                    progress = 10 + (idx / len(product_ids)) * 80
                    self.update_state(
                        state="PROGRESS",
                        meta={
                            "progress": progress,
                            "current_step": f"Generating content for product {product_id}..."
                        }
                    )

                    # Get product
                    from sqlalchemy import select
                    result = await db.execute(
                        select(Product).where(Product.id == product_id)
                    )
                    product = result.scalar_one_or_none()

                    if not product:
                        logger.warning(f"Product {product_id} not found, skipping")
                        continue

                    try:
                        # Generate content based on type
                        if content_type == ContentType.BLOG.value:
                            generator = BlogGenerator()
                            content_data = await generator.generate_blog(product, tone=tone)
                        elif content_type == ContentType.INSTAGRAM.value:
                            generator = InstagramGenerator()
                            content_data = await generator.generate_instagram_post(
                                product,
                                tone=tone,
                                template_id=template_id
                            )
                        else:
                            raise ValueError(f"Unsupported content type: {content_type}")

                        # Save to database
                        db_content = Content(
                            product_id=product.id,
                            template_id=template_id,
                            content_type=content_type,
                            status=ContentStatus.READY,
                            title=content_data.get("title"),
                            body=content_data.get("body"),
                            caption=content_data.get("caption"),
                            hashtags=content_data.get("hashtags", []),
                            meta_description=content_data.get("meta_description"),
                            keywords=content_data.get("keywords", []),
                            generation_params=request_data
                        )

                        db.add(db_content)
                        await db.commit()
                        await db.refresh(db_content)

                        results.append({
                            "content_id": db_content.id,
                            "product_id": product.id,
                            "status": "success"
                        })

                    except Exception as e:
                        logger.error(f"Failed to generate content for product {product_id}: {str(e)}")
                        results.append({
                            "product_id": product_id,
                            "status": "failed",
                            "error": str(e)
                        })

                return results

        # Run async function
        loop = asyncio.get_event_loop()
        results = loop.run_until_complete(generate())

        # Update final progress
        self.update_state(
            state="PROGRESS",
            meta={"progress": 100, "current_step": "Complete!"}
        )

        logger.info(f"Content generation complete. Generated {len(results)} items")

        return {
            "success": True,
            "total": len(product_ids),
            "generated": len([r for r in results if r.get("status") == "success"]),
            "failed": len([r for r in results if r.get("status") == "failed"]),
            "results": results
        }

    except Exception as e:
        logger.error(f"Content generation task failed: {str(e)}")
        raise


@celery_app.task(name="generate_image")
def generate_image_task(prompt: str, output_path: str):
    """
    Background task to generate images using Nano Banana

    Args:
        prompt: Image generation prompt
        output_path: Path to save generated image
    """
    try:
        from app.services.ai.gemini_service import GeminiService
        import asyncio

        logger.info(f"Generating image with prompt: {prompt}")

        async def generate():
            gemini_service = GeminiService()
            image_data = await gemini_service.generate_image(prompt)

            # Save image
            if image_data:
                with open(output_path, "wb") as f:
                    f.write(image_data[0])  # Get first image
                return output_path

            raise Exception("No image data returned")

        loop = asyncio.get_event_loop()
        result = loop.run_until_complete(generate())

        logger.info(f"Image generated and saved to: {result}")
        return {"success": True, "image_path": result}

    except Exception as e:
        logger.error(f"Image generation failed: {str(e)}")
        raise
