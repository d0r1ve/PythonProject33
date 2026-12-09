<script setup>
import { onMounted, ref } from "vue";
import { apiRequest } from "../../core/http/api_client";
import PurchaseCard from "./PurchaseCard.vue";

const purchases = ref([]);

const loadPurchases = async () => {
  const res = await apiRequest("/api/purchases");
  purchases.value = res.data || [];
};

const applyProgressUpdate = (updated) => {
  purchases.value = purchases.value.map((p) => (
    p.id === updated.id
      ? { ...p, total_steps: updated.total_steps, completed_steps: updated.completed_steps, steps: updated.steps }
      : p
  ));
};

onMounted(loadPurchases);
</script>

<template>
  <header class="page-header">
    <h1 class="page-title">Мои покупки</h1>
  </header>
  <div v-if="purchases.length" class="field-group">
    <PurchaseCard
      v-for="item in purchases"
      :key="item.id"
      :purchase="item"
      @updated="applyProgressUpdate"
    />
  </div>
  <div v-else class="panel-surface">У вас пока нет покупок.</div>
</template>
