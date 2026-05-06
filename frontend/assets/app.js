/* ======================================================================
   BigO — Frontend Application
   SPA with Monaco Editor, Chart.js graphs, and API integration
   ====================================================================== */

// ── Configuration ─────────────────────────────────────────────────────────
const API_BASE = window.location.origin + '/api/v1';

// ── State ─────────────────────────────────────────────────────────────────
let monacoEditor = null;
let currentSubmissionId = null;
let timeChart = null;
let memoryChart = null;

// ── Code Templates ────────────────────────────────────────────────────────
const TEMPLATES = {
    bubble_sort: {
        python: `def bubble_sort(arr):
    n = len(arr)
    for i in range(n):
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
    return arr

# Example usage
data = [64, 34, 25, 12, 22, 11, 90]
print(bubble_sort(data))`,
        java: `public class Main {
    public static void bubbleSort(int[] arr) {
        int n = arr.length;
        for (int i = 0; i < n - 1; i++) {
            for (int j = 0; j < n - i - 1; j++) {
                if (arr[j] > arr[j + 1]) {
                    int temp = arr[j];
                    arr[j] = arr[j + 1];
                    arr[j + 1] = temp;
                }
            }
        }
    }

    public static void main(String[] args) {
        int[] data = {64, 34, 25, 12, 22, 11, 90};
        bubbleSort(data);
    }
}`
    },
    binary_search: {
        python: `def binary_search(arr, target):
    lo, hi = 0, len(arr) - 1
    while lo <= hi:
        mid = (lo + hi) // 2
        if arr[mid] == target:
            return mid
        elif arr[mid] < target:
            lo = mid + 1
        else:
            hi = mid - 1
    return -1

data = list(range(1000))
print(binary_search(data, 497))`,
        java: `public class Main {
    public static int binarySearch(int[] arr, int target) {
        int lo = 0, hi = arr.length - 1;
        while (lo <= hi) {
            int mid = (lo + hi) / 2;
            if (arr[mid] == target) return mid;
            else if (arr[mid] < target) lo = mid + 1;
            else hi = mid - 1;
        }
        return -1;
    }

    public static void main(String[] args) {
        int[] data = new int[1000];
        for (int i = 0; i < 1000; i++) data[i] = i;
        System.out.println(binarySearch(data, 497));
    }
}`
    },
    two_sum: {
        python: `def two_sum(nums, target):
    seen = {}
    for i, num in enumerate(nums):
        complement = target - num
        if complement in seen:
            return [seen[complement], i]
        seen[num] = i
    return []

print(two_sum([2, 7, 11, 15], 9))`,
        java: `import java.util.HashMap;

public class Main {
    public static int[] twoSum(int[] nums, int target) {
        HashMap<Integer, Integer> seen = new HashMap<>();
        for (int i = 0; i < nums.length; i++) {
            int complement = target - nums[i];
            if (seen.containsKey(complement)) {
                return new int[]{seen.get(complement), i};
            }
            seen.put(nums[i], i);
        }
        return new int[]{};
    }

    public static void main(String[] args) {
        int[] result = twoSum(new int[]{2, 7, 11, 15}, 9);
        System.out.println(result[0] + ", " + result[1]);
    }
}`
    },
    fibonacci_dp: {
        python: `def fibonacci(n):
    if n <= 1:
        return n
    dp = [0] * (n + 1)
    dp[0] = 0
    dp[1] = 1
    for i in range(2, n + 1):
        dp[i] = dp[i - 1] + dp[i - 2]
    return dp[n]

print(fibonacci(50))`,
        java: `public class Main {
    public static long fibonacci(int n) {
        if (n <= 1) return n;
        long[] dp = new long[n + 1];
        dp[0] = 0;
        dp[1] = 1;
        for (int i = 2; i <= n; i++) {
            dp[i] = dp[i - 1] + dp[i - 2];
        }
        return dp[n];
    }

    public static void main(String[] args) {
        System.out.println(fibonacci(50));
    }
}`
    },
    nested_loops: {
        python: `def triple_nested(n):
    count = 0
    for i in range(n):
        for j in range(n):
            for k in range(n):
                count += 1
    return count

print(triple_nested(10))`,
        java: `public class Main {
    public static long tripleNested(int n) {
        long count = 0;
        for (int i = 0; i < n; i++) {
            for (int j = 0; j < n; j++) {
                for (int k = 0; k < n; k++) {
                    count++;
                }
            }
        }
        return count;
    }

    public static void main(String[] args) {
        System.out.println(tripleNested(10));
    }
}`
    }
};

