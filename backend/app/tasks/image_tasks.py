"""
Image Processing Tasks
"""
from app.core.celery_app import celery_app
from app.core.logging import logger


@celery_app.task(name="compose_instagram_image")
def compose_instagram_image_task(
    template_path: str,
    product_image_path: str,
    output_path: str,
    config: dict = None
):
    """
    Compose Instagram image in background

    Args:
        template_path: Path to template image
        product_image_path: Path to product image
        output_path: Path to save composed image
        config: Composition configuration
    """
    try:
        from app.services.media.image_composer import ImageComposer
        import asyncio

        logger.info("Composing Instagram image")

        async def compose():
            composer = ImageComposer()
            result_path = await composer.compose_instagram_post(
                template_path=template_path,
                product_image_path=product_image_path,
                config=config or {}
            )
            return result_path

        loop = asyncio.get_event_loop()
        result = loop.run_until_complete(compose())

        logger.info(f"Image composed successfully: {result}")
        return {"success": True, "image_path": result}

    except Exception as e:
        logger.error(f"Image composition failed: {str(e)}")
        raise
