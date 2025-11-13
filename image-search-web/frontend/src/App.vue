<template>
  <div class="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
    <!-- Header -->
    <header class="bg-white shadow-sm">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
        <h1 class="text-3xl font-bold text-gray-900">
          🔍 CLIP Image Search
        </h1>
        <p class="mt-1 text-sm text-gray-600">
          Search through furniture images using natural language or upload an image
        </p>
      </div>
    </header>

    <!-- Main Content -->
    <main class="max-w-full mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <!-- Search Interface -->
      <div class="bg-white rounded-lg shadow-md p-6 mb-8">
        <!-- Search Tabs -->
        <div class="flex border-b border-gray-200 mb-6">
          <button
            @click="searchMode = 'text'"
            :class="[
              'px-4 py-2 font-medium text-sm transition-colors',
              searchMode === 'text'
                ? 'border-b-2 border-indigo-500 text-indigo-600'
                : 'text-gray-500 hover:text-gray-700'
            ]"
          >
            Text Search
          </button>
          <button
            @click="searchMode = 'advanced'"
            :class="[
              'px-4 py-2 font-medium text-sm transition-colors ml-8',
              searchMode === 'advanced'
                ? 'border-b-2 border-indigo-500 text-indigo-600'
                : 'text-gray-500 hover:text-gray-700'
            ]"
          >
            Advanced Text Search
          </button>
          <button
            @click="searchMode = 'image'"
            :class="[
              'px-4 py-2 font-medium text-sm transition-colors ml-8',
              searchMode === 'image'
                ? 'border-b-2 border-indigo-500 text-indigo-600'
                : 'text-gray-500 hover:text-gray-700'
            ]"
          >
            Image Search
          </button>
        </div>

        <!-- Text Search -->
        <div v-if="searchMode === 'text'" class="space-y-4">
          <div>
            <label for="text-query" class="block text-sm font-medium text-gray-700 mb-2">
              Search Query
            </label>
            <div class="flex gap-2">
              <input
                id="text-query"
                v-model="textQuery"
                type="text"
                placeholder="e.g., comfortable office chair, modern dining table..."
                class="flex-1 px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                @keyup.enter="searchByText"
              />
              <button
                @click="searchByText"
                :disabled="loading || !textQuery.trim()"
                class="px-6 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
              >
                {{ loading ? 'Searching...' : 'Search' }}
              </button>
            </div>
          </div>
        </div>

        <!-- Advanced Text Search -->
        <div v-else-if="searchMode === 'advanced'" class="space-y-4">
          <div>
            <div class="flex items-center justify-between mb-4">
              <label class="block text-sm font-medium text-gray-700">
                Weighted Queries
              </label>
              <button
                @click="addQuery"
                class="px-3 py-1 text-sm bg-green-600 text-white rounded hover:bg-green-700 transition-colors"
              >
                + Add Query
              </button>
            </div>

            <div class="space-y-3">
              <div
                v-for="(query, index) in advancedQueries"
                :key="index"
                class="flex gap-2 items-start p-3 bg-gray-50 rounded-lg"
              >
                <div class="flex-1">
                  <input
                    v-model="query.text"
                    type="text"
                    :placeholder="`Query ${index + 1} (e.g., comfortable office chair)`"
                    class="w-full px-3 py-2 border border-gray-300 rounded focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                  />
                </div>
                <div class="w-32">
                  <input
                    v-model.number="query.weight"
                    type="number"
                    step="0.1"
                    placeholder="Weight"
                    class="w-full px-3 py-2 border border-gray-300 rounded focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
                  />
                </div>
                <button
                  @click="removeQuery(index)"
                  :disabled="advancedQueries.length === 1"
                  class="px-3 py-2 text-red-600 hover:bg-red-50 rounded transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                  title="Remove query"
                >
                  <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" />
                  </svg>
                </button>
              </div>
            </div>

            <div class="mt-4 p-3 bg-blue-50 border border-blue-200 rounded-lg">
              <p class="text-sm text-blue-800">
                <strong>Tip:</strong> Use positive weights to emphasize features (e.g., "modern": 1.0) and negative weights to exclude features (e.g., "vintage": -0.5)
              </p>
            </div>

            <button
              @click="searchAdvanced"
              :disabled="loading || !isAdvancedQueryValid"
              class="mt-4 w-full px-6 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
            >
              {{ loading ? 'Searching...' : 'Search with Weighted Queries' }}
            </button>
          </div>
        </div>

        <!-- Image Search -->
        <div v-else class="space-y-4">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-2">
              Upload Image
            </label>
            <div class="flex items-center gap-4">
              <label
                class="flex-1 flex flex-col items-center px-4 py-6 bg-white border-2 border-gray-300 border-dashed rounded-lg cursor-pointer hover:border-indigo-500 transition-colors"
              >
                <svg class="w-12 h-12 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" />
                </svg>
                <span class="mt-2 text-sm text-gray-600">
                  {{ uploadedImage ? uploadedImage.name : 'Click to upload image' }}
                </span>
                <input
                  type="file"
                  class="hidden"
                  accept="image/*"
                  @change="handleImageUpload"
                />
              </label>
              <button
                @click="searchByImage"
                :disabled="loading || !uploadedImage"
                class="px-6 py-2 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors"
              >
                {{ loading ? 'Searching...' : 'Search' }}
              </button>
            </div>
            <div v-if="uploadedImagePreview" class="mt-4">
              <img :src="uploadedImagePreview" alt="Preview" class="max-w-xs rounded-lg shadow-md" />
            </div>
          </div>
        </div>

        <!-- Max Results Setting -->
        <div class="mt-6 flex items-center gap-4">
          <label for="max-results" class="text-sm font-medium text-gray-700">
            Max Results:
          </label>
          <select
            id="max-results"
            v-model="maxResults"
            class="px-3 py-1 border border-gray-300 rounded-md focus:ring-2 focus:ring-indigo-500 focus:border-transparent"
          >
            <option :value="5">5</option>
            <option :value="10">10</option>
            <option :value="20">20</option>
            <option :value="50">50</option>
            <option :value="100">100</option>
            <option :value="1000">1000</option>
            <option :value="2048">2048</option>
            <option :value="5000">5000</option>
          </select>
        </div>
      </div>

      <!-- Error Message -->
      <div v-if="error" class="bg-red-50 border border-red-200 rounded-lg p-4 mb-8">
        <p class="text-red-800">{{ error }}</p>
      </div>

      <!-- Results Grid -->
      <div v-if="results.length > 0">
        <h2 class="text-2xl font-bold text-gray-900 mb-4">
          Results ({{ results.length }})
        </h2>
        <div class="grid grid-cols-2 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5 xl:grid-cols-8 gap-4">
          <div
            v-for="result in results"
            :key="result.image_path"
            @click="openModal(result)"
            class="group cursor-pointer bg-white rounded-lg shadow-md overflow-hidden hover:shadow-xl transition-shadow"
          >
            <div class="aspect-square overflow-hidden bg-gray-100">
              <img
                :src="getImageUrl(result.image_path)"
                :alt="result.category"
                class="w-full h-full object-cover group-hover:scale-110 transition-transform duration-300"
              />
            </div>
            <div class="p-3">
              <p class="text-xs font-medium text-gray-900 truncate">
                {{ result.category }}
              </p>
              <p class="text-xs text-gray-500 mt-1">
                Score: {{ result.similarity.toFixed(3) }}
              </p>
            </div>
          </div>
        </div>
      </div>

      <!-- Empty State -->
      <div v-else-if="!loading" class="text-center py-12">
        <svg class="mx-auto h-24 w-24 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
        </svg>
        <h3 class="mt-4 text-lg font-medium text-gray-900">No results yet</h3>
        <p class="mt-2 text-sm text-gray-500">
          Start by entering a search query or uploading an image
        </p>
      </div>
    </main>

    <!-- Image Modal -->
    <ImageModal
      v-if="selectedImage"
      :image="selectedImage"
      :all-results="results"
      @close="closeModal"
      @navigate="navigateModal"
    />
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import ImageModal from './components/ImageModal.vue'

