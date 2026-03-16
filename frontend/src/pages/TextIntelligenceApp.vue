<template>
  <div class="space-y-6">
    <section class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
      <h2 class="mb-2 text-sm font-semibold text-slate-900 dark:text-slate-50">
        Most used words this week
      </h2>
      <p class="mb-4 text-xs text-slate-500 dark:text-slate-400">
        Word cloud sized by usage frequency across transcripts.
      </p>
      <div class="h-72">
        <canvas ref="cloudCanvas"></canvas>
      </div>
    </section>

    <section class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
      <div class="mb-3 flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 class="text-sm font-semibold text-slate-900 dark:text-slate-50">
            Keyword breakdown
          </h2>
          <p class="text-xs text-slate-500 dark:text-slate-400">
            Top keywords in captions and transcripts this week.
          </p>
        </div>
        <input
          v-model="search"
          type="text"
          placeholder="Filter keywords…"
          class="w-full rounded-md border border-slate-200 bg-white px-3 py-2 text-xs text-slate-900 shadow-sm outline-none transition-colors duration-200 ease-in-out focus:border-primary-500 focus:ring-1 focus:ring-primary-500 dark:border-slate-700 dark:bg-slate-900 dark:text-slate-50 sm:w-64"
        />
      </div>
      <div class="overflow-x-auto rounded-lg border border-slate-100 dark:border-slate-800">
        <table class="min-w-full divide-y divide-slate-100 text-xs dark:divide-slate-800">
          <thead class="bg-slate-50 dark:bg-slate-900/60">
            <tr>
              <th
                v-for="col in columns"
                :key="col.key"
                @click="setSort(col.key)"
                class="cursor-pointer px-3 py-2 text-left text-[11px] font-medium uppercase tracking-wide text-slate-500 dark:text-slate-400"
              >
                {{ col.label }}
                <span v-if="sortBy === col.key">
                  {{ sortDir === 'asc' ? '▲' : '▼' }}
                </span>
              </th>
            </tr>
          </thead>
          <tbody class="divide-y divide-slate-100 dark:divide-slate-800">
            <tr
              v-for="kw in filteredKeywords"
              :key="kw.word"
              :class="[
                'hover:bg-slate-50 dark:hover:bg-slate-900/60',
                highlighted === kw.word ? 'bg-primary-50/80 dark:bg-primary-900/30' : ''
              ]"
              :id="`kw-${kw.word}`"
            >
              <td class="px-3 py-2 text-slate-500 dark:text-slate-400">
                {{ kw.rank }}
              </td>
              <td class="px-3 py-2 font-medium text-slate-900 dark:text-slate-50">
                {{ kw.word }}
              </td>
              <td class="px-3 py-2 text-slate-700 dark:text-slate-100">
                {{ kw.count }}
              </td>
              <td class="px-3 py-2 text-slate-700 dark:text-slate-100">
                {{ kw.percentage.toFixed(1) }}%
              </td>
              <td class="px-3 py-2">
                <div class="h-2 w-full rounded-full bg-slate-100 dark:bg-slate-800">
                  <div
                    class="h-2 rounded-full bg-primary-500"
                    :style="{ width: `${kw.percentage * 3}px` }"
                  />
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>

    <section class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
      <h2 class="mb-2 text-sm font-semibold text-slate-900 dark:text-slate-50">
        Top hashtags this week
      </h2>
      <p class="mb-4 text-xs text-slate-500 dark:text-slate-400">
        Hashtags ranked by video volume.
      </p>
      <div class="space-y-2">
        <div
          v-for="row in data.hashtags"
          :key="row.hashtag"
          class="flex items-center gap-3 rounded-lg bg-slate-50 px-3 py-2 text-xs dark:bg-slate-900/60"
        >
          <div
            class="flex h-7 w-7 items-center justify-center rounded-full text-[11px] font-semibold"
            :class="[
              row.rank === 1
                ? 'bg-amber-500 text-white'
                : row.rank === 2
                ? 'bg-slate-300 text-slate-900'
                : row.rank === 3
                ? 'bg-amber-700 text-amber-50'
                : 'bg-slate-200 text-slate-700 dark:bg-slate-800 dark:text-slate-200'
            ]"
          >
            {{ row.rank }}
          </div>
          <div class="flex-1">
            <div class="font-semibold text-slate-900 dark:text-slate-50">
              {{ row.hashtag }}
            </div>
            <div class="text-[11px] text-slate-500 dark:text-slate-400">
              {{ formatCount(row.video_count) }} videos
            </div>
            <div class="mt-1 h-1.5 w-full rounded-full bg-slate-100 dark:bg-slate-800">
              <div
                class="h-1.5 rounded-full bg-primary-500"
                :style="{ width: `${(row.video_count / maxHashtag) * 100}%` }"
              />
            </div>
          </div>
        </div>
      </div>
    </section>

    <section class="rounded-xl border border-slate-200 bg-white p-4 shadow-sm dark:border-slate-800 dark:bg-slate-900">
      <h2 class="mb-1 text-sm font-semibold text-slate-900 dark:text-slate-50">
        Top phrases from video transcripts
      </h2>
      <p class="mb-3 text-xs text-slate-500 dark:text-slate-400">
        Two-word combinations appearing most often.
      </p>
      <div class="overflow-hidden rounded-lg border border-slate-100 dark:border-slate-800">
        <table class="min-w-full divide-y divide-slate-100 text-xs dark:divide-slate-800">
          <thead class="bg-slate-50 dark:bg-slate-900/60">
            <tr>
              <th class="px-3 py-2 text-left text-[11px] font-medium uppercase tracking-wide text-slate-500 dark:text-slate-400">
                Rank
              </th>
              <th class="px-3 py-2 text-left text-[11px] font-medium uppercase tracking-wide text-slate-500 dark:text-slate-400">
                Phrase
              </th>
              <th class="px-3 py-2 text-left text-[11px] font-medium uppercase tracking-wide text-slate-500 dark:text-slate-400">
                Count
              </th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="row in data.bigrams"
              :key="row.phrase"
              class="odd:bg-white even:bg-slate-50 dark:odd:bg-slate-900 dark:even:bg-slate-900/60"
            >
              <td class="px-3 py-2 text-slate-500 dark:text-slate-400">
                {{ row.rank }}
              </td>
              <td class="px-3 py-2 text-slate-900 dark:text-slate-50">
                {{ row.phrase }}
              </td>
              <td class="px-3 py-2 text-slate-700 dark:text-slate-100">
                {{ row.count }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  </div>
</template>

<script setup>
import { onBeforeUnmount, onMounted, reactive, ref, computed } from 'vue'
import {
  Chart,
  registerables
} from 'chart.js'
import WordCloud from 'chartjs-chart-wordcloud'

Chart.register(...registerables, WordCloud)

const cloudCanvas = ref(null)
let chartInstance = null

const data = reactive({
  keywords: [],
  hashtags: [],
  bigrams: [],
  word_cloud_data: []
})

const search = ref('')
const sortBy = ref('rank')
const sortDir = ref('asc')
const highlighted = ref(null)

const columns = [
  { key: 'rank', label: 'Rank' },
  { key: 'word', label: 'Word' },
  { key: 'count', label: 'Count' },
  { key: 'percentage', label: '% of total' },
  { key: 'bar', label: 'Bar' }
]

const filteredKeywords = computed(() => {
  let rows = data.keywords.slice(0, 50)
  if (search.value) {
    const q = search.value.toLowerCase()
    rows = rows.filter((k) => k.word.toLowerCase().includes(q))
  }
  rows.sort((a, b) => {
    const dir = sortDir.value === 'asc' ? 1 : -1
    if (sortBy.value === 'word') {
      return a.word.localeCompare(b.word) * dir
    }
    if (sortBy.value === 'percentage') {
      return (a.percentage - b.percentage) * dir
    }
    if (sortBy.value === 'count') {
      return (a.count - b.count) * dir
    }
    return (a.rank - b.rank) * dir
  })
  return rows
})

const maxHashtag = computed(() =>
  data.hashtags.reduce(
    (max, h) => (h.video_count > max ? h.video_count : max),
    0
  )
)

function formatCount(v) {
  if (!v && v !== 0) return '—'
  const n = Number(v)
  if (n >= 1_000_000) return (n / 1_000_000).toFixed(1) + 'M'
  if (n >= 1_000) return (n / 1_000).toFixed(1) + 'K'
  return String(n)
}

function setSort(key) {
  if (key === 'bar') return
  if (sortBy.value === key) {
    sortDir.value = sortDir.value === 'asc' ? 'desc' : 'asc'
  } else {
    sortBy.value = key
    sortDir.value = 'asc'
  }
}

function scrollToWord(word) {
  highlighted.value = word
  const el = document.getElementById(`kw-${word}`)
  if (el) {
    el.scrollIntoView({ behavior: 'smooth', block: 'center' })
  }
  setTimeout(() => {
    if (highlighted.value === word) highlighted.value = null
  }, 2000)
}

function buildCloud() {
  if (!cloudCanvas.value) return
  if (chartInstance) {
    chartInstance.destroy()
  }
  const words = data.word_cloud_data
  const max = words.reduce((m, w) => (w.value > m ? w.value : m), 0)
  chartInstance = new Chart(cloudCanvas.value.getContext('2d'), {
    type: 'wordCloud',
    data: {
      labels: words.map((w) => w.text),
      datasets: [
        {
          data: words.map((w) => w.value),
          color: '#7c3aed'
        }
      ]
    },
    options: {
      plugins: {
        legend: { display: false },
        tooltip: { enabled: false }
      },
      elements: {
        word: {
          color(context) {
            const value = context.raw
            const intensity = max ? value / max : 0
            const alpha = 0.4 + intensity * 0.6
            return `rgba(124, 58, 237, ${alpha})`
          }
        }
      },
      onClick(evt, elements) {
        if (!elements.length) return
        const idx = elements[0].index
        const label = words[idx]?.text
        if (label) scrollToWord(label)
      }
    }
  })
}

onMounted(async () => {
  const res = await fetch('/src/mock/text-intelligence.json')
  const json = await res.json()
  data.keywords = json.keywords
  data.hashtags = json.hashtags
  data.bigrams = json.bigrams
  data.word_cloud_data = json.word_cloud_data
  buildCloud()
})

onBeforeUnmount(() => {
  if (chartInstance) {
    chartInstance.destroy()
  }
})
</script>

