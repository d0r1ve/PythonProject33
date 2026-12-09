import { ref } from "vue";
import {
  ensureValidDefaultChoice,
  resolveDefaultAfterNewRemoval,
  revokeImagePreviews,
  toggleExistingImageDelete,
} from "./recipe_images_helper";

/**
 * Управляет галереей изображений рецепта и корректным пересчётом defaultChoice.
 */
export function useRecipeImages(clearFieldError) {
  const existingImages = ref([]);
  const newImages = ref([]);
  const deleteIds = ref([]);
  const defaultChoice = ref("new:0");

  const revokeNewPreviews = () => revokeImagePreviews(newImages.value);

  const resetImages = () => {
    revokeNewPreviews();
    existingImages.value = [];
    newImages.value = [];
    deleteIds.value = [];
    defaultChoice.value = "new:0";
  };

  const setExistingImages = (images) => {
    existingImages.value = images || [];
    const def = existingImages.value.find((i) => i.is_default);
    defaultChoice.value = def ? `existing:${def.id}` : "new:0";
  };

  const handleAddFiles = (files) => {
    clearFieldError("images");
    files.forEach((file) => {
      newImages.value.push({ file, previewUrl: URL.createObjectURL(file) });
    });
    defaultChoice.value = ensureValidDefaultChoice(
      defaultChoice.value, existingImages.value, deleteIds.value, newImages.value.length,
    );
  };

  const handleRemoveNew = (idx) => {
    const removed = newImages.value[idx];
    if (removed?.previewUrl) URL.revokeObjectURL(removed.previewUrl);
    newImages.value.splice(idx, 1);
    defaultChoice.value = resolveDefaultAfterNewRemoval(
      defaultChoice.value, idx, newImages.value.length, existingImages.value, deleteIds.value,
    );
  };

  const handleToggleDelete = (imgId) => {
    const { nextDeleteIds, nextChoice } = toggleExistingImageDelete(
      imgId, deleteIds.value, defaultChoice.value, existingImages.value, newImages.value.length,
    );
    deleteIds.value = nextDeleteIds;
    defaultChoice.value = nextChoice;
  };

  const countTotalImages = () => (
    existingImages.value.filter((i) => !deleteIds.value.includes(i.id)).length
    + newImages.value.length
  );

  return {
    existingImages, newImages, deleteIds, defaultChoice,
    revokeNewPreviews, resetImages, setExistingImages,
    handleAddFiles, handleRemoveNew, handleToggleDelete, countTotalImages,
  };
}