// ── Initialize App ────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    initMonaco();
    initNavigation();
    initTemplates();
    initButtons();
    loadHistory();
});

// ── Monaco Editor Setup ──────────────────────────────────────────────────
function initMonaco() {
    require.config({
        paths: { vs: 'https://cdn.jsdelivr.net/npm/monaco-editor@0.45.0/min/vs' }
    });

    require(['vs/editor/editor.main'], function () {
        // Define a custom dark theme
        monaco.editor.defineTheme('bigo-dark', {
            base: 'vs-dark',
            inherit: true,
            rules: [
                { token: 'comment', foreground: '6b7280', fontStyle: 'italic' },
                { token: 'keyword', foreground: 'c084fc' },
                { token: 'string', foreground: '34d399' },
                { token: 'number', foreground: 'f59e0b' },
                { token: 'type', foreground: '60a5fa' },
            ],
            colors: {
                'editor.background': '#0a0a0a',
                'editor.foreground': '#e4e4e7',
                'editor.lineHighlightBackground': '#111111',
                'editor.selectionBackground': '#3b82f630',
                'editorCursor.foreground': '#3b82f6',
                'editorLineNumber.foreground': '#3f3f46',
                'editorLineNumber.activeForeground': '#71717a',
                'editor.inactiveSelectionBackground': '#3b82f615',
                'editorIndentGuide.background': '#1a1a1a',
                'editorIndentGuide.activeBackground': '#2a2a2a',
            }
        });

        monacoEditor = monaco.editor.create(document.getElementById('monaco-editor'), {
            value: TEMPLATES.bubble_sort.python,
            language: 'python',
            theme: 'bigo-dark',
            fontSize: 14,
            fontFamily: "'JetBrains Mono', 'Fira Code', monospace",
            fontLigatures: true,
            lineHeight: 22,
            padding: { top: 16, bottom: 16 },
            minimap: { enabled: false },
            scrollBeyondLastLine: false,
            renderLineHighlight: 'line',
            cursorBlinking: 'smooth',
            cursorSmoothCaretAnimation: 'on',
            smoothScrolling: true,
            roundedSelection: true,
            automaticLayout: true,
            tabSize: 4,
            wordWrap: 'on',
            bracketPairColorization: { enabled: true },
            guides: { indentation: true },
        });
    });
}

// ── Navigation ────────────────────────────────────────────────────────────
function initNavigation() {
    document.querySelectorAll('.nav-link').forEach(link => {
        link.addEventListener('click', () => {
            navigateTo(link.dataset.page);
        });
    });
}

function navigateTo(pageName) {
    // Update nav
    document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
    const activeLink = document.querySelector(`.nav-link[data-page="${pageName}"]`);
    if (activeLink) activeLink.classList.add('active');

    // Update pages
    document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
    const target = document.getElementById(`page-${pageName}`);
    if (target) {
        target.classList.add('active');
        // Re-trigger animation
        target.style.animation = 'none';
        target.offsetHeight; // force reflow
        target.style.animation = '';
    }

    // Special handling
    if (pageName === 'history') loadHistory();
}

// ── Language Selector ─────────────────────────────────────────────────────
document.getElementById('language-selector')?.addEventListener('change', (e) => {
    const lang = e.target.value;
    const ext = lang === 'java' ? 'Main.java' : 'main.py';
    document.getElementById('editor-filename').textContent = ext;

    if (monacoEditor) {
        const model = monacoEditor.getModel();
        monaco.editor.setModelLanguage(model, lang);
    }
});

