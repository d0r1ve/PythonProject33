/**
 * Освобождает object URL у списка новых превью-изображений.
 */
export function revokeImagePreviews(items) {
  items.forEach((item) => {
    if (item.previewUrl) URL.revokeObjectURL(item.previewUrl);
  });
}

/**
 * Выбирает первый доступный кадр по умолчанию (сначала сохранённый, затем новый).
 */
export function pickFallbackDefault(existingImages, deleteIds, newCount) {
  const kept = existingImages.find((img) => !deleteIds.includes(img.id));
  if (kept) return `existing:${kept.id}`;
  if (newCount > 0) return "new:0";
  return "new:0";
}

/**
 * Корректирует defaultChoice после удаления нового изображения по индексу.
 */
export function resolveDefaultAfterNewRemoval(
  currentChoice,
  removedIdx,
  remainingNewCount,
  existingImages,
  deleteIds,
) {
  if (!currentChoice.startsWith("new:")) {
    return currentChoice;
  }
  const selectedIdx = Number(currentChoice.slice(4));
  if (Number.isNaN(selectedIdx) || selectedIdx === removedIdx) {
    return pickFallbackDefault(existingImages, deleteIds, remainingNewCount);
  }
  if (selectedIdx > removedIdx) {
    return `new:${selectedIdx - 1}`;
  }
  return currentChoice;
}

/**
 * Переключает пометку удаления существующего изображения и обновляет defaultChoice.
 */
export function toggleExistingImageDelete(
  imgId,
  deleteIds,
  currentChoice,
  existingImages,
  newCount,
) {
  const isRemoving = !deleteIds.includes(imgId);
  const nextDeleteIds = isRemoving
    ? [...deleteIds, imgId]
    : deleteIds.filter((id) => id !== imgId);
  let nextChoice = currentChoice;
  if (isRemoving && currentChoice === `existing:${imgId}`) {
    nextChoice = pickFallbackDefault(existingImages, nextDeleteIds, newCount);
  } else if (!isRemoving && currentChoice === "new:0" && newCount === 0) {
    nextChoice = `existing:${imgId}`;
  }
  return { nextDeleteIds, nextChoice };
}

/**
 * Проверяет актуальность defaultChoice после добавления новых файлов.
 */
export function ensureValidDefaultChoice(currentChoice, existingImages, deleteIds, newCount) {
  const hasExisting = existingImages.some(
    (img) => !deleteIds.includes(img.id) && currentChoice === `existing:${img.id}`,
  );
  const newIdx = currentChoice.startsWith("new:") ? Number(currentChoice.slice(4)) : -1;
  const hasNew = Number.isInteger(newIdx) && newIdx >= 0 && newIdx < newCount;
  if (hasExisting || hasNew) return currentChoice;
  return pickFallbackDefault(existingImages, deleteIds, newCount);
}
