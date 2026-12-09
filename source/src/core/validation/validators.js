import { validateRecipeClient } from "./recipe_validators";

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const PASS_ALLOWED_RE = /^[A-Za-z0-9#_\-$]+$/;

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

export { validateRecipeClient };