// ── Templates ─────────────────────────────────────────────────────────────
function initTemplates() {
    document.querySelectorAll('.template-chip').forEach(chip => {
        chip.addEventListener('click', () => {
            const templateKey = chip.dataset.template;
            const lang = document.getElementById('language-selector').value;
            const template = TEMPLATES[templateKey];
            if (template && monacoEditor) {
                monacoEditor.setValue(template[lang] || template.python);
            }
        });
    });
}

// ── Buttons ───────────────────────────────────────────────────────────────
function initButtons() {
    document.getElementById('analyze-btn')?.addEventListener('click', submitCode);
    document.getElementById('back-to-editor')?.addEventListener('click', () => navigateTo('editor'));
    document.getElementById('empty-go-editor')?.addEventListener('click', () => navigateTo('editor'));
}

// ── Submit Code ───────────────────────────────────────────────────────────
async function submitCode() {
    if (!monacoEditor) return;

    const code = monacoEditor.getValue().trim();
    if (!code) return;

    const language = document.getElementById('language-selector').value;
    const btn = document.getElementById('analyze-btn');

    // Show loading state
    btn.disabled = true;
    btn.classList.add('btn-analyzing');
    btn.innerHTML = '<span class="btn-icon">⏳</span><span>Analyzing...</span>';

    // Switch to results page w/ skeleton
    navigateTo('results');
    document.getElementById('results-empty').style.display = 'none';
    document.getElementById('results-skeleton').style.display = 'grid';
    document.getElementById('results-content').style.display = 'none';

    try {
        const response = await fetch(`${API_BASE}/submit`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ code, language }),
        });

        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || 'Submission failed');
        }

        const data = await response.json();
        currentSubmissionId = data.id;

        // Fetch results
        await fetchAndDisplayResults(data.id);

    } catch (error) {
        console.error('Submit error:', error);
        document.getElementById('results-skeleton').style.display = 'none';
        document.getElementById('results-empty').style.display = 'block';
        document.getElementById('results-empty').querySelector('h2').textContent = 'Error';
        document.getElementById('results-empty').querySelector('p').textContent = error.message;
    } finally {
        btn.disabled = false;
        btn.classList.remove('btn-analyzing');
        btn.innerHTML = '<span class="btn-icon">▶</span><span>Analyze</span>';
    }
}

// ── Fetch & Render Results ────────────────────────────────────────────────
async function fetchAndDisplayResults(submissionId) {
    try {
        const response = await fetch(`${API_BASE}/result/${submissionId}`);
        if (!response.ok) throw new Error('Results not ready');
        const data = await response.json();

        // Short delay for skeleton effect
        await new Promise(r => setTimeout(r, 600));

        renderResults(data);
    } catch (error) {
        console.error('Fetch results error:', error);
        document.getElementById('results-skeleton').style.display = 'none';
        document.getElementById('results-empty').style.display = 'block';
    }
}

