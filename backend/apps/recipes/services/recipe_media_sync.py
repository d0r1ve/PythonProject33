"""Синхронизация изображений рецепта, водяных знаков и файлов на диске."""

from pathlib import Path
from django.core.files.uploadedfile import UploadedFile
from apps.recipes.models.recipe import Recipe, RecipeImage
from core.media.image_processor import RecipeImageProcessor
from core.media.image_validator import validate_uploaded_image


class RecipeMediaSyncService:
    """Управляет загрузкой, удалением, выбором default и обновлением watermark."""

    def __init__(self, processor: RecipeImageProcessor | None = None) -> None:
        self.processor = processor or RecipeImageProcessor()

    def validate_files(self, files: list[UploadedFile]) -> list[tuple[UploadedFile, bytes]]:
        """Проверяет список загружаемых изображений и возвращает буферы байтов."""
        validated: list[tuple[UploadedFile, bytes]] = []
        for file_obj in files:
            raw_bytes = validate_uploaded_image(file_obj)
            validated.append((file_obj, raw_bytes))
        return validated

    def apply_changes(
        self,
        recipe: Recipe,
        new_files: list[tuple[UploadedFile, bytes]],
        delete_ids: list[int],
        default_choice: str | None,
        title_changed: bool,
    ) -> None:
        """Обновляет галерею рецепта: удаляет лишнее, добавляет новое и ставит default."""
        if delete_ids:
            self._remove_images(recipe, delete_ids)
        if title_changed:
            self._refresh_watermarks(recipe)
        created_images: list[RecipeImage] = []
        for file_obj, raw_bytes in new_files:
            ext = Path(file_obj.name or "img.jpg").suffix.lower()
            paths = self.processor.process_new_image(raw_bytes, ext, recipe.id, recipe.title)
            created_images.append(RecipeImage.objects.create(
                recipe=recipe,
                original_path=paths.original_path,
                path=paths.path,
                thumbnail=paths.thumbnail,
                is_default=False,
            ))
        self._assign_default(recipe, created_images, default_choice)

    def delete_all_recipe_files(self, recipe: Recipe) -> None:
        """Удаляет с диска все оригиналы, watermark и миниатюры рецепта."""
        for img in recipe.images.all():
            self.processor.delete_files([img.original_path, img.path, img.thumbnail])

    def _remove_images(self, recipe: Recipe, delete_ids: list[int]) -> None:
        """Удаляет выбранные изображения из БД и физически с диска."""
        to_delete = list(recipe.images.filter(id__in=delete_ids))
        for img in to_delete:
            self.processor.delete_files([img.original_path, img.path, img.thumbnail])
            img.delete()

    def _refresh_watermarks(self, recipe: Recipe) -> None:
        """Перегенерирует водяные знаки и миниатюры из сохранённых оригиналов."""
        for img in recipe.images.all():
            old_files = [img.path, img.thumbnail]
            new_wm, new_thumb = self.processor.regenerate_watermark(
                img.original_path, recipe.id, recipe.title
            )
            img.path = new_wm
            img.thumbnail = new_thumb
            img.save(update_fields=["path", "thumbnail"])
            self.processor.delete_files(old_files)

    @staticmethod
    def _assign_default(recipe: Recipe, created: list[RecipeImage], choice: str | None) -> None:
        """Гарантирует наличие ровно одного изображения по умолчанию."""
        all_imgs = list(recipe.images.all().order_by("id"))
        if not all_imgs:
            return
        selected: RecipeImage | None = None
        if choice and choice.startswith("new:"):
            idx_str = choice.split(":", 1)[1]
            if idx_str.isdigit() and int(idx_str) < len(created):
                selected = created[int(idx_str)]
        elif choice and choice.startswith("existing:"):
            img_id = choice.split(":", 1)[1]
            if img_id.isdigit():
                selected = next((i for i in all_imgs if i.id == int(img_id)), None)
        elif choice and choice.isdigit():
            idx = int(choice)
            if idx < len(created):
                selected = created[idx]
        if selected is None:
            selected = next((i for i in all_imgs if i.is_default), all_imgs[0])
        recipe.images.update(is_default=False)
        selected.is_default = True
        selected.save(update_fields=["is_default"])
        recipe.image_path = selected.path
        recipe.save(update_fields=["image_path"])
