import io

import pytest
from PIL import Image


class _StubModel:
    def __init__(self):
        self.calls = []

    def generate_content(self, content_parts, generation_config=None):
        self.calls.append(
            {
                "content_parts": content_parts,
                "generation_config": generation_config,
            }
        )

        class _Resp:
            parts = []

        return _Resp()


@pytest.mark.asyncio
async def test_generate_room_transformation_accepts_creativity_and_passes_temperature():
    # Import inside test to avoid import-time side effects elsewhere
    from services.image_generation_service import ImageGenerationService

    # Build a minimal valid image payload
    img = Image.new("RGB", (8, 8), color=(255, 255, 255))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    image_bytes = buf.getvalue()

    svc = ImageGenerationService.__new__(ImageGenerationService)
    svc.model_pro = _StubModel()

    def _build_transformation_prompt(transformation_prompt, style, resolution):
        return "prompt"

    svc._build_transformation_prompt = _build_transformation_prompt

    result = await ImageGenerationService.generate_room_transformation(
        svc,
        input_image_bytes=image_bytes,
        transformation_prompt="do something",
        style="custom",
        creativity=0.0,
        seed=123,
        resolution="256x256",
        reference_images=None,
        use_grounding=False,
    )

    assert isinstance(result, dict)
    assert "generated_images" in result
    assert len(svc.model_pro.calls) == 1

    gen_cfg = svc.model_pro.calls[0]["generation_config"]
    assert gen_cfg is not None
    assert getattr(gen_cfg, "temperature", None) == 0.0
