<template>
  <div
    class="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-90 p-4"
    @click.self="$emit('close')"
  >
    <!-- Close Button -->
    <button
      @click="$emit('close')"
      class="absolute top-4 right-4 text-white hover:text-gray-300 transition-colors z-10"
    >
      <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
      </svg>
    </button>

    <!-- Navigation: Previous -->
    <button
      v-if="!isFirst"
      @click="$emit('navigate', 'prev')"
      class="absolute left-4 top-1/2 -translate-y-1/2 text-white hover:text-gray-300 transition-colors z-10 bg-black bg-opacity-50 rounded-full p-3"
    >
      <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
      </svg>
    </button>

    <!-- Navigation: Next -->
    <button
      v-if="!isLast"
      @click="$emit('navigate', 'next')"
      class="absolute right-4 top-1/2 -translate-y-1/2 text-white hover:text-gray-300 transition-colors z-10 bg-black bg-opacity-50 rounded-full p-3"
    >
      <svg class="w-8 h-8" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 5l7 7-7 7" />
      </svg>
    </button>

    <!-- Modal Content -->
    <div class="max-w-5xl w-full">
      <!-- Image Container with Click Navigation -->
      <div class="relative mb-4 bg-black rounded-lg overflow-hidden">
        <div class="flex">
          <!-- Left half - Previous -->
          <div
            v-if="!isFirst"
            @click="$emit('navigate', 'prev')"
            class="absolute left-0 top-0 bottom-0 w-1/3 cursor-pointer hover:bg-white hover:bg-opacity-10 transition-colors z-10"
          ></div>

          <!-- Right half - Next -->
          <div
            v-if="!isLast"
            @click="$emit('navigate', 'next')"
            class="absolute right-0 top-0 bottom-0 w-1/3 cursor-pointer hover:bg-white hover:bg-opacity-10 transition-colors z-10"
          ></div>

          <!-- Centered Image -->
          <img
            :src="`/api/image/${image.image_path.replace('dataset-big/', '')}`"
            :alt="image.category"
            class="w-full max-h-[70vh] object-contain mx-auto"
          />
        </div>
      </div>

      <!-- Image Information -->
      <div class="bg-white rounded-lg shadow-lg p-6">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div>
            <h3 class="text-sm font-medium text-gray-500 uppercase tracking-wide">Category</h3>
            <p class="mt-1 text-lg font-semibold text-gray-900">{{ image.category }}</p>
          </div>

          <div>
            <h3 class="text-sm font-medium text-gray-500 uppercase tracking-wide">Similarity Score</h3>
            <p class="mt-1 text-lg font-semibold text-gray-900">{{ image.similarity.toFixed(4) }}</p>
          </div>

          <div class="md:col-span-2">
            <h3 class="text-sm font-medium text-gray-500 uppercase tracking-wide">Filename</h3>
            <p class="mt-1 text-sm text-gray-900 font-mono break-all">{{ image.filename }}</p>
          </div>

          <div>
            <h3 class="text-sm font-medium text-gray-500 uppercase tracking-wide">Rank</h3>
            <p class="mt-1 text-lg font-semibold text-gray-900">#{{ image.rank }} of {{ allResults.length }}</p>
          </div>

          <div>
            <h3 class="text-sm font-medium text-gray-500 uppercase tracking-wide">Image Path</h3>
            <p class="mt-1 text-xs text-gray-600 font-mono break-all">{{ image.image_path }}</p>
          </div>
        </div>

        <!-- Navigation Hint -->
        <div class="mt-6 pt-4 border-t border-gray-200">
          <p class="text-sm text-gray-500 text-center">
            <kbd class="px-2 py-1 bg-gray-100 border border-gray-300 rounded text-xs font-mono">←</kbd>
            <kbd class="ml-2 px-2 py-1 bg-gray-100 border border-gray-300 rounded text-xs font-mono">→</kbd>
            <span class="ml-2">Use arrow keys or click image sides to navigate</span>
            <kbd class="ml-4 px-2 py-1 bg-gray-100 border border-gray-300 rounded text-xs font-mono">ESC</kbd>
            <span class="ml-2">to close</span>
          </p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, onUnmounted } from 'vue'

const props = defineProps({
  image: {
    type: Object,
    required: true,
  },
  allResults: {
    type: Array,
    required: true,
  },
})

const emit = defineEmits(['close', 'navigate'])

const currentIndex = computed(() => {
  return props.allResults.findIndex(r => r.image_path === props.image.image_path)
})

const isFirst = computed(() => currentIndex.value === 0)
const isLast = computed(() => currentIndex.value === props.allResults.length - 1)

function handleKeydown(event) {
  switch (event.key) {
    case 'Escape':
      emit('close')
      break
    case 'ArrowLeft':
      if (!isFirst.value) {
        emit('navigate', 'prev')
      }
      break
    case 'ArrowRight':
      if (!isLast.value) {
        emit('navigate', 'next')
      }
      break
  }
}

onMounted(() => {
  document.addEventListener('keydown', handleKeydown)
  // Prevent body scroll when modal is open
  document.body.style.overflow = 'hidden'
})

onUnmounted(() => {
  document.removeEventListener('keydown', handleKeydown)
  // Restore body scroll
  document.body.style.overflow = ''
})
</script>