function renderResults(data) {
    document.getElementById('results-skeleton').style.display = 'none';
    document.getElementById('results-content').style.display = 'block';
    document.getElementById('results-empty').style.display = 'none';

    // -- Complexity values --
    const timeText = data.static_time_complexity || 'Unknown';
    const spaceText = data.static_space_complexity || 'Unknown';

    document.getElementById('val-time').textContent = timeText.split('—')[0].trim();
    document.getElementById('val-space').textContent = spaceText.split('—')[0].trim();
    document.getElementById('val-recursion').textContent = data.has_recursion ? '✓ Detected' : '✗ None';
    document.getElementById('val-recursion').style.color = data.has_recursion ? '#f59e0b' : '#22c55e';

    // Data structures
    const structures = data.detected_structures || [];
    document.getElementById('val-structures').textContent = structures.length > 0
        ? structures.join(', ')
        : 'None detected';

    // -- Complexity bar animation --
    const complexityLevel = getComplexityLevel(timeText);
    setTimeout(() => {
        document.getElementById('bar-time').style.width = complexityLevel + '%';
        document.getElementById('bar-space').style.width = getComplexityLevel(spaceText) + '%';
    }, 100);

    // -- Charts --
    renderTimeChart(data.dynamic_time_points || []);
    renderMemoryChart(data.dynamic_time_points || []);

    // -- Suggestions --
    const sugList = document.getElementById('suggestions-list');
    sugList.innerHTML = '';
    (data.optimization_suggestions || []).forEach(s => {
        const li = document.createElement('li');
        li.textContent = s;
        sugList.appendChild(li);
    });

    // -- Loop details --
    const loopContainer = document.getElementById('loop-details-content');
    loopContainer.innerHTML = '';
    const loops = data.loop_details || [];
    if (loops.length > 0 && loops[0].type) {
        loops.forEach(l => {
            const tag = document.createElement('span');
            tag.className = 'loop-tag';
            tag.textContent = `${l.type} @ line ${l.line} (depth ${l.depth})`;
            loopContainer.appendChild(tag);
        });
    } else if (loops.length > 0 && loops[0].count !== undefined) {
        const tag = document.createElement('span');
        tag.className = 'loop-tag';
        tag.textContent = `${loops[0].count} loop(s), max depth ${loops[0].max_depth}`;
        loopContainer.appendChild(tag);
    } else {
        loopContainer.innerHTML = '<span class="loop-tag">No loops detected</span>';
    }
}

function getComplexityLevel(text) {
    const t = text.toLowerCase();
    if (t.includes('o(1)'))          return 15;
    if (t.includes('log n'))         return 25;
    if (t.includes('o(n)') && !t.includes('n²') && !t.includes('n^') && !t.includes('n log')) return 40;
    if (t.includes('n log n'))       return 55;
    if (t.includes('n²') || t.includes('n^2'))  return 75;
    if (t.includes('n³') || t.includes('n^3'))  return 88;
    if (t.includes('2^n'))           return 95;
    return 50;
}

// ── Chart.js Configuration ────────────────────────────────────────────────
const CHART_DEFAULTS = {
    responsive: true,
    maintainAspectRatio: false,
    animation: { duration: 800, easing: 'easeOutQuart' },
    plugins: {
        legend: { display: false },
        tooltip: {
            backgroundColor: '#111111',
            titleColor: '#ffffff',
            bodyColor: '#a1a1aa',
            borderColor: '#1f1f1f',
            borderWidth: 1,
            cornerRadius: 8,
            padding: 12,
            titleFont: { family: 'Inter', weight: '600' },
            bodyFont: { family: 'JetBrains Mono', size: 12 },
        }
    },
    scales: {
        x: {
            grid: { color: 'rgba(255,255,255,0.04)', drawBorder: false },
            ticks: { color: '#71717a', font: { family: 'JetBrains Mono', size: 11 } },
            title: {
                display: true,
                text: 'Input Size (N)',
                color: '#71717a',
                font: { family: 'Inter', size: 12, weight: '500' }
            }
        },
        y: {
            grid: { color: 'rgba(255,255,255,0.04)', drawBorder: false },
            ticks: { color: '#71717a', font: { family: 'JetBrains Mono', size: 11 } },
        }
    }
};

