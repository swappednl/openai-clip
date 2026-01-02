<template>
  <div
    class="fixed inset-0 overflow-auto z-50 flex items-center justify-center bg-black bg-opacity-90 p-2"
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
    <div class="max-w-[calc(100vw-12rem)] w-full grid grid-cols-1 md:grid-cols-[1fr_500px] gap-6">
      <!-- Image Container with Click Navigation -->
      <div class="relative mb-4 bg-black rounded-lg overflow-hidden">
        <div class="flex items-center justify-center h-full relative">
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
            :src="getImageUrl(image.image_path)"
            :alt="image.category"
            class="max-h-[70vh] w-full object-contain"
          />
        </div>
      </div>

      <!-- Image Information -->
      <div class="bg-white rounded-lg shadow-lg p-2 col-auto">
        <div class="grid grid-cols-1 md:grid-cols-2 gap-2">
          <div>
            <div class="flex items-center justify-between">
              <h3 class="text-sm font-medium text-gray-500 uppercase tracking-wide">Category</h3>
              <button
                @click="copyToClipboard(image.category, 'category')"
                class="text-gray-400 hover:text-gray-600 transition-colors p-1"
                :title="copiedField === 'category' ? 'Copied!' : 'Copy to clipboard'"
              >
                <svg v-if="copiedField === 'category'" class="w-4 h-4 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                </svg>
                <svg v-else class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                </svg>
              </button>
            </div>
            <p class="mt-1 text-lg font-semibold text-gray-900">{{ image.category }}</p>
          </div>

          <div>
            <div class="flex items-center justify-between">
              <h3 class="text-sm font-medium text-gray-500 uppercase tracking-wide">
                {{ image.query_scores ? 'Aggregated Score' : 'Similarity Score' }}
              </h3>
              <button
                @click="copyToClipboard(image.similarity.toFixed(4), 'similarity')"
                class="text-gray-400 hover:text-gray-600 transition-colors p-1"
                :title="copiedField === 'similarity' ? 'Copied!' : 'Copy to clipboard'"
              >
                <svg v-if="copiedField === 'similarity'" class="w-4 h-4 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                </svg>
                <svg v-else class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                </svg>
              </button>
            </div>
            <p class="mt-1 text-lg font-semibold text-gray-900">{{ image.similarity.toFixed(4) }}</p>
          </div>

          <div>
            <div class="flex items-center justify-between">
              <h3 class="text-sm font-medium text-gray-500 uppercase tracking-wide">Filename</h3>
              <button
                @click="copyToClipboard(image.filename, 'filename')"
                class="text-gray-400 hover:text-gray-600 transition-colors p-1"
                :title="copiedField === 'filename' ? 'Copied!' : 'Copy to clipboard'"
              >
                <svg v-if="copiedField === 'filename'" class="w-4 h-4 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                </svg>
                <svg v-else class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                </svg>
              </button>
            </div>
            <p class="mt-1 text-sm text-gray-900 font-mono break-all">{{ image.filename }}</p>
          </div>

          <div>
            <div class="flex items-center justify-between">
              <h3 class="text-sm font-medium text-gray-500 uppercase tracking-wide">Rank</h3>
              <button
                @click="copyToClipboard(`#${image.rank} of ${allResults.length}`, 'rank')"
                class="text-gray-400 hover:text-gray-600 transition-colors p-1"
                :title="copiedField === 'rank' ? 'Copied!' : 'Copy to clipboard'"
              >
                <svg v-if="copiedField === 'rank'" class="w-4 h-4 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                </svg>
                <svg v-else class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                </svg>
              </button>
            </div>
            <p class="mt-1 text-lg font-semibold text-gray-900">#{{ image.rank }} of {{ allResults.length }}</p>
          </div>

          <div>
            <div class="flex items-center justify-between">
              <h3 class="text-sm font-medium text-gray-500 uppercase tracking-wide">Image Path</h3>
              <button
                @click="copyToClipboard(image.image_path, 'path')"
                class="text-gray-400 hover:text-gray-600 transition-colors p-1"
                :title="copiedField === 'path' ? 'Copied!' : 'Copy to clipboard'"
              >
                <svg v-if="copiedField === 'path'" class="w-4 h-4 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
                </svg>
                <svg v-else class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
                </svg>
              </button>
            </div>
            <p class="mt-1 text-xs text-gray-600 font-mono break-all">{{ image.image_path }}</p>
          </div>
        </div>

        <!-- Query Score Breakdown (for Advanced Search) -->
        <div v-if="image.query_scores && image.query_scores.length > 0" class="mt-6 pt-6 border-t border-gray-200">
          <div class="flex items-center justify-between mb-4">
            <h3 class="text-lg font-semibold text-gray-900">Query Score Breakdown</h3>
            <button
              @click="copyToClipboard(formatQueryScores(image.query_scores), 'query_scores')"
              class="text-gray-400 hover:text-gray-600 transition-colors p-1"
              :title="copiedField === 'query_scores' ? 'Copied!' : 'Copy breakdown'"
            >
              <svg v-if="copiedField === 'query_scores'" class="w-4 h-4 text-green-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
              </svg>
              <svg v-else class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
              </svg>
            </button>
          </div>

          <div class="space-y-3">
            <div
              v-for="(queryScore, index) in image.query_scores"
              :key="index"
              class="p-4 bg-gray-50 rounded-lg"
            >
              <div class="flex items-start justify-between mb-2">
                <p class="text-sm font-medium text-gray-900 flex-1">
                  "{{ queryScore.query }}"
                </p>
                <span
                  :class="[
                    'px-2 py-1 text-xs font-semibold rounded',
                    queryScore.weight >= 0
                      ? 'bg-green-100 text-green-800'
                      : 'bg-red-100 text-red-800'
                  ]"
                >
                  Weight: {{ queryScore.weight >= 0 ? '+' : '' }}{{ queryScore.weight.toFixed(2) }}
                </span>
              </div>

              <div class="grid grid-cols-2 gap-3 mt-2 text-sm">
                <div>
                  <span class="text-gray-500">Base Score:</span>
                  <span class="ml-2 font-mono text-gray-900">{{ queryScore.score.toFixed(4) }}</span>
                </div>
                <div>
                  <span class="text-gray-500">Weighted:</span>
                  <span
                    :class="[
                      'ml-2 font-mono font-semibold',
                      queryScore.weighted_score >= 0 ? 'text-green-700' : 'text-red-700'
                    ]"
                  >
                    {{ queryScore.weighted_score >= 0 ? '+' : '' }}{{ queryScore.weighted_score.toFixed(4) }}
                  </span>
                </div>
              </div>

              <!-- Calculation display -->
              <div class="mt-2 pt-2 border-t border-gray-200 text-xs text-gray-600 font-mono">
                {{ queryScore.score.toFixed(4) }} × {{ queryScore.weight.toFixed(2) }} = {{ queryScore.weighted_score.toFixed(4) }}
              </div>
            </div>
          </div>

          <!-- Aggregated calculation -->
          <div class="mt-4 p-4 bg-indigo-50 border-2 border-indigo-200 rounded-lg">
            <div class="flex items-center justify-between mb-2">
              <h4 class="text-sm font-semibold text-indigo-900">Final Aggregated Score</h4>
            </div>
            <div class="text-sm font-mono text-indigo-800">
              <span v-for="(queryScore, index) in image.query_scores" :key="index">
                <span v-if="index > 0"> + </span>
                <span :class="queryScore.weighted_score >= 0 ? 'text-green-700' : 'text-red-700'">
                  {{ queryScore.weighted_score >= 0 ? '+' : '' }}{{ queryScore.weighted_score.toFixed(4) }}
                </span>
              </span>
              <span class="mx-2">=</span>
              <span class="font-bold text-indigo-900">{{ image.similarity.toFixed(4) }}</span>
            </div>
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
import { computed, ref, onMounted, onUnmounted } from 'vue'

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

