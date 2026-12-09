<script setup>
import AppIcon from "../../ui/components/AppIcon.vue";

const props = defineProps({
  form: { type: Object, required: true },
  errors: { type: Object, required: true },
  onClearError: { type: Function, default: () => {} },
  onClearListErrors: { type: Function, default: () => {} },
});

const addStep = () => {
  props.form.steps.push({ title: "", description: "" });
  props.onClearError("steps");
};

const removeStep = (idx) => {
  props.form.steps.splice(idx, 1);
  props.onClearListErrors("steps");
};
</script>

<template>
  <div class="field-group">
    <div class="page-header">
      <h2 class="modal-title">Шаги приготовления</h2>
      <button type="button" class="btn btn-secondary-soft" @click="addStep">+ Шаг</button>
    </div>
    <span v-for="msg in errors.steps" :key="msg" class="field-error">{{ msg }}</span>
    <div v-for="(step, idx) in form.steps" :key="idx" class="dynamic-row">
      <div class="field-group">
        <input
          v-model="step.title"
          type="text"
          placeholder="Заголовок (до 40)"
          class="input"
          :class="{ 'is-invalid': errors[`steps.${idx}.title`] }"
          @input="onClearError(`steps.${idx}.title`)"
        >
        <span
          v-for="msg in errors[`steps.${idx}.title`]"
          :key="msg"
          class="field-error"
        >{{ msg }}</span>
      </div>
      <div class="field-group">
        <input
          v-model="step.description"
          type="text"
          placeholder="Описание (до 255)"
          class="input"
          :class="{ 'is-invalid': errors[`steps.${idx}.description`] }"
          @input="onClearError(`steps.${idx}.description`)"
        >
        <span
          v-for="msg in errors[`steps.${idx}.description`]"
          :key="msg"
          class="field-error"
        >{{ msg }}</span>
      </div>
      <button type="button" class="icon-btn" aria-label="Удалить шаг" @click="removeStep(idx)">
        <AppIcon name="delete" />
      </button>
    </div>
  </div>
</template>