const searchMode = ref('text')
const textQuery = ref('')
const uploadedImage = ref(null)
const uploadedImagePreview = ref(null)
const maxResults = ref(10)
const loading = ref(false)
const error = ref(null)
const results = ref([])
const selectedImage = ref(null)

// Advanced search
const advancedQueries = ref([
  { text: '', weight: 1.0 }
])

const isAdvancedQueryValid = computed(() => {
  return advancedQueries.value.some(q => q.text.trim() !== '')
})

async function searchByText() {
  if (!textQuery.value.trim()) return

  loading.value = true
  error.value = null
  results.value = []

  try {
    const response = await fetch('/api/search/text', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        query: textQuery.value,
        top_k: maxResults.value,
      }),
    })

    if (!response.ok) {
      throw new Error('Search failed')
    }

    results.value = await response.json()
  } catch (err) {
    error.value = 'Failed to perform search. Please try again.'
    console.error(err)
  } finally {
    loading.value = false
  }
}

async function searchByImage() {
  if (!uploadedImage.value) return

  loading.value = true
  error.value = null
  results.value = []

  try {
    const formData = new FormData()
    formData.append('file', uploadedImage.value)
    formData.append('top_k', maxResults.value)

    const response = await fetch('/api/search/image', {
      method: 'POST',
      body: formData,
    })

    if (!response.ok) {
      throw new Error('Search failed')
    }

    results.value = await response.json()
  } catch (err) {
    error.value = 'Failed to perform image search. Please try again.'
    console.error(err)
  } finally {
    loading.value = false
  }
}

function handleImageUpload(event) {
  const file = event.target.files[0]
  if (file) {
    uploadedImage.value = file
    const reader = new FileReader()
    reader.onload = (e) => {
      uploadedImagePreview.value = e.target.result
    }
    reader.readAsDataURL(file)
  }
}

function openModal(result) {
  selectedImage.value = result
}

function closeModal() {
  selectedImage.value = null
}

function navigateModal(direction) {
  const currentIndex = results.value.findIndex(
    r => r.image_path === selectedImage.value.image_path
  )

  if (direction === 'next' && currentIndex < results.value.length - 1) {
    selectedImage.value = results.value[currentIndex + 1]
  } else if (direction === 'prev' && currentIndex > 0) {
    selectedImage.value = results.value[currentIndex - 1]
  }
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
  return `/api/image/${imagePath.replace('dataset-big/', '')}`
}

function addQuery() {
  advancedQueries.value.push({ text: '', weight: 1.0 })
}

function removeQuery(index) {
  if (advancedQueries.value.length > 1) {
    advancedQueries.value.splice(index, 1)
  }
}

async function searchAdvanced() {
  if (!isAdvancedQueryValid.value) return

  loading.value = true
  error.value = null
  results.value = []

  try {
    // Filter out empty queries
    const queries = advancedQueries.value
      .filter(q => q.text.trim() !== '')
      .map(q => ({
        query: q.text.trim(),
        weight: q.weight || 0
      }))

    const response = await fetch('/api/search/advanced', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        queries: queries,
        top_k: maxResults.value,
      }),
    })

    if (!response.ok) {
      throw new Error('Advanced search failed')
    }

    results.value = await response.json()
  } catch (err) {
    error.value = 'Failed to perform advanced search. Please try again.'
    console.error(err)
  } finally {
    loading.value = false
  }
}
</script>
