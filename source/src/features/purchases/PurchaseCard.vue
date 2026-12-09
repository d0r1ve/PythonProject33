<script setup>
import { computed, onMounted, onUnmounted, ref } from "vue";
import { useRouter } from "vue-router";
import { apiRequest } from "../../core/http/api_client";

const props = defineProps({
  purchase: { type: Object, required: true },
});

const emit = defineEmits(["updated"]);
const router = useRouter();
const nowMs = ref(Date.now());
let timer = null;

const secondsLeft = computed(() => {
  const diff = Math.floor((new Date(props.purchase.expires_at).getTime() - nowMs.value) / 1000);
  return Math.max(0, diff);
});

const displayStatus = computed(() => (
  props.purchase.status === "pending" && secondsLeft.value <= 0
    ? "expired"
    : props.purchase.status
));

const openPay = () => {
  if (!props.purchase.payment_link) return;
  const parsed = new URL(props.purchase.payment_link, window.location.origin);
  if (parsed.pathname === "/pay") {
    router.push(`${parsed.pathname}${parsed.search}`);
  } else {
    window.location.href = props.purchase.payment_link;
  }
};

const toggleStep = async (step) => {
  await apiRequest(`/api/steps/${step.id}/complete`, {
    method: "POST",
    body: { recipe_id: props.purchase.recipe.id, completed: !step.completed },
  });
  const prog = await apiRequest(`/api/purchase/${props.purchase.id}/progress`);
  emit("updated", { id: props.purchase.id, ...prog });
};

onMounted(() => {
  timer = setInterval(() => {
    nowMs.value = Date.now();
  }, 1000);
});

onUnmounted(() => {
  if (timer) clearInterval(timer);
});
</script>

<template>
  <article class="panel-surface">
    <div class="page-header">
      <router-link :to="`/recipes/${purchase.recipe.id}`" class="recipe-card-title">
        {{ purchase.recipe.title }}
      </router-link>
      <span>{{ purchase.amount }} ₽ — {{ displayStatus }}</span>
    </div>
    <div v-if="displayStatus === 'pending' && secondsLeft > 0" class="page-header">
      <span class="field-label">Ожидает оплаты ({{ secondsLeft }} сек.)</span>
      <button type="button" class="btn btn-primary" @click="openPay">Перейти к оплате</button>
    </div>
    <div v-if="displayStatus === 'paid'" class="field-group">
      <span class="field-label">
        Прогресс: {{ purchase.completed_steps }} из {{ purchase.total_steps }}
      </span>
      <progress
        class="progress-native"
        :value="purchase.completed_steps"
        :max="Math.max(1, purchase.total_steps)"
      />
      <label v-for="step in purchase.steps" :key="step.id" class="recipe-meta">
        <input type="checkbox" :checked="step.completed" @change="toggleStep(step)">
        <span>{{ step.order }}. {{ step.title }}</span>
      </label>
    </div>
  </article>
</template>
