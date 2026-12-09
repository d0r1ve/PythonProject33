<script setup>
import { computed, ref } from "vue";
import { useRoute } from "vue-router";
import { apiRequest } from "../../core/http/api_client";

const route = useRoute();
const card = ref("123456789");
const resultMessage = ref("");
const isError = ref(false);
const isSending = ref(false);

const purchaseIdHash = computed(() => String(route.query.purchase_id || ""));
const amount = computed(() => String(route.query.amount || ""));

const submitPayment = async (statusValue) => {
  isSending.value = true;
  resultMessage.value = "";
  isError.value = false;
  try {
    const res = await apiRequest("/api/webhook", {
      method: "POST",
      body: {
        purchase_id: purchaseIdHash.value,
        status: statusValue,
        card: card.value.trim(),
      },
    });
    resultMessage.value = res.message || "Success";
  } catch (err) {
    isError.value = true;
    resultMessage.value = err.message || "Ошибка оплаты";
  } finally {
    isSending.value = false;
  }
};
</script>

<template>
  <section class="panel-surface">
    <h1 class="page-title">Оплата рецепта</h1>
    <p v-if="amount">Сумма к оплате: <strong>{{ amount }} ₽</strong></p>
    <div class="field-group">
      <label class="field-label">Номер карты (тестовая: 123456789)</label>
      <input v-model="card" type="text" class="input">
    </div>
    <div class="chip-list">
      <button type="button" class="btn btn-primary" :disabled="isSending" @click="submitPayment('paid')">
        Оплатить
      </button>
      <button type="button" class="btn btn-secondary-soft" :disabled="isSending" @click="submitPayment('failed')">
        Отклонить
      </button>
      <router-link to="/purchases" class="btn btn-secondary-soft">К покупкам</router-link>
    </div>
    <p v-if="resultMessage" :class="isError ? 'field-error' : 'field-label'">{{ resultMessage }}</p>
  </section>
</template>
