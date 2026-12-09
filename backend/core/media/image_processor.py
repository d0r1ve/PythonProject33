"""Pillow-обработка изображений: оригинал, водяной знак и 350x200 WebP."""

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from uuid import uuid4
from django.conf import settings
from PIL import Image, ImageDraw, ImageOps
from core.media.font_resolver import load_cyrillic_font


@dataclass(frozen=True)
class ProcessedImagePaths:
    """Относительные пути к файлам в MEDIA_ROOT для одной фотографии рецепта."""

    original_path: str
    path: str
    thumbnail: str


class RecipeImageProcessor:
    """Сервис генерации, перегенерации и физического удаления файлов рецепта."""

    THUMB_SIZE = (350, 200)

    def process_new_image(self, raw_bytes: bytes, ext: str, recipe_id: int, title: str) -> ProcessedImagePaths:
        """Сохраняет оригинал и генерирует watermark + миниатюру 350x200 webp."""
        token = uuid4().hex
        base_dir = f"recipes/{recipe_id}"
        orig_rel = f"{base_dir}/originals/{token}{ext}"
        orig_abs = self._abs_path(orig_rel)
        orig_abs.parent.mkdir(parents=True, exist_ok=True)
        orig_abs.write_bytes(raw_bytes)
        wm_rel, thumb_rel = self._render_variants(raw_bytes, ext, base_dir, title)
        return ProcessedImagePaths(original_path=orig_rel, path=wm_rel, thumbnail=thumb_rel)

    def regenerate_watermark(self, original_rel: str, recipe_id: int, title: str) -> tuple[str, str]:
        """Перегенерирует изображение с водяным знаком и миниатюру из оригинала."""
        orig_abs = self._abs_path(original_rel)
        raw_bytes = orig_abs.read_bytes()
        ext = orig_abs.suffix.lower() or ".jpg"
        return self._render_variants(raw_bytes, ext, f"recipes/{recipe_id}", title)

    def delete_files(self, paths: list[str]) -> None:
        """Физически удаляет перечисленные относительные пути из MEDIA_ROOT."""
        for rel in paths:
            if not rel:
                continue
            target = self._abs_path(rel)
            if target.is_file():
                target.unlink()

    def _render_variants(self, raw: bytes, ext: str, base_dir: str, title: str) -> tuple[str, str]:
        """Создаёт копию с водяным знаком в правом нижнем углу и WebP-миниатюру."""
        token = uuid4().hex
        wm_rel = f"{base_dir}/watermarked/{token}{ext}"
        thumb_rel = f"{base_dir}/thumbnails/{token}.webp"
        with Image.open(BytesIO(raw)) as src:
            oriented = ImageOps.exif_transpose(src).convert("RGBA")
            font_size = max(20, int(min(oriented.size) * 0.045))
            watermarked = self._draw_watermark(oriented, title, font_size)
            self._save_formatted(watermarked, self._abs_path(wm_rel), ext)
            contained = ImageOps.contain(oriented, self.THUMB_SIZE, Image.Resampling.LANCZOS)
            thumb_marked = self._draw_watermark(contained, title, 14)
            canvas = Image.new("RGBA", self.THUMB_SIZE, (0, 0, 0, 0))
            offset = ((self.THUMB_SIZE[0] - thumb_marked.width) // 2,
                      (self.THUMB_SIZE[1] - thumb_marked.height) // 2)
            canvas.paste(thumb_marked, offset, thumb_marked)
            thumb_abs = self._abs_path(thumb_rel)
            thumb_abs.parent.mkdir(parents=True, exist_ok=True)
            canvas.save(thumb_abs, format="WEBP", quality=85)
        return wm_rel, thumb_rel

    def _draw_watermark(self, image: Image.Image, text: str, font_size: int) -> Image.Image:
        """Накладывает читаемый полупрозрачный текст с названием в правом нижнем углу."""
        layer = Image.new("RGBA", image.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(layer)
        font = load_cyrillic_font(font_size)
        bbox = draw.textbbox((0, 0), text, font=font)
        text_w, text_h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        margin = max(8, int(min(image.size) * 0.025))
        x = max(4, image.width - text_w - margin)
        y = max(4, image.height - text_h - margin)
        draw.text((x + 1, y + 1), text, font=font, fill=(0, 0, 0, 140))
        draw.text((x, y), text, font=font, fill=(255, 255, 255, 200))
        return Image.alpha_composite(image.copy(), layer)

    @staticmethod
    def _save_formatted(img: Image.Image, target: Path, ext: str) -> None:
        """Сохраняет обработанное изображение в исходном формате."""
        target.parent.mkdir(parents=True, exist_ok=True)
        if ext in {".jpg", ".jpeg"}:
            img.convert("RGB").save(target, format="JPEG", quality=90)
        elif ext == ".png":
            img.save(target, format="PNG")
        else:
            img.save(target, format="WEBP", quality=90)

    @staticmethod
    def _abs_path(rel_path: str) -> Path:
        """Преобразует относительный путь медиа в безопасный путь внутри MEDIA_ROOT."""
        return Path(settings.MEDIA_ROOT) / rel_path.lstrip("/")