function renderTimeChart(points) {
    const ctx = document.getElementById('chart-time').getContext('2d');
    if (timeChart) timeChart.destroy();

    const gradient = ctx.createLinearGradient(0, 0, 0, 260);
    gradient.addColorStop(0, 'rgba(59,130,246,0.3)');
    gradient.addColorStop(1, 'rgba(59,130,246,0.0)');

    timeChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: points.map(p => p.input_size),
            datasets: [{
                label: 'Execution Time (ms)',
                data: points.map(p => p.time_ms),
                borderColor: '#3b82f6',
                backgroundColor: gradient,
                fill: true,
                tension: 0.4,
                pointBackgroundColor: '#3b82f6',
                pointBorderColor: '#0a0a0a',
                pointBorderWidth: 2,
                pointRadius: 4,
                pointHoverRadius: 6,
                borderWidth: 2,
            }]
        },
        options: {
            ...CHART_DEFAULTS,
            scales: {
                ...CHART_DEFAULTS.scales,
                y: {
                    ...CHART_DEFAULTS.scales.y,
                    title: {
                        display: true,
                        text: 'Time (ms)',
                        color: '#71717a',
                        font: { family: 'Inter', size: 12, weight: '500' }
                    }
                }
            }
        }
    });
}

function renderMemoryChart(points) {
    const ctx = document.getElementById('chart-memory').getContext('2d');
    if (memoryChart) memoryChart.destroy();

    const gradient = ctx.createLinearGradient(0, 0, 0, 260);
    gradient.addColorStop(0, 'rgba(168,85,247,0.3)');
    gradient.addColorStop(1, 'rgba(168,85,247,0.0)');

    memoryChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: points.map(p => p.input_size),
            datasets: [{
                label: 'Memory (MB)',
                data: points.map(p => p.mem_mb),
                borderColor: '#a855f7',
                backgroundColor: gradient,
                fill: true,
                tension: 0.4,
                pointBackgroundColor: '#a855f7',
                pointBorderColor: '#0a0a0a',
                pointBorderWidth: 2,
                pointRadius: 4,
                pointHoverRadius: 6,
                borderWidth: 2,
            }]
        },
        options: {
            ...CHART_DEFAULTS,
            scales: {
                ...CHART_DEFAULTS.scales,
                y: {
                    ...CHART_DEFAULTS.scales.y,
                    title: {
                        display: true,
                        text: 'Memory (MB)',
                        color: '#71717a',
                        font: { family: 'Inter', size: 12, weight: '500' }
                    }
                }
            }
        }
    });
}

// ── History ───────────────────────────────────────────────────────────────
async function loadHistory() {
    const list = document.getElementById('history-list');
    const empty = document.getElementById('history-empty');

    try {
        const response = await fetch(`${API_BASE}/history`);
        if (!response.ok) throw new Error('Failed to load history');
        const data = await response.json();

        if (data.length === 0) {
            list.innerHTML = '';
            empty.style.display = 'block';
            return;
        }

        empty.style.display = 'none';
        list.innerHTML = data.map(item => `
            <div class="history-item" data-id="${item.id}" onclick="viewHistoryResult('${item.id}')">
                <div class="history-left">
                    <div class="history-code-preview">${escapeHtml(item.code_preview)}</div>
                    <div class="history-meta">
                        <span class="history-lang">${item.language}</span>
                        <span class="history-time">${formatDate(item.created_at)}</span>
                    </div>
                </div>
                <div class="history-right">
                    <span class="status-badge status-${item.status}">${item.status}</span>
                    <span class="history-arrow">→</span>
                </div>
            </div>
        `).join('');

    } catch (error) {
        console.error('History load error:', error);
        list.innerHTML = '';
        empty.style.display = 'block';
    }
}

async function viewHistoryResult(submissionId) {
    navigateTo('results');
    document.getElementById('results-empty').style.display = 'none';
    document.getElementById('results-skeleton').style.display = 'grid';
    document.getElementById('results-content').style.display = 'none';
    await fetchAndDisplayResults(submissionId);
}

// ── Utilities ─────────────────────────────────────────────────────────────
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatDate(dateStr) {
    if (!dateStr || dateStr === 'None') return '';
    try {
        const d = new Date(dateStr);
        const now = new Date();
        const diff = now - d;
        if (diff < 60000) return 'Just now';
        if (diff < 3600000) return Math.floor(diff / 60000) + 'm ago';
        if (diff < 86400000) return Math.floor(diff / 3600000) + 'h ago';
        return d.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
    } catch {
        return '';
    }
}
