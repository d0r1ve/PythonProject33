import { ref } from "vue";

const toastsRef = ref([]);
const timers = new Map();
let nextId = 1;

/**
 * Управление уведомлениями с автозакрытием и очисткой таймеров.
 */
export function useToastStore() {
  const dismiss = (id) => {
    const timer = timers.get(id);
    if (timer) {
      clearTimeout(timer);
      timers.delete(id);
    }
    toastsRef.value = toastsRef.value.filter((item) => item.id !== id);
  };

  const pushRecipeToast = ({ recipeId, title, durationMs = 5000 }) => {
    const id = nextId++;
    toastsRef.value = [
      ...toastsRef.value,
      { id, recipeId, title, link: `/recipes/${recipeId}` },
    ];
    const timer = setTimeout(() => dismiss(id), durationMs);
    timers.set(id, timer);
  };

  return { toasts: toastsRef, pushRecipeToast, dismiss };
}
