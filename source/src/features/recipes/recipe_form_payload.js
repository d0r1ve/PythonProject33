/**
 * Создаёт чистое начальное состояние полей формы рецепта.
 */
export function createEmptyRecipeForm() {
  return {
    title: "",
    description: "",
    cooking_time: "",
    difficulty: "",
    price: "",
    category_id: "",
    ingredients: [],
    steps: [{ title: "", description: "" }],
  };
}

/**
 * Собирает FormData для создания (POST) или обновления (PUT) рецепта.
 */
export function buildRecipeFormData(form, newImages, deleteIds, defaultChoice) {
  const fd = new FormData();
  ["title", "description", "cooking_time", "difficulty", "price", "category_id"].forEach((key) => {
    fd.append(key, String(form[key] ?? ""));
  });
  fd.append("ingredients", JSON.stringify(form.ingredients));
  fd.append("steps", JSON.stringify(form.steps));
  fd.append("default_image_choice", defaultChoice);
  if (defaultChoice.startsWith("new:")) {
    fd.append("default_image_index", defaultChoice.split(":")[1]);
  }
  if (deleteIds.length) {
    fd.append("delete_image_ids", JSON.stringify(deleteIds));
  }
  newImages.forEach((item) => fd.append("images[]", item.file));
  return fd;
}
