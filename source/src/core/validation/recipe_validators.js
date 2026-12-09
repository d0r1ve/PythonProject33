const ALLOWED_UNITS = new Set(["шт", "л", "кг", "мг", "ст.л."]);

function validateRecipeBaseFields(form, totalImages, errors) {
  const title = form.title.trim();
  const desc = form.description.trim();
  if (!title || title.length > 20) {
    errors.title = ["Название обязательно (до 20 символов)."];
  }
  if (desc.length < 50 || desc.length > 250) {
    errors.description = ["Описание должно быть от 50 до 250 символов."];
  }
  if (!Number.isInteger(Number(form.cooking_time)) || Number(form.cooking_time) <= 0) {
    errors.cooking_time = ["Укажите время в минутах (> 0)."];
  }
  if (!["легко", "средне", "сложно"].includes(form.difficulty)) {
    errors.difficulty = ["Выберите сложность."];
  }
  if (!form.category_id) errors.category_id = ["Выберите категорию."];
  if (form.price !== "" && form.price !== null && form.price !== undefined) {
    const numPrice = Number(String(form.price).replace(",", "."));
    if (!Number.isFinite(numPrice) || numPrice < 0) {
      errors.price = ["Цена не может быть отрицательной."];
    } else if (numPrice !== 0 && numPrice <= 100) {
      errors.price = ["Цена должна быть пустой/0 или больше 100."];
    }
  }
  if (totalImages < 2) errors.images = ["Необходимо минимум 2 изображения."];
}

function validateRecipeItems(form, errors) {
  if (!form.ingredients.length) {
    errors.ingredients = ["Добавьте хотя бы один ингредиент."];
  }
  const seenIngredients = new Set();
  form.ingredients.forEach((item, idx) => {
    if (!item.id) {
      errors[`ingredients.${idx}.id`] = ["Выберите ингредиент."];
    } else if (seenIngredients.has(String(item.id))) {
      errors[`ingredients.${idx}.id`] = ["Дубликат ингредиента в рецепте."];
    } else {
      seenIngredients.add(String(item.id));
    }
    const qty = Number(String(item.quantity ?? "").replace(",", "."));
    if (!Number.isFinite(qty) || qty <= 0) {
      errors[`ingredients.${idx}.quantity`] = ["Количество должно быть > 0."];
    }
    if (!ALLOWED_UNITS.has(item.unit)) {
      errors[`ingredients.${idx}.unit`] = ["Недопустимая единица измерения."];
    }
  });
  if (!form.steps.length) {
    errors.steps = ["Добавьте хотя бы один шаг приготовления."];
  }
  form.steps.forEach((step, idx) => {
    if (!step.title.trim() || step.title.trim().length > 40) {
      errors[`steps.${idx}.title`] = ["Заголовок шага до 40 символов."];
    }
    if (!step.description.trim() || step.description.trim().length > 255) {
      errors[`steps.${idx}.description`] = ["Описание шага до 255 символов."];
    }
  });
}

/**
 * Проверяет поля рецепта, наличие и валидность ингредиентов, шагов и фото на клиенте.
 */
export function validateRecipeClient(form, totalImages) {
  const errors = {};
  validateRecipeBaseFields(form, totalImages, errors);
  validateRecipeItems(form, errors);
  return errors;
}
