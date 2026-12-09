<script setup>
import { resolveMediaUrl } from "../../core/http/api_client";

defineProps({
  existingImages: { type: Array, required: true },
  newImages: { type: Array, required: true },
  deleteIds: { type: Array, required: true },
  defaultChoice: { type: String, required: true },
  errors: { type: Object, required: true },
});

const emit = defineEmits(["add-files", "toggle-delete", "remove-new", "update:defaultChoice"]);

const onFileChange = (event) => {
  const files = Array.from(event.target.files || []);
  emit("add-files", files);
  event.target.value = "";
};
</script>

<template>
  <div class="field-group">
    <label class="field-label">Изображения (минимум 2, мин. 500x500, до 2 МБ)</label>
    <input
      type="file"
      multiple
      accept=".jpg,.jpeg,.png,.webp"
      class="input"
      :class="{ 'is-invalid': errors.images }"
      @change="onFileChange"
    >
    <span v-for="msg in errors.images" :key="msg" class="field-error">{{ msg }}</span>
    <div class="thumb-strip">
      <div v-for="img in existingImages" :key="img.id" class="field-group">
        <img :src="resolveMediaUrl(img.thumbnail)" alt="Фото" class="recipe-thumb">
        <label class="recipe-meta">
          <input
            type="radio"
            name="default_choice"
            :disabled="deleteIds.includes(img.id)"
            :checked="defaultChoice === `existing:${img.id}`"
            @change="emit('update:defaultChoice', `existing:${img.id}`)"
          >
          <span>По умолчанию</span>
        </label>
        <label class="recipe-meta">
          <input
            type="checkbox"
            :checked="deleteIds.includes(img.id)"
            @change="emit('toggle-delete', img.id)"
          >
          <span>Удалить</span>
        </label>
      </div>
      <div v-for="(item, idx) in newImages" :key="idx" class="field-group">
        <img :src="item.previewUrl" alt="Превью" class="recipe-thumb">
        <label class="recipe-meta">
          <input
            type="radio"
            name="default_choice"
            :checked="defaultChoice === `new:${idx}`"
            @change="emit('update:defaultChoice', `new:${idx}`)"
          >
          <span>По умолчанию</span>
        </label>
        <button type="button" class="btn btn-secondary-soft" @click="emit('remove-new', idx)">
          Убрать
        </button>
      </div>
    </div>
  </div>
</template>
