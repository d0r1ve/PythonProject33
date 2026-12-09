const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const PASS_ALLOWED_RE = /^[A-Za-z0-9#_\-$]+$/;
const ALLOWED_UNITS = new Set(["шт", "л", "кг", "мг", "ст.л."]);

/**
 * Проверяет поля формы входа до отправки на сервер.
 */
export function validateLoginForm({ email, password }) {
  const errors = {};
  if (!email.trim() || !EMAIL_RE.test(email.trim())) {
    errors.email = ["Введите корректный email."];
  }
  if (!password) {
    errors.password = ["Введите пароль."];
  }
  return errors;
}

/**
 * Проверяет форму регистрации: email, имя, сложность пароля, повтор и чекбокс.
 */
export function validateRegisterForm({ email, name, password, passwordConfirm, agree }) {
  const errors = {};
  if (!name.trim()) errors.name = ["Введите имя."];
  if (!email.trim() || !EMAIL_RE.test(email.trim())) {
    errors.email = ["Укажите валидный email."];
  }
  if (
    password.length < 5
    || !PASS_ALLOWED_RE.test(password)
    || !/[a-z]/.test(password)
    || !/[A-Z]/.test(password)
    || !/[#_\-$]/.test(password)
  ) {
    errors.password = ["Минимум 5 символов: латиница, строчная, прописная и #, _, -, $."];
  }
  if (passwordConfirm !== password) {
    errors.passwordConfirm = ["Пароли не совпадают."];
  }
  if (!agree) {
    errors.agree = ["Необходимо согласиться с правилами платформы."];
  }
  return errors;
}

/**
 * Проверяет поля рецепта, ингредиентов, шагов и изображений на клиенте.
 */
export function validateRecipeClient(form, totalImages) {
  const errors = {};
  const title = form.title.trim();
  const desc = form.description.trim();
  if (!title || title.length > 20) errors.title = ["Название обязательно (до 20 символов)."];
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
  if (form.price !== "" && Number(form.price) !== 0 && Number(form.price) <= 100) {
    errors.price = ["Цена должна быть пустой/0 или больше 100."];
  }
  if (totalImages < 2) errors.images = ["Необходимо минимум 2 изображения."];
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
  form.steps.forEach((step, idx) => {
    if (!step.title.trim() || step.title.trim().length > 40) {
      errors[`steps.${idx}.title`] = ["Заголовок шага до 40 символов."];
    }
    if (!step.description.trim() || step.description.trim().length > 255) {
      errors[`steps.${idx}.description`] = ["Описание шага до 255 символов."];
    }
  });
  return errors;
}
