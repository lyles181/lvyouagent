<template>
  <div class="app-shell">
    <div class="app-glow glow-one"></div>
    <div class="app-glow glow-two"></div>
    <RouterView />
  </div>
</template>

<script setup lang="ts">
import { RouterView } from 'vue-router'
</script>