const copiedField = ref(null)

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

async function copyToClipboard(text, field) {
  try {
    await navigator.clipboard.writeText(text)
    copiedField.value = field
    // Reset the copied state after 2 seconds
    setTimeout(() => {
      copiedField.value = null
    }, 2000)
  } catch (err) {
    console.error('Failed to copy:', err)
  }
}

function formatQueryScores(queryScores) {
  let text = 'Query Score Breakdown:\n\n'
  queryScores.forEach((qs, index) => {
    text += `Query ${index + 1}: "${qs.query}"\n`
    text += `  Weight: ${qs.weight.toFixed(2)}\n`
    text += `  Base Score: ${qs.score.toFixed(4)}\n`
    text += `  Weighted Score: ${qs.weighted_score.toFixed(4)}\n`
    text += `  Calculation: ${qs.score.toFixed(4)} × ${qs.weight.toFixed(2)} = ${qs.weighted_score.toFixed(4)}\n\n`
  })
  const total = queryScores.reduce((sum, qs) => sum + qs.weighted_score, 0)
  text += `Final Aggregated Score: ${total.toFixed(4)}`
  return text
}

function getImageUrl(imagePath) {
  // Check if it's an absolute path (starts with / or contains :/)
  if (imagePath.startsWith('/') || imagePath.includes(':/')) {
    // For absolute paths, use file:// protocol
    if (imagePath.startsWith('/')) {
      return `file://${imagePath}`
    }
    // Already has a protocol (file://, http://, etc.)
    return imagePath
  }
  // For relative paths, use the API endpoint
  return `/api/image/${imagePath.replace('dataset-selection/', '')}`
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
