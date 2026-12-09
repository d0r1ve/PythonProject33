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
 * Заполняет реактивную форму данными рецепта, загруженного с сервера.
 */
export function applyLoadedRecipe(form, data) {
  Object.assign(form, {
    title: data.title,
    description: data.description,
    cooking_time: data.cooking_time,
    difficulty: data.difficulty,
    price: Number(data.price) > 0 ? data.price : "",
    category_id: data.category?.id || "",
    ingredients: (data.ingredients || []).map((i) => ({
      id: i.id,
      quantity: i.quantity,
      unit: i.unit,
    })),
    steps: (data.steps || []).map((s) => ({ title: s.title, description: s.description })),
  });
}

/**
 * Удаляет из карты ошибок конкретное поле без мутации исходного объекта.
 */
export function omitErrorKey(errorsObj, field) {
  if (!errorsObj[field]) return errorsObj;
  const updated = { ...errorsObj };
  delete updated[field];
  return updated;
}

/**
 * Удаляет все индексные ошибки списка (например, при удалении строки).
 */
export function omitErrorPrefix(errorsObj, prefix) {
  const dotPrefix = `${prefix}.`;
  const updated = {};
  Object.entries(errorsObj).forEach(([key, val]) => {
    if (!key.startsWith(dotPrefix)) updated[key] = val;
  });
  return updated;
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
