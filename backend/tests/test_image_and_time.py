"""Модульные тесты форматирования времени, bcrypt и сервиса изображений."""

from io import BytesIO
from pathlib import Path
import tempfile
from django.conf import settings
from django.test import TestCase, override_settings
from PIL import Image
from core.formatting.time_formatter import format_cooking_time
from core.media.image_processor import RecipeImageProcessor
from core.media.image_validator import validate_uploaded_image
from core.security.password_engine import SecurityEngine
from tests.helpers import make_test_image


class SecurityAndFormattingTests(TestCase):
    """Проверяет нативный bcrypt с обрезкой 72 байт и склонения времени."""

    def test_time_formatting_russian_pluralization(self) -> None:
        self.assertEqual(format_cooking_time(120), "2 часа")
        self.assertEqual(format_cooking_time(80), "1 час 20 минут")
        self.assertEqual(format_cooking_time(25), "25 минут")
        self.assertEqual(format_cooking_time(60), "1 час")
        self.assertEqual(format_cooking_time(1), "1 минута")

    def test_bcrypt_handles_long_utf8_password(self) -> None:
        long_pass = "П" * 60 + "A#1"
        hashed = SecurityEngine.hash_password(long_pass)
        self.assertTrue(SecurityEngine.verify_password(long_pass, hashed))
        self.assertFalse(SecurityEngine.verify_password("Wrong#1", hashed))


class ImageProcessorTests(TestCase):
    """Проверяет валидацию 500x500, миниатюру 350x200 webp и удаление файлов."""

    def test_rejects_small_image(self) -> None:
        small = make_test_image(size=(300, 300))
        with self.assertRaises(ValueError):
            validate_uploaded_image(small)

    def test_creates_350x200_webp_and_regenerates_watermark(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            with override_settings(MEDIA_ROOT=tmp):
                processor = RecipeImageProcessor()
                raw = validate_uploaded_image(make_test_image("pasta.png", (800, 600)))
                paths = processor.process_new_image(raw, ".png", 10, "Паста")
                thumb_abs = Path(settings.MEDIA_ROOT) / paths.thumbnail
                self.assertTrue(thumb_abs.is_file())
                with Image.open(thumb_abs) as thumb:
                    self.assertEqual(thumb.size, (350, 200))
                    self.assertEqual(thumb.format, "WEBP")
                new_wm, new_thumb = processor.regenerate_watermark(paths.original_path, 10, "Рамен")
                self.assertNotEqual(new_wm, paths.path)
                self.assertTrue((Path(tmp) / new_thumb).is_file())
                processor.delete_files([paths.original_path, new_wm, new_thumb])
                self.assertFalse((Path(tmp) / paths.original_path).exists())
