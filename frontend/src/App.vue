<script setup>
import { computed, nextTick, onMounted, onUnmounted, reactive, ref, watch } from "vue";

import { clearSession, getSession, parseApiError, setSession } from "./auth";
import { api, setCurrentUserId } from "./api";
import { defaultTaskName, formatDateTime } from "./datetime";
import LoginPage from "./LoginPage.vue";

const authReady = ref(false);
const isAuthenticated = ref(false);
const loginLoading = ref(false);
const loginError = ref("");
const sessionUser = ref(null);

const activeView = ref("overview");
const detailType = ref("single");
const detailReadOnly = ref(false);
const detailLoading = ref(false);
const selectedTask = ref(null);
const loading = ref(false);
const notice = ref("");
const error = ref("");
const iouThreshold = ref(0.5);

const vendors = ref([]);
const scenarios = ref([]);
const categories = ref([]);
const allTasks = ref([]);
const singleTasks = ref([]);
const batchTasks = ref([]);
const users = ref([]);
const currentUserId = ref(null);
const userSearchKeyword = ref("");
const userStatusFilter = ref("");
const userListPage = ref(1);
const userPageSize = ref(10);
const userJumpPage = ref("");
const userModalVisible = ref(false);
const deleteModalVisible = ref(false);
const deleteSubmitting = ref(false);
const taskPendingDelete = ref(null);
const showPassword = ref(false);
const userFormError = ref("");
const userForm = reactive({
  id: null,
  username: "",
  display_name: "",
  password: "",
  role: "member",
  is_active: true,
});
const vendorSearchKeyword = ref("");
const vendorListPage = ref(1);
const vendorPageSize = ref(10);
const vendorJumpPage = ref("");
const vendorModalVisible = ref(false);
const vendorDeleteModalVisible = ref(false);
const vendorDeleteSubmitting = ref(false);
const vendorPendingDelete = ref(null);
const vendorFormError = ref("");
const vendorForm = reactive({
  id: null,
  name: "",
  color: "#1890ff",
});
const uploadCanvas = ref(null);
const taskListTableRef = ref(null);
const debugCanvasLayout = ref(null);
const gtFileInput = ref(null);
const vendorFileInput = ref(null);
const targetDetecting = ref(false);

const uploadDrag = reactive({
  gt: false,
  vendor: false,
});

const batchGtInput = ref(null);
const batchVendorInput = ref(null);
const batchUploading = ref(false);
let batchOcrGeneration = 0;
const MAX_BATCH_FILES_PER_ROLE = 100;
const BATCH_UPLOAD_CONCURRENCY = 6;

const batchState = reactive({
  gtImages: [],
  predImages: [],
  pairs: [],
  progress: {
    phase: "",
    done: 0,
    total: 0,
  },
});

const singleDebug = reactive({
  mode: "gt",
  gtImage: null,
  vendorImage: null,
  gtBoxes: [],
  vendorBoxes: [],
  results: [],
  comparisons: [],
  score: null,
  savedCases: [],
  isDrawing: false,
  startPoint: null,
  draftBox: null,
  gtPlate: "",
  vendorPlate: "",
  gtImageId: null,
  vendorImageId: null,
  gtTargetCenter: null,
  vendorTargetCenter: null,
  gtTargetFrame: null,
  vendorTargetFrame: null,
});

const form = reactive({
  name: "",
  vendor_id: null,
  scenario_id: null,
  category_id: null,
  camera_point: "",
  reference_frame: "target",
  iou_threshold: 0.5,
});

const sampleRows = [
  { vendor: "厂商 A", color: "#1890ff", f1: 0.9, precision: 0.9, recall: 0.9, tp: 9, fp: 1, fn: 1 },
  { vendor: "厂商 C", color: "#c07614", f1: 0.75, precision: 0.64, recall: 0.9, tp: 9, fp: 5, fn: 1 },
  { vendor: "厂商 B", color: "#3f78b5", f1: 0.75, precision: 1, recall: 0.6, tp: 6, fp: 0, fn: 4 },
  { vendor: "厂商 D", color: "#6d61a4", f1: 0.33, precision: 0.38, recall: 0.3, tp: 3, fp: 5, fn: 7 },
];

const sampleSceneMatrix = [
  ["沿街晾晒", [1, 1, 0.5, 0]],
  ["占道经营", [1, 0.67, 0.8, 0.5]],
  ["渣土车", [0.86, 0.8, 1, 0.4]],
  ["车身广告", [1, 1, 0, 0]],
  ["快递即配违法", [0.8, 0.5, 0.86, 0.5]],
];

const navItems = [
  { key: "overview", label: "首页", icon: "home" },
  { key: "singleList", label: "单组图片调试", icon: "image" },
  { key: "batchList", label: "批量图片集评估", icon: "list" },
  { key: "rules", label: "规则", icon: "doc" },
  {
    key: "systemSettings",
    label: "系统设置",
    icon: "settings",
    children: [
      { key: "settings", label: "用户管理", icon: "users" },
      { key: "vendorSettings", label: "厂商管理", icon: "vendor" },
    ],
  },
];

const navGroupOpen = ref(null);
const accountMenuOpen = ref(false);
const profileForm = reactive({
  display_name: "",
});
const profileAvatarFile = ref(null);
const profileAvatarPreview = ref("");
const profileFormError = ref("");
const profileSaving = ref(false);
const avatarFileInput = ref(null);
const headerAvatarBroken = ref(false);

const currentUser = computed(
  () => sessionUser.value || users.value.find((item) => item.id === currentUserId.value) || null,
);

const filteredUsers = computed(() => {
  const keyword = userSearchKeyword.value.trim().toLowerCase();
  return users.value.filter((item) => {
    if (userStatusFilter.value === "enabled" && !item.is_active) return false;
    if (userStatusFilter.value === "disabled" && item.is_active) return false;
    if (!keyword) return true;
    return item.username.toLowerCase().includes(keyword) || item.display_name.toLowerCase().includes(keyword);
  });
});

const userListTotalPages = computed(() => Math.max(1, Math.ceil(filteredUsers.value.length / userPageSize.value)));

const paginatedUsers = computed(() => {
  const start = (userListPage.value - 1) * userPageSize.value;
  return filteredUsers.value.slice(start, start + userPageSize.value);
});

const filteredVendors = computed(() => {
  const keyword = vendorSearchKeyword.value.trim().toLowerCase();
  return vendors.value.filter((item) => !keyword || item.name.toLowerCase().includes(keyword));
});

const vendorListTotalPages = computed(() => Math.max(1, Math.ceil(filteredVendors.value.length / vendorPageSize.value)));

const paginatedVendors = computed(() => {
  const start = (vendorListPage.value - 1) * vendorPageSize.value;
  return filteredVendors.value.slice(start, start + vendorPageSize.value);
});

const rankingRows = computed(() => {
  const map = new Map();
  allTasks.value.forEach((task) => {
    if (!task.vendor) return;
    const row = map.get(task.vendor) || {
      vendor: task.vendor,
      color: sampleRows.find((item) => item.vendor === task.vendor)?.color || "#1890ff",
      tp: 0,
      fp: 0,
      fn: 0,
    };
    row.tp += task.tp || 0;
    row.fp += task.fp || 0;
    row.fn += task.fn || 0;
    map.set(task.vendor, row);
  });

  const rows = [...map.values()].map((row) => {
    const precision = row.tp + row.fp ? row.tp / (row.tp + row.fp) : 0;
    const recall = row.tp + row.fn ? row.tp / (row.tp + row.fn) : 0;
    const f1 = precision + recall ? (2 * precision * recall) / (precision + recall) : 0;
    return { ...row, precision, recall, f1 };
  });

  return rows.length ? rows.sort((a, b) => b.f1 - a.f1) : sampleRows;
});

const stats = computed(() => {
  const best = rankingRows.value[0];
  const scored = allTasks.value.filter((item) => item.tp + item.fp + item.fn > 0);
  const gtCount = rankingRows.value.reduce((sum, item) => sum + item.tp + item.fn, 0);
  const avgF1 = rankingRows.value.reduce((sum, item) => sum + item.f1, 0) / rankingRows.value.length;
  return {
    best,
    imageCount: scored.length || 7,
    gtCount: gtCount || 10,
    avgF1,
  };
});

const listPage = ref(1);
const listPageSize = ref(10);
const listJumpPage = ref("");
const taskSearchKeyword = ref("");
const taskStatusFilter = ref("");

const currentList = computed(() => (activeView.value === "singleList" ? singleTasks.value : batchTasks.value));

const taskListTitle = computed(() =>
  activeView.value === "singleList" ? "单组图片调试任务列表" : "批量图片集评估任务列表",
);

const filteredTasks = computed(() => {
  const keyword = taskSearchKeyword.value.trim().toLowerCase();
  return currentList.value
    .filter((task) => {
      if (taskStatusFilter.value && normalizeTaskStatus(task.status) !== taskStatusFilter.value) return false;
      if (!keyword) return true;
      const fields = [task.name, task.user_name, task.vendor, task.scenario, task.category, task.camera_point];
      return fields.some((field) => field && String(field).toLowerCase().includes(keyword));
    })
    .sort((a, b) => new Date(b.updated_at || b.created_at || 0) - new Date(a.updated_at || a.created_at || 0));
});

const normalizedListPageSize = computed(() => {
  const size = Number(listPageSize.value);
  return Number.isFinite(size) && size > 0 ? Math.floor(size) : 10;
});

const listTotalPages = computed(() =>
  Math.max(1, Math.ceil(filteredTasks.value.length / normalizedListPageSize.value)),
);

const listPageNumbers = computed(() =>
  Array.from({ length: listTotalPages.value }, (_, index) => index + 1),
);

const paginatedList = computed(() => {
  const page = Math.max(1, Number(listPage.value) || 1);
  const size = normalizedListPageSize.value;
  const start = (page - 1) * size;
  return filteredTasks.value.slice(start, start + size);
});

const listPageSummary = computed(() => {
  const total = filteredTasks.value.length;
  const size = normalizedListPageSize.value;
  const page = Math.max(1, Number(listPage.value) || 1);
  if (!total) {
    return { start: 0, end: 0, total: 0 };
  }
  const start = (page - 1) * size + 1;
  const end = Math.min(total, page * size);
  return { start, end, total };
});
const currentPairs = computed(() => selectedTask.value?.pairs || []);

const batchScoreSummary = computed(() => {
  if (!batchState.pairs.length) return "未上传";
  const hasJudgment = batchState.pairs.some((pair) => {
    const counts = effectiveBatchPairCounts(pair);
    return counts.TP + counts.FP + counts.FN > 0 || (pair.review && pair.review !== "AUTO");
  });
  if (!hasJudgment) return `${batchState.pairs.length} 组 / 待后台评测`;
  const summary = aggregateBatchScore();
  return `${batchState.pairs.length} 组 / F1 ${fmt(summary.f1)} / TP ${summary.tp} FP ${summary.fp} FN ${summary.fn}`;
});

function fmt(value) {
  return Number(value || 0).toFixed(2);
}

function listRowIndex(page, pageSize, index) {
  const safePage = Math.max(1, Number(page) || 1);
  const safeSize = Math.max(1, Number(pageSize) || 10);
  return (safePage - 1) * safeSize + index + 1;
}

function normalizeIouThreshold(value) {
  const num = Number(value);
  if (!Number.isFinite(num)) return 0.5;
  return Math.round(Math.min(1, Math.max(0, num)) * 100) / 100;
}

function onIouThresholdBlur() {
  form.iou_threshold = normalizeIouThreshold(form.iou_threshold);
  if (activeView.value === "detail" && detailType.value === "single") {
    calculateSingleDebug({ quiet: true });
  }
  if (activeView.value === "detail" && detailType.value === "batch" && batchState.pairs.length) {
    scoreBatchPairsAsync();
  }
}

function normalizeTaskStatus(status) {
  return status === "uploaded" ? "draft" : status;
}

function canEditTask(status) {
  const normalized = normalizeTaskStatus(status);
  return normalized === "draft" || normalized === "processing";
}

function isTaskViewOnly(status) {
  const normalized = normalizeTaskStatus(status);
  return normalized === "completed" || normalized === "failed";
}

function categoryName() {
  return categories.value.find((item) => item.id === Number(form.category_id))?.name || "沿街晾晒";
}

function scenarioName() {
  return scenarios.value.find((item) => item.id === Number(form.scenario_id))?.name || "";
}

function activeDebugImage() {
  return activeDebugRole() === "gt"
    ? singleDebug.gtImage || singleDebug.vendorImage
    : singleDebug.vendorImage || singleDebug.gtImage;
}

function activeDebugRole() {
  if (singleDebug.mode === "gt" || singleDebug.mode === "gtTarget" || singleDebug.mode === "gtCenter") {
    return singleDebug.gtImage ? "gt" : "vendor";
  }
  return singleDebug.vendorImage ? "vendor" : "gt";
}

function isTargetFrameMode() {
  return ["gtTarget", "vendorTarget", "gtCenter", "vendorCenter"].includes(singleDebug.mode);
}

function activeDebugBoxes() {
  return activeDebugRole() === "gt" ? singleDebug.gtBoxes : singleDebug.vendorBoxes;
}

function activeTargetFrameKey() {
  return activeDebugRole() === "gt" ? "gtTargetFrame" : "vendorTargetFrame";
}

function loadDebugImage(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const image = new Image();
      image.onload = () => {
        resolve({
          file,
          fileName: file.name,
          url: reader.result,
          image,
          width: image.naturalWidth,
          height: image.naturalHeight,
        });
      };
      image.onerror = reject;
      image.src = reader.result;
    };
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

function loadRemoteDebugImage(imageAsset) {
  return new Promise((resolve) => {
    if (!imageAsset?.url) {
      resolve(null);
      return;
    }
    const image = new Image();
    image.onload = () => {
      resolve({
        file: null,
        fileName: imageAsset.file_name,
        url: imageAsset.url,
        image,
        width: imageAsset.width || image.naturalWidth,
        height: imageAsset.height || image.naturalHeight,
      });
    };
    image.onerror = () => {
      resolve({
        file: null,
        fileName: imageAsset.file_name,
        url: imageAsset.url,
        image: null,
        width: imageAsset.width || 1,
        height: imageAsset.height || 1,
      });
    };
    image.src = imageAsset.url;
  });
}

function setDebugMode(mode) {
  singleDebug.mode = mode;
  nextTick(drawDebugCanvas);
}

function isImageFile(file) {
  return Boolean(file && file.type.startsWith("image/"));
}

async function applyDebugUpload(role, file) {
  if (detailReadOnly.value || !file) return;
  if (!isImageFile(file)) {
    error.value = "请上传图片文件（JPG、PNG 等）";
    return;
  }
  const imageData = await loadDebugImage(file);
  if (role === "gt") {
    singleDebug.gtImage = imageData;
    singleDebug.gtImageId = null;
    singleDebug.gtBoxes = detectImageBoxes(imageData, "gt");
    singleDebug.gtTargetFrame = fallbackTargetFrame("gt");
    singleDebug.gtTargetCenter = frameCenter(singleDebug.gtTargetFrame);
    setDebugMode("gt");
  } else {
    singleDebug.vendorImage = imageData;
    singleDebug.vendorImageId = null;
    singleDebug.vendorBoxes = detectImageBoxes(imageData, "vendor");
    singleDebug.vendorTargetFrame = fallbackTargetFrame("vendor");
    singleDebug.vendorTargetCenter = frameCenter(singleDebug.vendorTargetFrame);
    setDebugMode("vendor");
  }
  calculateSingleDebug({ quiet: true });
}

async function handleDebugUpload(role, event) {
  const file = event.target.files?.[0];
  await applyDebugUpload(role, file);
  if (event.target) event.target.value = "";
}

function triggerDebugFilePick(role) {
  if (detailReadOnly.value) return;
  const input = role === "gt" ? gtFileInput.value : vendorFileInput.value;
  input?.click();
}

function onDebugDragOver(role, event) {
  if (detailReadOnly.value) return;
  event.preventDefault();
  if (event.dataTransfer) event.dataTransfer.dropEffect = "copy";
  uploadDrag[role] = true;
}

function onDebugDragLeave(role, event) {
  const zone = event.currentTarget;
  if (zone && !zone.contains(event.relatedTarget)) {
    uploadDrag[role] = false;
  }
}

async function onDebugDrop(role, event) {
  if (detailReadOnly.value) return;
  event.preventDefault();
  uploadDrag[role] = false;
  const file = event.dataTransfer?.files?.[0];
  await applyDebugUpload(role, file);
}

function canvasPoint(event) {
  const canvas = uploadCanvas.value;
  const rect = canvas.getBoundingClientRect();
  const image = activeDebugImage();
  const layout = debugCanvasLayout.value;
  const role = activeDebugRole();
  const offset = layout?.mode === "overlay" ? (role === "gt" ? layout.gtOffset : layout.vendorOffset) : { x: 0, y: 0 };
  const scale = layout?.mode === "overlay" ? (role === "gt" ? layout.gtScale : layout.vendorScale) : { x: 1, y: 1 };
  const canvasX = ((event.clientX - rect.left) / rect.width) * canvas.width;
  const canvasY = ((event.clientY - rect.top) / rect.height) * canvas.height;
  return {
    x: clamp((canvasX - offset.x) / scale.x, 0, image?.width || canvas.width),
    y: clamp((canvasY - offset.y) / scale.y, 0, image?.height || canvas.height),
  };
}

function normalizeBox(start, end) {
  return [
    Math.round(Math.min(start.x, end.x)),
    Math.round(Math.min(start.y, end.y)),
    Math.round(Math.abs(end.x - start.x)),
    Math.round(Math.abs(end.y - start.y)),
  ];
}

function startDraw(event) {
  if (detailReadOnly.value || !activeDebugImage()) return;
  singleDebug.isDrawing = true;
  singleDebug.startPoint = canvasPoint(event);
  singleDebug.draftBox = null;
  event.currentTarget.setPointerCapture(event.pointerId);
}

function moveDraw(event) {
  if (!singleDebug.isDrawing || !singleDebug.startPoint) return;
  singleDebug.draftBox = normalizeBox(singleDebug.startPoint, canvasPoint(event));
  drawDebugCanvas();
}

function finishDraw(event) {
  if (!singleDebug.isDrawing || !singleDebug.startPoint) return;
  const bbox = normalizeBox(singleDebug.startPoint, canvasPoint(event));
  singleDebug.isDrawing = false;
  singleDebug.startPoint = null;
  singleDebug.draftBox = null;
  if (bbox[2] >= 8 && bbox[3] >= 8) {
    const role = activeDebugRole();
    if (isTargetFrameMode()) {
      singleDebug[activeTargetFrameKey()] = bboxToFrame(bbox);
      if (role === "gt") {
        singleDebug.gtTargetCenter = frameCenter(singleDebug.gtTargetFrame);
      } else {
        singleDebug.vendorTargetCenter = frameCenter(singleDebug.vendorTargetFrame);
      }
      calculateSingleDebug({ quiet: true });
      drawDebugCanvas();
      return;
    }
    activeDebugBoxes().push(makeBox(role, bbox, false));
    calculateSingleDebug({ quiet: true });
  }
  drawDebugCanvas();
}

function cancelDraw() {
  singleDebug.isDrawing = false;
  singleDebug.startPoint = null;
  singleDebug.draftBox = null;
  drawDebugCanvas();
}

function makeBox(role, bbox, autoDetected) {
  const normalizedRole = ["gtTarget", "gtCenter"].includes(role) ? "gt" : ["vendorTarget", "vendorCenter"].includes(role) ? "vendor" : role;
  return {
    id: `${normalizedRole.toUpperCase()}-${autoDetected ? "AUTO" : "MANUAL"}-${Date.now()}-${Math.random().toString(16).slice(2)}`,
    category: categoryName(),
    plate: normalizedRole === "gt" ? singleDebug.gtPlate.trim() : singleDebug.vendorPlate.trim(),
    plateRequired: normalizedRole === "gt" && Boolean(singleDebug.gtPlate.trim()),
    bbox,
    autoDetected,
  };
}

function undoDebugBox() {
  activeDebugBoxes().pop();
  calculateSingleDebug({ quiet: true });
}

function clearDebugBoxes() {
  singleDebug.gtBoxes = [];
  singleDebug.vendorBoxes = [];
  singleDebug.gtTargetCenter = null;
  singleDebug.vendorTargetCenter = null;
  singleDebug.gtTargetFrame = null;
  singleDebug.vendorTargetFrame = null;
  calculateSingleDebug({ quiet: true });
}

function autoDetectDebugBoxes() {
  if (singleDebug.gtImage) {
    singleDebug.gtBoxes = detectImageBoxes(singleDebug.gtImage, "gt");
    singleDebug.gtTargetFrame = fallbackTargetFrame("gt");
    singleDebug.gtTargetCenter = frameCenter(singleDebug.gtTargetFrame);
  }
  if (singleDebug.vendorImage) {
    singleDebug.vendorBoxes = detectImageBoxes(singleDebug.vendorImage, "vendor");
    singleDebug.vendorTargetFrame = fallbackTargetFrame("vendor");
    singleDebug.vendorTargetCenter = frameCenter(singleDebug.vendorTargetFrame);
  }
  calculateSingleDebug({ quiet: true });
}

function refreshDebugBoxMetadata() {
  const category = categoryName();
  singleDebug.gtBoxes = singleDebug.gtBoxes.map((box) => ({
    ...box,
    category,
    plate: singleDebug.gtPlate.trim(),
    plateRequired: Boolean(singleDebug.gtPlate.trim()),
  }));
  singleDebug.vendorBoxes = singleDebug.vendorBoxes.map((box) => ({
    ...box,
    category,
    plate: singleDebug.vendorPlate.trim(),
  }));
}

function calculateSingleDebug(options = {}) {
  refreshDebugBoxMetadata();
  if (form.reference_frame === "target") {
    applyFallbackTargetFrames();
  }
  singleDebug.comparisons = getIouComparisons();
  singleDebug.results = evaluateSingleDebug();
  singleDebug.score = scoreResults(singleDebug.results);
  if (!options.quiet) {
    if (form.reference_frame === "target" && (!singleDebug.gtTargetFrame || !singleDebug.vendorTargetFrame)) {
      setMessage("请先识别标准答案和厂商图片中的违规目标");
    } else {
      setMessage("IoU 已计算");
    }
  }
  nextTick(drawDebugCanvas);
  return { results: singleDebug.results, score: singleDebug.score };
}

function getIouComparisons() {
  const gtImage = singleDebug.gtImage || singleDebug.vendorImage;
  const vendorImage = singleDebug.vendorImage || singleDebug.gtImage;
  if (!gtImage || !vendorImage) return [];
  return singleDebug.gtBoxes.flatMap((gtBox, gtIndex) =>
    singleDebug.vendorBoxes.map((vendorBox, vendorIndex) => {
      const mappedVendorBox = projectBox(vendorBox.bbox, vendorImage, gtImage);
      const overlap = debugItemIou(gtBox, vendorBox, gtImage, vendorImage);
      return {
        gtIndex,
        vendorIndex,
        gtCategory: gtBox.category,
        vendorCategory: vendorBox.category,
        iou: overlap,
        imageIou: boxIou(gtBox.bbox, mappedVendorBox),
        pass: overlap >= Number(form.iou_threshold),
      };
    }),
  );
}

function evaluateSingleDebug() {
  const gtImage = singleDebug.gtImage || singleDebug.vendorImage;
  const vendorImage = singleDebug.vendorImage || singleDebug.gtImage;
  if (!gtImage || !vendorImage) return [];

  const gtItems = singleDebug.gtBoxes.map((box) => ({ ...box }));
  const vendorItems = singleDebug.vendorBoxes.map((box) => ({
    ...box,
    originalBbox: box.bbox,
    bbox: projectBox(box.bbox, vendorImage, gtImage),
  }));
  return evaluateAnnotationItems(gtItems, vendorItems, {
    iouFn: (gtItem, vendorItem) =>
      debugItemIou(gtItem, vendorItem, gtImage, vendorImage),
    imageIouFn: (gtItem, vendorItem) => boxIou(gtItem.bbox, vendorItem.bbox),
  });
}

function evaluateAnnotationItems(gtItems, vendorItems, options) {
  const candidates = [];
  const results = [];
  gtItems.forEach((gtItem) => {
    vendorItems.forEach((vendorItem) => {
      const overlap = options.iouFn(gtItem, vendorItem);
      if (gtItem.category === vendorItem.category && overlap >= Number(form.iou_threshold) && plateMatches(gtItem, vendorItem)) {
        candidates.push({ gtItem, vendorItem, overlap });
      }
    });
  });
  candidates.sort((a, b) => b.overlap - a.overlap);

  const matchedGt = new Set();
  const matchedVendor = new Set();
  candidates.forEach((candidate) => {
    if (matchedGt.has(candidate.gtItem.id) || matchedVendor.has(candidate.vendorItem.id)) return;
    matchedGt.add(candidate.gtItem.id);
    matchedVendor.add(candidate.vendorItem.id);
    results.push({
      type: "TP",
      category: candidate.gtItem.category,
      iou: candidate.overlap,
      plate: candidate.vendorItem.plate || candidate.gtItem.plate,
      reason: "同类别、IoU达标、字段一致",
    });
  });

  vendorItems.forEach((vendorItem) => {
    if (matchedVendor.has(vendorItem.id)) return;
    const nearest = nearestItem(gtItems, (gtItem) => options.iouFn(gtItem, vendorItem));
    results.push({
      type: "FP",
      category: vendorItem.category,
      iou: nearest.iou,
      plate: vendorItem.plate,
      reason: nearest.item ? "厂商框未与标准答案达标匹配" : "非违规目标误报",
    });
  });

  gtItems.forEach((gtItem) => {
    if (matchedGt.has(gtItem.id)) return;
    const nearest = nearestItem(vendorItems, (vendorItem) => options.iouFn(gtItem, vendorItem));
    results.push({
      type: "FN",
      category: gtItem.category,
      iou: nearest.iou,
      plate: gtItem.plate,
      reason: nearest.item ? "同类框IoU未达阈值" : "厂商漏报",
    });
  });

  return results;
}

function nearestItem(items, iouFn) {
  if (!items.length) return { item: null, iou: null };
  return items.map((item) => ({ item, iou: iouFn(item) })).sort((a, b) => b.iou - a.iou)[0];
}

function scoreResults(results) {
  const tp = results.filter((item) => item.type === "TP").length;
  const fp = results.filter((item) => item.type === "FP").length;
  const fn = results.filter((item) => item.type === "FN").length;
  const precision = tp + fp ? tp / (tp + fp) : 0;
  const recall = tp + fn ? tp / (tp + fn) : 0;
  const f1 = precision + recall ? (2 * precision * recall) / (precision + recall) : 0;
  return { tp, fp, fn, precision, recall, f1 };
}

function plateMatches(gtItem, vendorItem) {
  if (!gtItem.plateRequired) return true;
  return gtItem.plate && gtItem.plate === vendorItem.plate;
}

function debugItemIou(gtItem, vendorItem, gtImage, vendorImage) {
  const vendorBbox = vendorItem.originalBbox || vendorItem.bbox;
  if (form.reference_frame === "image") {
    return boxIou(gtItem.bbox, projectBox(vendorBbox, vendorImage, gtImage));
  }
  return targetReferenceIou(
    gtItem.bbox,
    vendorBbox,
    targetFrameForItem(gtItem, "gt"),
    targetFrameForItem(vendorItem, "vendor"),
  );
}

function targetReferenceIou(gtBbox, vendorBbox, gtFrame, vendorFrame) {
  if (!gtFrame || !vendorFrame) return 0;
  return boxIou(
    targetRelativeBox(gtBbox, gtFrame),
    targetRelativeBox(vendorBbox, vendorFrame),
  );
}

function targetRelativeBox(bbox, targetFrame) {
  const center = frameCenter(targetFrame) || { x: 0, y: 0 };
  return [
    bbox[0] - center.x,
    bbox[1] - center.y,
    bbox[2],
    bbox[3],
  ];
}

function boxIou(first, second) {
  const x1 = Math.max(first[0], second[0]);
  const y1 = Math.max(first[1], second[1]);
  const x2 = Math.min(first[0] + first[2], second[0] + second[2]);
  const y2 = Math.min(first[1] + first[3], second[1] + second[3]);
  const intersection = Math.max(0, x2 - x1) * Math.max(0, y2 - y1);
  const union = first[2] * first[3] + second[2] * second[3] - intersection;
  return union <= 0 ? 0 : intersection / union;
}

function projectBox(bbox, fromImage, toImage) {
  if (!fromImage || !toImage) return bbox;
  const scaleX = toImage.width / fromImage.width;
  const scaleY = toImage.height / fromImage.height;
  return [
    Math.round(bbox[0] * scaleX),
    Math.round(bbox[1] * scaleY),
    Math.round(bbox[2] * scaleX),
    Math.round(bbox[3] * scaleY),
  ];
}

function offsetBox(bbox, offset) {
  return [bbox[0] + offset.x, bbox[1] + offset.y, bbox[2], bbox[3]];
}

function transformBox(bbox, offset, scale) {
  return [
    bbox[0] * scale.x + offset.x,
    bbox[1] * scale.y + offset.y,
    bbox[2] * scale.x,
    bbox[3] * scale.y,
  ];
}

function boxCenter(bbox) {
  return {
    x: bbox[0] + bbox[2] / 2,
    y: bbox[1] + bbox[3] / 2,
  };
}

function bboxToFrame(bbox) {
  if (!bbox) return null;
  return {
    x: Math.round(bbox[0]),
    y: Math.round(bbox[1]),
    width: Math.round(bbox[2]),
    height: Math.round(bbox[3]),
  };
}

function frameCenter(frame) {
  if (!frame) return null;
  return {
    x: Math.round(frame.x + frame.width / 2),
    y: Math.round(frame.y + frame.height / 2),
  };
}

function targetFrameFor(role) {
  return role === "gt" ? singleDebug.gtTargetFrame : singleDebug.vendorTargetFrame;
}

function targetFrameForItem(item, role) {
  if (item?.targetFrame) return item.targetFrame;
  const globalFrame = targetFrameFor(role);
  const boxes = role === "gt" ? singleDebug.gtBoxes : singleDebug.vendorBoxes;
  if (boxes.length <= 1 && globalFrame) return globalFrame;
  return bboxToFrame(item?.originalBbox || item?.bbox);
}

function primaryAlignmentPair() {
  if (!singleDebug.gtBoxes.length || !singleDebug.vendorBoxes.length || !singleDebug.gtImage || !singleDebug.vendorImage) {
    return null;
  }
  let best = null;
  singleDebug.gtBoxes.forEach((gtBox) => {
    singleDebug.vendorBoxes.forEach((vendorBox) => {
      const categoryBonus = gtBox.category === vendorBox.category ? 1 : 0;
      const score = categoryBonus + debugItemIou(gtBox, vendorBox, singleDebug.gtImage, singleDebug.vendorImage);
      if (!best || score > best.score) best = { gtBox, vendorBox, score };
    });
  });
  return best;
}

function buildDebugCanvasLayout() {
  const gtImage = singleDebug.gtImage;
  const vendorImage = singleDebug.vendorImage;
  const pair = primaryAlignmentPair();
  if (gtImage?.image && vendorImage?.image && pair) {
    const gtCenter = frameCenter(targetFrameForItem(pair.gtBox, "gt"));
    const vendorCenter = frameCenter(targetFrameForItem(pair.vendorBox, "vendor"));
    if (gtCenter && vendorCenter) {
      const vendorRawOffset = {
        x: gtCenter.x - vendorCenter.x,
        y: gtCenter.y - vendorCenter.y,
      };
      const minX = Math.min(0, vendorRawOffset.x);
      const minY = Math.min(0, vendorRawOffset.y);
      const gtOffset = { x: Math.round(-minX), y: Math.round(-minY) };
      const vendorOffset = {
        x: Math.round(vendorRawOffset.x - minX),
        y: Math.round(vendorRawOffset.y - minY),
      };
      return {
        mode: "overlay",
        width: Math.ceil(Math.max(gtOffset.x + gtImage.width, vendorOffset.x + vendorImage.width)),
        height: Math.ceil(Math.max(gtOffset.y + gtImage.height, vendorOffset.y + vendorImage.height)),
        gtOffset,
        vendorOffset,
        gtScale: { x: 1, y: 1 },
        vendorScale: { x: 1, y: 1 },
      };
    }
  }

  const active = activeDebugImage();
  if (active?.image) {
    return {
      mode: "single",
      width: active.width,
      height: active.height,
      gtOffset: { x: 0, y: 0 },
      vendorOffset: { x: 0, y: 0 },
      gtScale: { x: 1, y: 1 },
      vendorScale: { x: 1, y: 1 },
    };
  }

  return {
    mode: "empty",
    width: 960,
    height: 540,
    gtOffset: { x: 0, y: 0 },
    vendorOffset: { x: 0, y: 0 },
    gtScale: { x: 1, y: 1 },
    vendorScale: { x: 1, y: 1 },
  };
}

function clamp(value, min, max) {
  return Math.max(min, Math.min(max, value));
}

function boxesToPayload(boxes) {
  return boxes.map((box) => ({
    x: box.bbox[0],
    y: box.bbox[1],
    width: box.bbox[2],
    height: box.bbox[3],
  }));
}

function applyDetectedTarget(role, detection) {
  const frame = detection?.target_frame;
  const key = role === "gt" ? "gtTargetFrame" : "vendorTargetFrame";
  const centerKey = role === "gt" ? "gtTargetCenter" : "vendorTargetCenter";
  const fallback = fallbackTargetFrame(role);
  singleDebug[key] = frame
    ? normalizeTargetFrame(frame)
    : fallback;
  singleDebug[centerKey] = frameCenter(singleDebug[key]);
}

function normalizeTargetFrame(frame) {
  return {
    x: Math.round(Number(frame.x)),
    y: Math.round(Number(frame.y)),
    width: Math.round(Number(frame.width)),
    height: Math.round(Number(frame.height)),
  };
}

function unionFrameFromBoxes(boxes) {
  if (!boxes?.length) return null;
  const x1 = Math.min(...boxes.map((box) => box.bbox[0]));
  const y1 = Math.min(...boxes.map((box) => box.bbox[1]));
  const x2 = Math.max(...boxes.map((box) => box.bbox[0] + box.bbox[2]));
  const y2 = Math.max(...boxes.map((box) => box.bbox[1] + box.bbox[3]));
  return {
    x: Math.round(x1),
    y: Math.round(y1),
    width: Math.round(x2 - x1),
    height: Math.round(y2 - y1),
  };
}

function fallbackTargetFrame(role) {
  return unionFrameFromBoxes(role === "gt" ? singleDebug.gtBoxes : singleDebug.vendorBoxes);
}

function applyFallbackTargetFrames() {
  if (!singleDebug.gtTargetFrame) {
    singleDebug.gtTargetFrame = fallbackTargetFrame("gt");
    singleDebug.gtTargetCenter = frameCenter(singleDebug.gtTargetFrame);
  }
  if (!singleDebug.vendorTargetFrame) {
    singleDebug.vendorTargetFrame = fallbackTargetFrame("vendor");
    singleDebug.vendorTargetCenter = frameCenter(singleDebug.vendorTargetFrame);
  }
}

function currentPairId() {
  return selectedTask.value?.pairs?.[0]?.id || null;
}

async function detectSingleDebugTargets(options = {}) {
  if (targetDetecting.value) return false;
  if (!singleDebug.gtImage || !singleDebug.vendorImage) {
    if (!options.quiet) setMessage("请先上传标准答案图片和厂商告警图片");
    return false;
  }
  targetDetecting.value = true;
  try {
    let detection;
    if (singleDebug.gtImage.file && singleDebug.vendorImage.file) {
      const payload = new FormData();
      payload.append("gt_file", singleDebug.gtImage.file);
      payload.append("vendor_file", singleDebug.vendorImage.file);
      payload.append("scenario_name", scenarioName());
      payload.append("category_name", categoryName());
      payload.append("gt_boxes", JSON.stringify(boxesToPayload(singleDebug.gtBoxes)));
      payload.append("vendor_boxes", JSON.stringify(boxesToPayload(singleDebug.vendorBoxes)));
      detection = await api.detectDebugTargets(payload);
    } else if (currentPairId()) {
      detection = await api.detectPairTargets(currentPairId());
    } else {
      if (!options.quiet) setMessage("请先保存图片后再识别违规目标");
      return false;
    }

    applyDetectedTarget("gt", detection?.gt);
    applyDetectedTarget("vendor", detection?.vendor);
    calculateSingleDebug({ quiet: true });
    const ok = Boolean(singleDebug.gtTargetFrame && singleDebug.vendorTargetFrame);
    const modelTargetOk = Boolean(detection?.gt?.target_frame && detection?.vendor?.target_frame);
    if (!options.quiet) {
      setMessage(
        modelTargetOk
          ? "违规目标已识别，已按目标参考系计算 IoU"
          : ok
            ? "未识别到完整违规目标，已使用红框作为目标参考系兜底"
            : "未识别到完整违规目标，请检查图片清晰度或红框位置",
      );
    }
    return ok;
  } catch (err) {
    error.value = parseApiError(err);
    return false;
  } finally {
    targetDetecting.value = false;
    nextTick(drawDebugCanvas);
  }
}

async function calculateSingleDebugWithTargetDetection() {
  if (form.reference_frame === "target" && (!singleDebug.gtTargetFrame || !singleDebug.vendorTargetFrame)) {
    const detected = await detectSingleDebugTargets({ quiet: false });
    if (detected) return calculateSingleDebug();
  }
  return calculateSingleDebug();
}

function pairTargetFrame(pair, role) {
  const x = role === "gt" ? pair?.gt_target_x : pair?.vendor_target_x;
  const y = role === "gt" ? pair?.gt_target_y : pair?.vendor_target_y;
  const width = role === "gt" ? pair?.gt_target_width : pair?.vendor_target_width;
  const height = role === "gt" ? pair?.gt_target_height : pair?.vendor_target_height;
  if (
    x !== null &&
    x !== undefined &&
    y !== null &&
    y !== undefined &&
    width !== null &&
    width !== undefined &&
    height !== null &&
    height !== undefined
  ) {
    return {
      x: Number(x) - Number(width) / 2,
      y: Number(y) - Number(height) / 2,
      width: Number(width),
      height: Number(height),
    };
  }
  if (x === null || x === undefined || y === null || y === undefined) return null;
  return null;
}

async function saveSingleSample(options = {}) {
  const hasAnyImage = Boolean(singleDebug.gtImage || singleDebug.vendorImage);
  if (!hasAnyImage) {
    const task = await saveTask();
    if (!options.allowMetadataOnly) setMessage("请先上传标准答案图片和厂商告警图片");
    return task;
  }
  if (form.reference_frame === "target" && (!singleDebug.gtTargetFrame || !singleDebug.vendorTargetFrame)) {
    await detectSingleDebugTargets({ quiet: true });
  }
  calculateSingleDebug({ quiet: true });
  const task = await saveTask();

  let pairId = task.pairs?.[0]?.id || selectedTask.value?.pairs?.[0]?.id;
  if (!pairId) {
    await api.createPair(task.id, { time_key: "", sort_order: 1 });
    selectedTask.value = await api.task(task.id);
    pairId = selectedTask.value?.pairs?.[0]?.id;
  }

  if (singleDebug.gtImage?.file) {
    const image = await api.uploadFile(task.id, "gt", singleDebug.gtImage.file, pairId);
    singleDebug.gtImageId = image.id;
  }
  if (singleDebug.vendorImage?.file) {
    const image = await api.uploadFile(task.id, "vendor", singleDebug.vendorImage.file, pairId);
    singleDebug.vendorImageId = image.id;
  }
  if (singleDebug.gtImageId) {
    await api.saveAnnotations(task.id, {
      image_id: singleDebug.gtImageId,
      role: "gt",
      source: "manual",
      target_frame: singleDebug.gtTargetFrame,
      boxes: boxesToPayload(singleDebug.gtBoxes),
    });
  }
  if (singleDebug.vendorImageId) {
    await api.saveAnnotations(task.id, {
      image_id: singleDebug.vendorImageId,
      role: "vendor",
      source: "manual",
      target_frame: singleDebug.vendorTargetFrame,
      boxes: boxesToPayload(singleDebug.vendorBoxes),
    });
  }
  if (form.reference_frame === "target" && (!singleDebug.gtTargetFrame || !singleDebug.vendorTargetFrame) && pairId) {
    const detection = await api.detectPairTargets(pairId);
    applyDetectedTarget("gt", detection?.gt);
    applyDetectedTarget("vendor", detection?.vendor);
    calculateSingleDebug({ quiet: true });
  }
  const finalEvaluation = calculateSingleDebug({ quiet: true });
  if (pairId && singleDebug.gtImageId && singleDebug.vendorImageId) {
    await api.evaluatePair(pairId);
  }
  singleDebug.savedCases.unshift({
    id: task.id,
    name: form.name,
    vendor: vendors.value.find((item) => item.id === Number(form.vendor_id))?.name || "-",
    score: finalEvaluation.score,
  });
  selectedTask.value = await api.task(task.id);
  await applyTaskToForm(selectedTask.value);
  await loadTasks();
  if (!options.silent) setMessage("样本已保存");
  return selectedTask.value;
}

function drawDebugCanvas() {
  const canvas = uploadCanvas.value;
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const layout = buildDebugCanvasLayout();
  debugCanvasLayout.value = layout;
  canvas.width = layout.width;
  canvas.height = layout.height;
  ctx.clearRect(0, 0, canvas.width, canvas.height);

  if (layout.mode === "overlay") {
    ctx.fillStyle = "#e3e9e5";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.save();
    ctx.globalAlpha = 0.55;
    ctx.drawImage(singleDebug.gtImage.image, layout.gtOffset.x, layout.gtOffset.y, singleDebug.gtImage.width, singleDebug.gtImage.height);
    ctx.globalAlpha = 0.58;
    ctx.drawImage(
      singleDebug.vendorImage.image,
      layout.vendorOffset.x,
      layout.vendorOffset.y,
      singleDebug.vendorImage.width * layout.vendorScale.x,
      singleDebug.vendorImage.height * layout.vendorScale.y,
    );
    ctx.restore();
  } else if (layout.mode === "single") {
    const active = activeDebugImage();
    ctx.drawImage(active.image, 0, 0, active.width, active.height);
  } else {
    ctx.fillStyle = "#e3e9e5";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = "#65716d";
    ctx.font = "22px sans-serif";
    ctx.textAlign = "center";
    ctx.textBaseline = "middle";
    ctx.fillText("上传图片后自动识别红框", canvas.width / 2, canvas.height / 2);
    ctx.textAlign = "left";
    ctx.textBaseline = "alphabetic";
  }

  if (layout.mode === "overlay") {
    singleDebug.gtBoxes.forEach((box, index) => {
      drawBox(ctx, transformBox(box.bbox, layout.gtOffset, layout.gtScale), "#f5222d", `GT ${index + 1}`, true);
    });
    singleDebug.vendorBoxes.forEach((box, index) => {
      drawBox(ctx, transformBox(box.bbox, layout.vendorOffset, layout.vendorScale), "#faad14", `厂商 ${index + 1}`, false);
    });
    drawTargetFrame(ctx, singleDebug.gtTargetFrame, layout.gtOffset, layout.gtScale, "#0f766e", "GT 违规目标");
    drawTargetFrame(ctx, singleDebug.vendorTargetFrame, layout.vendorOffset, layout.vendorScale, "#7c3aed", "厂商违规目标");
  } else if (layout.mode === "single") {
    const role = activeDebugRole();
    const boxes = role === "gt" ? singleDebug.gtBoxes : singleDebug.vendorBoxes;
    boxes.forEach((box, index) => {
      drawBox(ctx, box.bbox, role === "gt" ? "#f5222d" : "#faad14", role === "gt" ? `GT ${index + 1}` : `厂商 ${index + 1}`, role === "gt");
    });
    drawTargetFrame(
      ctx,
      role === "gt" ? singleDebug.gtTargetFrame : singleDebug.vendorTargetFrame,
      { x: 0, y: 0 },
      { x: 1, y: 1 },
      role === "gt" ? "#0f766e" : "#7c3aed",
      role === "gt" ? "GT 违规目标" : "厂商违规目标",
    );
  }
  if (singleDebug.draftBox) {
    const offset = layout.mode === "overlay"
      ? activeDebugRole() === "gt"
        ? layout.gtOffset
        : layout.vendorOffset
      : { x: 0, y: 0 };
    const scale = layout.mode === "overlay"
      ? activeDebugRole() === "gt"
        ? layout.gtScale
        : layout.vendorScale
      : { x: 1, y: 1 };
    const draftColor = isTargetFrameMode() ? (activeDebugRole() === "gt" ? "#0f766e" : "#7c3aed") : activeDebugRole() === "gt" ? "#f5222d" : "#faad14";
    drawBox(ctx, transformBox(singleDebug.draftBox, offset, scale), draftColor, isTargetFrameMode() ? "违规目标" : "当前框", true);
  }
}

function drawTargetFrame(ctx, frame, offset, scale, color, label) {
  if (!frame) return;
  const bbox = transformBox([frame.x, frame.y, frame.width, frame.height], offset, scale);
  const center = boxCenter(bbox);
  const x = center.x;
  const y = center.y;
  const radius = Math.max(8, Math.round(ctx.canvas.width / 160));
  ctx.save();
  ctx.strokeStyle = color;
  ctx.fillStyle = color;
  ctx.lineWidth = Math.max(3, Math.round(ctx.canvas.width / 700));
  ctx.setLineDash([18, 10]);
  ctx.strokeRect(bbox[0], bbox[1], bbox[2], bbox[3]);
  ctx.setLineDash([]);
  ctx.beginPath();
  ctx.arc(x, y, radius, 0, Math.PI * 2);
  ctx.stroke();
  ctx.beginPath();
  ctx.moveTo(x - radius * 1.8, y);
  ctx.lineTo(x + radius * 1.8, y);
  ctx.moveTo(x, y - radius * 1.8);
  ctx.lineTo(x, y + radius * 1.8);
  ctx.stroke();
  ctx.font = `${Math.max(14, Math.round(ctx.canvas.width / 90))}px sans-serif`;
  const labelWidth = ctx.measureText(label).width + 12;
  ctx.fillRect(x + radius + 4, y - radius - 4, labelWidth, 22);
  ctx.fillStyle = "white";
  ctx.fillText(label, x + radius + 10, y + radius - 6);
  ctx.restore();
}

function drawBox(ctx, bbox, color, label, dashed) {
  if (!bbox) return;
  ctx.save();
  ctx.strokeStyle = color;
  ctx.lineWidth = Math.max(3, Math.round(ctx.canvas.width / 520));
  ctx.setLineDash(dashed ? [12, 8] : []);
  ctx.strokeRect(bbox[0], bbox[1], bbox[2], bbox[3]);
  ctx.setLineDash([]);
  ctx.font = `${Math.max(18, Math.round(ctx.canvas.width / 58))}px sans-serif`;
  const labelWidth = ctx.measureText(label).width + 16;
  const y = Math.max(4, bbox[1] - 30);
  ctx.fillStyle = color;
  ctx.fillRect(bbox[0], y, labelWidth, 26);
  ctx.fillStyle = "white";
  ctx.fillText(label, bbox[0] + 8, y + 19);
  ctx.restore();
}

function detectImageBoxes(imageData, role) {
  if (!imageData?.image) return [];
  const canvas = document.createElement("canvas");
  canvas.width = imageData.width;
  canvas.height = imageData.height;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  ctx.drawImage(imageData.image, 0, 0, imageData.width, imageData.height);
  let pixels;
  try {
    pixels = ctx.getImageData(0, 0, imageData.width, imageData.height).data;
  } catch {
    return [];
  }
  const mask = createRedMask(pixels, imageData.width, imageData.height);
  const components = findRedComponentsFromMask(mask, imageData.width, imageData.height)
    .map((item) => scoreAnnotationCandidate(item, mask, imageData.width, imageData.height, "component"))
    .filter(Boolean);
  const rectangles = findRectanglesFromMask(mask, imageData.width, imageData.height)
    .map((item) => scoreAnnotationCandidate(item, mask, imageData.width, imageData.height, "rectangle"))
    .filter(Boolean);
  return filterAnnotationCandidatesByScale(nonMaxSuppression([...components, ...rectangles], 0.35), imageData.width, imageData.height)
    .sort((a, b) => b.score - a.score)
    .slice(0, 8)
    .map((item) => makeBox(role, [item.x, item.y, item.width, item.height], true));
}

function filterAnnotationCandidatesByScale(candidates, imageWidth, imageHeight) {
  if (candidates.length <= 1) return candidates;
  const imageArea = imageWidth * imageHeight;
  const maxArea = Math.max(...candidates.map((item) => item.width * item.height));
  if (maxArea / imageArea < 0.01) return candidates;
  return candidates.filter((item) => (item.width * item.height) / maxArea >= 0.12);
}

function createRedMask(pixels, width, height) {
  const mask = new Uint8Array(width * height);
  for (let index = 0; index < width * height; index += 1) {
    const offset = index * 4;
    const r = pixels[offset];
    const g = pixels[offset + 1];
    const b = pixels[offset + 2];
    if (r > 150 && r - g > 45 && r - b > 45 && r > g * 1.18 && r > b * 1.18) mask[index] = 1;
  }
  return mask;
}

function findRectanglesFromMask(mask, width, height) {
  const rowCounts = new Uint32Array(height);
  const colCounts = new Uint32Array(width);
  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      if (!mask[y * width + x]) continue;
      rowCounts[y] += 1;
      colCounts[x] += 1;
    }
  }
  const horizontalBands = groupLineBands(rowCounts, Math.max(8, Math.round(width * 0.008)));
  const verticalBands = groupLineBands(colCounts, Math.max(8, Math.round(height * 0.008)));
  const rectangles = [];
  for (let topIndex = 0; topIndex < horizontalBands.length; topIndex += 1) {
    for (let bottomIndex = topIndex + 1; bottomIndex < horizontalBands.length; bottomIndex += 1) {
      const top = horizontalBands[topIndex];
      const bottom = horizontalBands[bottomIndex];
      for (let leftIndex = 0; leftIndex < verticalBands.length; leftIndex += 1) {
        for (let rightIndex = leftIndex + 1; rightIndex < verticalBands.length; rightIndex += 1) {
          const left = verticalBands[leftIndex];
          const right = verticalBands[rightIndex];
          const boxWidth = right.end - left.start + 1;
          const boxHeight = bottom.end - top.start + 1;
          if (!passesBoxSize(boxWidth, boxHeight, width, height)) continue;
          const topCoverage = horizontalStripCoverage(mask, width, height, top, left.start, right.end);
          const bottomCoverage = horizontalStripCoverage(mask, width, height, bottom, left.start, right.end);
          const leftCoverage = verticalStripCoverage(mask, width, height, left, top.start, bottom.end);
          const rightCoverage = verticalStripCoverage(mask, width, height, right, top.start, bottom.end);
          const edgeAverage = (topCoverage + bottomCoverage + leftCoverage + rightCoverage) / 4;
          const edgeMin = Math.min(topCoverage, bottomCoverage, leftCoverage, rightCoverage);
          const strongSides = [topCoverage, bottomCoverage, leftCoverage, rightCoverage].filter((value) => value >= 0.62).length;
          if (strongSides < 3 || edgeAverage < 0.68) continue;
          rectangles.push({
            x: left.start,
            y: top.start,
            width: boxWidth,
            height: boxHeight,
            score: edgeAverage * edgeMin * boxWidth * boxHeight,
          });
        }
      }
    }
  }
  return nonMaxSuppression(rectangles, 0.2);
}

function groupLineBands(counts, threshold) {
  const bands = [];
  let start = -1;
  let peak = 0;
  for (let index = 0; index <= counts.length; index += 1) {
    const active = index < counts.length && counts[index] >= threshold;
    if (active && start === -1) {
      start = index;
      peak = counts[index];
    } else if (active) {
      peak = Math.max(peak, counts[index]);
    } else if (start !== -1) {
      bands.push({ start, end: index - 1, peak });
      start = -1;
      peak = 0;
    }
  }
  return bands;
}

function horizontalStripCoverage(mask, width, height, band, xStart, xEnd) {
  let covered = 0;
  const startY = clamp(Math.floor(band.start - 2), 0, height - 1);
  const endY = clamp(Math.ceil(band.end + 2), 0, height - 1);
  for (let x = xStart; x <= xEnd; x += 1) {
    let hasPixel = false;
    for (let y = startY; y <= endY; y += 1) {
      if (mask[y * width + x]) {
        hasPixel = true;
        break;
      }
    }
    if (hasPixel) covered += 1;
  }
  return covered / Math.max(1, xEnd - xStart + 1);
}

function verticalStripCoverage(mask, width, height, band, yStart, yEnd) {
  let covered = 0;
  const startX = clamp(Math.floor(band.start - 2), 0, width - 1);
  const endX = clamp(Math.ceil(band.end + 2), 0, width - 1);
  for (let y = yStart; y <= yEnd; y += 1) {
    let hasPixel = false;
    for (let x = startX; x <= endX; x += 1) {
      if (mask[y * width + x]) {
        hasPixel = true;
        break;
      }
    }
    if (hasPixel) covered += 1;
  }
  return covered / Math.max(1, yEnd - yStart + 1);
}

function nonMaxSuppression(rectangles, threshold) {
  const kept = [];
  rectangles
    .sort((a, b) => b.score - a.score)
    .forEach((candidate) => {
      const overlaps = kept.some((box) =>
        boxIou([candidate.x, candidate.y, candidate.width, candidate.height], [box.x, box.y, box.width, box.height]) > threshold,
      );
      if (!overlaps) kept.push(candidate);
    });
  return kept;
}

function findRedComponentsFromMask(mask, width, height) {
  const visited = new Uint8Array(width * height);
  const components = [];
  const stack = [];
  for (let index = 0; index < width * height; index += 1) {
    if (!mask[index] || visited[index]) continue;
    stack.length = 0;
    stack.push(index);
    visited[index] = 1;
    let count = 0;
    let minX = width;
    let minY = height;
    let maxX = 0;
    let maxY = 0;
    while (stack.length) {
      const current = stack.pop();
      const x = current % width;
      const y = Math.floor(current / width);
      count += 1;
      minX = Math.min(minX, x);
      minY = Math.min(minY, y);
      maxX = Math.max(maxX, x);
      maxY = Math.max(maxY, y);
      for (let nextY = y - 1; nextY <= y + 1; nextY += 1) {
        if (nextY < 0 || nextY >= height) continue;
        for (let nextX = x - 1; nextX <= x + 1; nextX += 1) {
          if (nextX < 0 || nextX >= width || (nextX === x && nextY === y)) continue;
          const next = nextY * width + nextX;
          if (visited[next] || !mask[next]) continue;
          visited[next] = 1;
          stack.push(next);
        }
      }
    }
    if (count >= 24) components.push({ count, x: minX, y: minY, width: maxX - minX + 1, height: maxY - minY + 1 });
  }
  return components;
}

function scoreAnnotationCandidate(candidate, mask, imageWidth, imageHeight, source) {
  const refinedCandidate = refineAnnotationCandidate(candidate, mask, imageWidth, imageHeight) || candidate;
  const width = Math.round(refinedCandidate.width);
  const height = Math.round(refinedCandidate.height);
  if (!passesBoxSize(width, height, imageWidth, imageHeight)) return null;
  const aspectRatio = width / Math.max(1, height);
  if (aspectRatio > 12 || aspectRatio < 0.08) return null;

  const metrics = annotationMetrics(mask, imageWidth, imageHeight, refinedCandidate);
  if (!isLikelyAnnotationBox(refinedCandidate, metrics)) return null;
  const area = width * height;
  const fillPenalty = 1 - Math.min(metrics.fillRatio / 0.35, 1) * 0.35;
  const edgeStrength = Math.max(metrics.edgeMin, metrics.edgeAverage * (metrics.strongSides / 4));
  const score = metrics.edgeAverage * edgeStrength * fillPenalty * area;
  return {
    ...refinedCandidate,
    x: Math.round(refinedCandidate.x),
    y: Math.round(refinedCandidate.y),
    width,
    height,
    source,
    score,
  };
}

function refineAnnotationCandidate(candidate, mask, imageWidth, imageHeight) {
  const xStart = clamp(Math.floor(candidate.x), 0, imageWidth - 1);
  const yStart = clamp(Math.floor(candidate.y), 0, imageHeight - 1);
  const xEnd = clamp(Math.ceil(candidate.x + candidate.width - 1), 0, imageWidth - 1);
  const yEnd = clamp(Math.ceil(candidate.y + candidate.height - 1), 0, imageHeight - 1);
  const boxWidth = xEnd - xStart + 1;
  const boxHeight = yEnd - yStart + 1;
  const rowCounts = new Uint32Array(boxHeight);
  const colCounts = new Uint32Array(boxWidth);

  for (let y = yStart; y <= yEnd; y += 1) {
    for (let x = xStart; x <= xEnd; x += 1) {
      if (!mask[y * imageWidth + x]) continue;
      rowCounts[y - yStart] += 1;
      colCounts[x - xStart] += 1;
    }
  }

  const horizontalBands = groupLineBands(rowCounts, Math.max(10, Math.round(boxWidth * 0.35)));
  const verticalBands = groupLineBands(colCounts, Math.max(10, Math.round(boxHeight * 0.35)));
  const horizontalPair = chooseOuterLinePair(horizontalBands, boxHeight);
  const verticalPair = chooseOuterLinePair(verticalBands, boxWidth);
  if (!horizontalPair || !verticalPair) return null;

  const top = horizontalPair[0];
  const bottom = horizontalPair[1];
  const left = verticalPair[0];
  const right = verticalPair[1];
  const topCenter = Math.round((top.start + top.end) / 2);
  const bottomCenter = Math.round((bottom.start + bottom.end) / 2);
  const leftCenter = Math.round((left.start + left.end) / 2);
  const rightCenter = Math.round((right.start + right.end) / 2);
  const refined = {
    x: xStart + leftCenter,
    y: yStart + topCenter,
    width: rightCenter - leftCenter + 1,
    height: bottomCenter - topCenter + 1,
  };
  return passesBoxSize(refined.width, refined.height, imageWidth, imageHeight) ? refined : null;
}

function chooseOuterLinePair(bands, span) {
  if (bands.length < 2) return null;
  let best = null;
  let bestScore = -Infinity;
  for (let startIndex = 0; startIndex < bands.length; startIndex += 1) {
    for (let endIndex = startIndex + 1; endIndex < bands.length; endIndex += 1) {
      const first = bands[startIndex];
      const second = bands[endIndex];
      const distance = second.end - first.start + 1;
      if (distance / span < 0.18) continue;
      const score = distance * (first.peak + second.peak);
      if (score > bestScore) {
        bestScore = score;
        best = [first, second];
      }
    }
  }
  return best;
}

function annotationMetrics(mask, imageWidth, imageHeight, candidate) {
  const xStart = clamp(Math.floor(candidate.x), 0, imageWidth - 1);
  const yStart = clamp(Math.floor(candidate.y), 0, imageHeight - 1);
  const xEnd = clamp(Math.ceil(candidate.x + candidate.width - 1), 0, imageWidth - 1);
  const yEnd = clamp(Math.ceil(candidate.y + candidate.height - 1), 0, imageHeight - 1);
  const boxWidth = xEnd - xStart + 1;
  const boxHeight = yEnd - yStart + 1;
  const band = Math.max(2, Math.min(10, Math.round(Math.min(boxWidth, boxHeight) * 0.025)));
  let redCount = 0;
  let edgeRedCount = 0;
  const topColumns = new Uint8Array(boxWidth);
  const bottomColumns = new Uint8Array(boxWidth);
  const leftRows = new Uint8Array(boxHeight);
  const rightRows = new Uint8Array(boxHeight);

  for (let y = yStart; y <= yEnd; y += 1) {
    for (let x = xStart; x <= xEnd; x += 1) {
      if (!mask[y * imageWidth + x]) continue;
      redCount += 1;
      const localX = x - xStart;
      const localY = y - yStart;
      const inTop = localY < band;
      const inBottom = localY >= boxHeight - band;
      const inLeft = localX < band;
      const inRight = localX >= boxWidth - band;
      if (inTop || inBottom || inLeft || inRight) edgeRedCount += 1;
      if (inTop) topColumns[localX] = 1;
      if (inBottom) bottomColumns[localX] = 1;
      if (inLeft) leftRows[localY] = 1;
      if (inRight) rightRows[localY] = 1;
    }
  }

  const topCoverage = coverageRatio(topColumns);
  const bottomCoverage = coverageRatio(bottomColumns);
  const leftCoverage = coverageRatio(leftRows);
  const rightCoverage = coverageRatio(rightRows);
  const edgeCoverages = [topCoverage, bottomCoverage, leftCoverage, rightCoverage];
  const edgeAverage = (topCoverage + bottomCoverage + leftCoverage + rightCoverage) / 4;
  return {
    redCount,
    fillRatio: redCount / Math.max(1, boxWidth * boxHeight),
    edgeRatio: edgeRedCount / Math.max(1, redCount),
    strongSides: edgeCoverages.filter((value) => value >= 0.62).length,
    edgeAverage,
    edgeMin: Math.min(...edgeCoverages),
  };
}

function coverageRatio(values) {
  let count = 0;
  for (let index = 0; index < values.length; index += 1) {
    if (values[index]) count += 1;
  }
  return count / Math.max(1, values.length);
}

function isLikelyAnnotationBox(candidate, metrics) {
  const perimeterEstimate = 2 * (candidate.width + candidate.height);
  return (
    metrics.redCount >= Math.max(24, perimeterEstimate * 0.12) &&
    metrics.fillRatio >= 0.0015 &&
    metrics.fillRatio <= 0.35 &&
    metrics.strongSides >= 3 &&
    metrics.edgeAverage >= 0.62
  );
}

function passesBoxSize(width, height, imageWidth, imageHeight) {
  return (
    width >= 10 &&
    height >= 10 &&
    width / imageWidth >= 0.006 &&
    height / imageHeight >= 0.008 &&
    (width * height) / (imageWidth * imageHeight) >= 0.00008 &&
    (width * height) / (imageWidth * imageHeight) <= 0.65
  );
}

function setMessage(message) {
  notice.value = message;
  setTimeout(() => {
    if (notice.value === message) notice.value = "";
  }, 2200);
}

async function loadCategoriesForScenario(scenarioId) {
  if (!scenarioId) {
    categories.value = [];
    form.category_id = null;
    return;
  }
  categories.value = await api.categories(scenarioId);
  const matched = categories.value.find((item) => item.id === Number(form.category_id));
  if (!matched) {
    form.category_id = categories.value[0]?.id || null;
  }
  if (activeView.value === "detail" && detailType.value === "single") {
    calculateSingleDebug({ quiet: true });
  }
  if (activeView.value === "detail" && detailType.value === "batch" && batchState.pairs.length) {
    scoreBatchPairsAsync();
  }
}

async function resetForm(type) {
  form.name = defaultTaskName(type);
  form.vendor_id = vendors.value[0]?.id || null;
  form.scenario_id = scenarios.value[0]?.id || null;
  await loadCategoriesForScenario(form.scenario_id);
  form.camera_point = "";
  form.reference_frame = "target";
  form.iou_threshold = normalizeIouThreshold(iouThreshold.value);
}

async function onScenarioChange() {
  await loadCategoriesForScenario(form.scenario_id);
}

function resetSingleDebug() {
  singleDebug.mode = "gt";
  singleDebug.gtImage = null;
  singleDebug.vendorImage = null;
  singleDebug.gtBoxes = [];
  singleDebug.vendorBoxes = [];
  singleDebug.results = [];
  singleDebug.comparisons = [];
  singleDebug.score = null;
  singleDebug.isDrawing = false;
  singleDebug.startPoint = null;
  singleDebug.draftBox = null;
  singleDebug.gtPlate = "";
  singleDebug.vendorPlate = "";
  singleDebug.gtImageId = null;
  singleDebug.vendorImageId = null;
  singleDebug.gtTargetCenter = null;
  singleDebug.vendorTargetCenter = null;
  singleDebug.gtTargetFrame = null;
  singleDebug.vendorTargetFrame = null;
  nextTick(drawDebugCanvas);
}

function resetBatchState() {
  batchState.gtImages = [];
  batchState.predImages = [];
  batchState.pairs = [];
  resetBatchProgress();
  if (batchGtInput.value) batchGtInput.value.value = "";
  if (batchVendorInput.value) batchVendorInput.value.value = "";
}

function resetBatchProgress() {
  batchState.progress.phase = "";
  batchState.progress.done = 0;
  batchState.progress.total = 0;
}

function extractBatchTimeKey(fileName) {
  const text = fileName.replace(/\.[^.]+$/, "");
  const full = text.match(/(20\d{2})[-_年.]?(\d{2})[-_月.]?(\d{2})[ T_日-]*(\d{2})[-_时:.]?(\d{2})[-_分:.]?(\d{2})/);
  if (full) {
    return `${full[1]}-${full[2]}-${full[3]} ${full[4]}:${full[5]}:${full[6]}`;
  }
  const clock = text.match(/(\d{1,2})[-_时:.](\d{2})[-_分:.](\d{2})/);
  if (clock) {
    return `${clock[1].padStart(2, "0")}:${clock[2]}:${clock[3]}`;
  }
  const compact = text.match(/(?<!\d)(\d{6})(?!\d)/);
  if (compact) {
    const value = compact[1];
    return `${value.slice(0, 2)}:${value.slice(2, 4)}:${value.slice(4, 6)}`;
  }
  return "";
}

async function mapWithConcurrency(items, concurrency, worker) {
  const results = new Array(items.length);
  let cursor = 0;
  const workers = Array.from({ length: Math.min(concurrency, items.length) }, async () => {
    while (cursor < items.length) {
      const index = cursor;
      cursor += 1;
      results[index] = await worker(items[index], index);
    }
  });
  await Promise.all(workers);
  return results;
}

async function loadBatchImage(file, { useTimestampOcr = false } = {}) {
  let timestampText = extractBatchTimeKey(file.name);
  let ocrMeta = null;
  if (useTimestampOcr) {
    try {
      const result = await api.extractTimestamp(file);
      ocrMeta = result;
      if (result?.timestamp_text) {
        timestampText = result.timestamp_text;
      } else if (result?.message) {
        ocrMeta = { ...result, fileName: file.name };
      }
    } catch (err) {
      ocrMeta = { ok: false, message: parseApiError(err), fileName: file.name };
    }
  }
  const fallbackKey = file.name.replace(/\.[^.]+$/, "");
  return {
    file,
    fileName: file.name,
    url: "",
    image: null,
    width: null,
    height: null,
    size: file.size,
    timeKey: timestampText || fallbackKey,
    timestampText,
    rawTimeKey: timestampText,
    ocrMeta,
    ocrPending: false,
  };
}

function applyGtImageTimestamp(image, timestampText, ocrMeta) {
  const fallbackKey = image.fileName.replace(/\.[^.]+$/, "");
  image.timestampText = timestampText;
  image.timeKey = timestampText || fallbackKey;
  image.rawTimeKey = timestampText;
  image.ocrMeta = ocrMeta;
  buildBatchPairs();
}

async function recognizeGtTimestampsInBackground(images) {
  const generation = ++batchOcrGeneration;
  batchState.progress.phase = "识别时间戳";
  batchState.progress.done = 0;
  batchState.progress.total = images.length;
  let success = 0;
  let failed = 0;
  try {
    for (let index = 0; index < images.length; index += 1) {
      if (generation !== batchOcrGeneration) return;
      const image = images[index];
      try {
        const result = await api.extractTimestamp(image.file);
        image.ocrPending = false;
        if (result?.timestamp_text) {
          applyGtImageTimestamp(image, result.timestamp_text, result);
          success += 1;
        } else {
          image.ocrMeta = result?.message ? { ...result, fileName: image.fileName, ok: false } : null;
          failed += 1;
        }
      } catch (err) {
        image.ocrPending = false;
        image.ocrMeta = { ok: false, message: parseApiError(err), fileName: image.fileName };
        failed += 1;
      }
      batchState.progress.done = index + 1;
      await scoreBatchPairsAsync();
      await nextTick();
    }
    if (generation !== batchOcrGeneration) return;
    buildBatchPairs();
    await scoreBatchPairsAsync();
    if (success === images.length) {
      setMessage(`时间戳已全部识别（${success} 张）`);
    } else if (failed > 0) {
      setMessage(`${success} 张已识别时间戳，${failed} 张未识别，可手动填写`);
    } else {
      setMessage(`${success} 张已识别时间戳`);
    }
  } finally {
    if (generation === batchOcrGeneration) {
      batchState.progress.phase = "";
      batchState.progress.done = 0;
      batchState.progress.total = 0;
    }
  }
}

function warmupBatchOcr() {
  api.ocrStatus().catch(() => {});
}

function compareBatchImages(a, b) {
  return a.timeKey.localeCompare(b.timeKey, "zh-CN", { numeric: true }) || a.fileName.localeCompare(b.fileName);
}

function createBatchPair(gtImage, predImage, index) {
  return {
    id: `PAIR-${Date.now()}-${index}`,
    timeKey: gtImage?.timeKey || predImage?.timeKey || `第${index + 1}组`,
    timestampText: gtImage?.timestampText || predImage?.timestampText || "",
    gtImage,
    predImage,
    results: [],
    score: scoreResults([]),
    iou: null,
    autoType: "待计算",
    reason: "待计算",
    review: "AUTO",
    serverPairId: null,
  };
}

function buildBatchPairs() {
  const gtSorted = [...batchState.gtImages].sort(compareBatchImages);
  const predSorted = [...batchState.predImages].sort(compareBatchImages);
  const gtKeys = new Set(gtSorted.map((item) => item.timeKey));
  const hasTimeMatch = predSorted.some((item) => gtKeys.has(item.timeKey));

  if (!hasTimeMatch) {
    const maxLength = Math.max(gtSorted.length, predSorted.length);
    batchState.pairs = Array.from({ length: maxLength }, (_, index) =>
      createBatchPair(gtSorted[index] || null, predSorted[index] || null, index),
    );
    return;
  }

  const keys = [...new Set([...gtSorted.map((item) => item.timeKey), ...predSorted.map((item) => item.timeKey)])].sort();
  batchState.pairs = keys.flatMap((key, keyIndex) => {
    const gtMatches = gtSorted.filter((item) => item.timeKey === key);
    const predMatches = predSorted.filter((item) => item.timeKey === key);
    const maxLength = Math.max(gtMatches.length, predMatches.length);
    return Array.from({ length: maxLength }, (_, index) =>
      createBatchPair(gtMatches[index] || null, predMatches[index] || null, keyIndex + index),
    );
  });
}

function batchTargetReferenceIou(gtBbox, vendorBbox, gtImage, vendorImage) {
  const gtWidth = gtBbox[2] / gtImage.width;
  const gtHeight = gtBbox[3] / gtImage.height;
  const vendorWidth = vendorBbox[2] / vendorImage.width;
  const vendorHeight = vendorBbox[3] / vendorImage.height;
  const intersection = Math.min(gtWidth, vendorWidth) * Math.min(gtHeight, vendorHeight);
  const union = gtWidth * gtHeight + vendorWidth * vendorHeight - intersection;
  return union <= 0 ? 0 : intersection / union;
}

function batchPairIou(gtBbox, vendorBbox, gtImage, vendorImage) {
  if (form.reference_frame === "image") {
    return boxIou(gtBbox, projectBox(vendorBbox, vendorImage, gtImage));
  }
  return batchTargetReferenceIou(gtBbox, vendorBbox, gtImage, vendorImage);
}

function countBatchResults(results) {
  return {
    TP: results.filter((item) => item.type === "TP").length,
    FP: results.filter((item) => item.type === "FP").length,
    FN: results.filter((item) => item.type === "FN").length,
  };
}

function formatBatchCounts(counts) {
  if (counts.TP === 1 && counts.FP === 0 && counts.FN === 0) return "TP";
  if (counts.TP === 0 && counts.FP === 1 && counts.FN === 0) return "FP";
  if (counts.TP === 0 && counts.FP === 0 && counts.FN === 1) return "FN";
  if (!counts.TP && !counts.FP && !counts.FN) return "-";
  return `TP ${counts.TP} / FP ${counts.FP} / FN ${counts.FN}`;
}

function finishBatchPair(pair, results, bestIou, forcedReason = "") {
  const score = scoreResults(results);
  const counts = countBatchResults(results);
  const autoType = formatBatchCounts(counts);
  const reason = forcedReason || results.map((item) => item.reason).filter(Boolean).join("；") || "无有效标识框";
  return {
    ...pair,
    results,
    score,
    iou: bestIou,
    autoType,
    reason,
  };
}

function evaluateBatchPair(pair) {
  const category = categoryName();
  const gtImage = pair.gtImage;
  const predImage = pair.predImage;

  if (!gtImage && !predImage) {
    return { ...pair, results: [], score: scoreResults([]), iou: null, autoType: "待计算", reason: "无图片" };
  }
  if (!gtImage) {
    return finishBatchPair(
      pair,
      [
        {
          type: "FP",
          category,
          iou: null,
          reason: "厂商有告警图片，但未匹配到同时间标准答案",
        },
      ],
      null,
    );
  }
  if (!predImage) {
    return finishBatchPair(
      pair,
      [
        {
          type: "FN",
          category,
          iou: null,
          reason: "标准答案存在，但未匹配到同时间厂商告警图片",
        },
      ],
      null,
    );
  }

  if (!gtImage.image || !predImage.image) {
    return {
      ...pair,
      results: pair.results || [],
      score: pair.score || scoreResults([]),
      iou: pair.iou ?? null,
      autoType: pair.autoType && pair.autoType !== "待计算" ? pair.autoType : "待后台评测",
      reason: pair.reason && pair.reason !== "待计算" ? pair.reason : "保存后由后台 Worker 评测",
    };
  }

  const gtBoxes = detectImageBoxes(gtImage, "gt").map((box) => ({ ...box, category }));
  const vendorBoxes = detectImageBoxes(predImage, "vendor").map((box) => ({ ...box, category }));

  if (!gtBoxes.length && !vendorBoxes.length) {
    return finishBatchPair(pair, [], null, "两张图片均未识别到红色标识框");
  }
  if (!gtBoxes.length) {
    return finishBatchPair(
      pair,
      vendorBoxes.map(() => ({
        type: "FP",
        category,
        iou: null,
        reason: "厂商图片有红框，标准答案图片未识别到红框",
      })),
      null,
    );
  }
  if (!vendorBoxes.length) {
    return finishBatchPair(
      pair,
      gtBoxes.map(() => ({
        type: "FN",
        category,
        iou: null,
        reason: "标准答案图片有红框，厂商图片未识别到红框",
      })),
      null,
    );
  }

  const vendorItems = vendorBoxes.map((box) => ({
    ...box,
    originalBbox: box.bbox,
    bbox: projectBox(box.bbox, predImage, gtImage),
  }));
  const results = evaluateAnnotationItems(gtBoxes, vendorItems, {
    iouFn: (gtItem, vendorItem) =>
      batchPairIou(gtItem.bbox, vendorItem.originalBbox || vendorItem.bbox, gtImage, predImage),
    imageIouFn: (gtItem, vendorItem) => boxIou(gtItem.bbox, vendorItem.bbox),
  });
  const bestIou = Math.max(
    ...gtBoxes.flatMap((gtBox) => vendorBoxes.map((vendorBox) => batchPairIou(gtBox.bbox, vendorBox.bbox, gtImage, predImage))),
    0,
  );
  return finishBatchPair(pair, results, Number.isFinite(bestIou) ? bestIou : null);
}

function scoreBatchPairs() {
  batchState.pairs = batchState.pairs.map((pair) => evaluateBatchPair(pair));
}

async function scoreBatchPairsAsync() {
  const hasClientImages = batchState.pairs.some((pair) => pair.gtImage?.image || pair.predImage?.image);
  if (!hasClientImages) {
    batchState.pairs = batchState.pairs.map((pair) => evaluateBatchPair(pair));
    return;
  }
  const next = [];
  for (const pair of batchState.pairs) {
    next.push(evaluateBatchPair(pair));
    await new Promise((resolve) => requestAnimationFrame(resolve));
  }
  batchState.pairs = next;
}

function effectiveBatchPairCounts(pair) {
  if (pair.review && pair.review !== "AUTO") {
    return {
      TP: pair.review === "TP" ? 1 : 0,
      FP: pair.review === "FP" ? 1 : 0,
      FN: pair.review === "FN" ? 1 : 0,
    };
  }
  return countBatchResults(pair.results || []);
}

function scoreFromBatchCounts(counts) {
  const precision = counts.TP + counts.FP === 0 ? 0 : counts.TP / (counts.TP + counts.FP);
  const recall = counts.TP + counts.FN === 0 ? 0 : counts.TP / (counts.TP + counts.FN);
  const f1 = precision + recall === 0 ? 0 : (2 * precision * recall) / (precision + recall);
  return { tp: counts.TP, fp: counts.FP, fn: counts.FN, precision, recall, f1 };
}

function aggregateBatchScore() {
  const counts = batchState.pairs.reduce(
    (acc, pair) => {
      const pairCounts = effectiveBatchPairCounts(pair);
      acc.TP += pairCounts.TP;
      acc.FP += pairCounts.FP;
      acc.FN += pairCounts.FN;
      return acc;
    },
    { TP: 0, FP: 0, FN: 0 },
  );
  return scoreFromBatchCounts(counts);
}

function batchPairRowClass(pair) {
  const counts = effectiveBatchPairCounts(pair);
  if (counts.TP > 0 && counts.FP === 0 && counts.FN === 0) return "ok";
  if (counts.FN > 0) return "warn";
  if (counts.FP > 0) return "bad";
  return "";
}

async function handleBatchFiles(kind, event) {
  if (detailReadOnly.value) return;
  const pickedFiles = [...(event.target.files || [])];
  const files = pickedFiles.filter(isImageFile);
  if (!files.length) return;
  if (pickedFiles.length !== files.length) {
    setMessage("已忽略非图片文件");
  }
  if (files.length > MAX_BATCH_FILES_PER_ROLE) {
    error.value = `单次最多上传 ${MAX_BATCH_FILES_PER_ROLE} 张图片，请拆分后重试`;
    if (event.target) event.target.value = "";
    return;
  }
  batchUploading.value = true;
  const useTimestampOcr = kind === "gt";
  const progressPhase = useTimestampOcr ? "读取文件列表" : "读取文件列表";
  batchState.progress.phase = progressPhase;
  batchState.progress.done = 0;
  batchState.progress.total = files.length;
  try {
    if (kind === "gt" && useTimestampOcr) {
      const images = await mapWithConcurrency(files, 12, async (file) => {
        const image = await loadBatchImage(file, { useTimestampOcr: false });
        image.ocrPending = true;
        batchState.progress.done += 1;
        return image;
      });
      batchState.gtImages = images;
      buildBatchPairs();
      await scoreBatchPairsAsync();
      setMessage(`已选择 ${images.length} 张标准答案图片，正在后台识别时间戳…`);
      void recognizeGtTimestampsInBackground(images);
      return;
    }
    const images = await mapWithConcurrency(files, 12, async (file) => {
      const image = await loadBatchImage(file, { useTimestampOcr: false });
      batchState.progress.done += 1;
      return image;
    });
    if (kind === "gt") {
      batchState.gtImages = images;
    } else {
      batchState.predImages = images;
    }
    buildBatchPairs();
    await scoreBatchPairsAsync();
    if (kind === "gt") {
      setMessage(`已选择 ${images.length} 张标准答案图片`);
    } else {
      setMessage(`已选择 ${images.length} 张厂商告警图片`);
    }
  } catch (err) {
    error.value = parseApiError(err);
    setMessage("图片读取失败，请重试");
  } finally {
    batchUploading.value = false;
    if (batchState.progress.phase === progressPhase) {
      batchState.progress.phase = "";
      batchState.progress.done = 0;
      batchState.progress.total = 0;
    }
  }
}

function syncBatchFromTask(task) {
  resetBatchState();
  if (!task?.pairs?.length) return;
  batchState.pairs = task.pairs.map((pair, index) => {
    const gtAsset = imageFor(pair, "gt");
    const vendorAsset = imageFor(pair, "vendor");
    const results = (pair.matches || []).map((match) => ({
      type: match.result,
      category: categoryName(),
      iou: match.iou,
      reason: match.reason,
    }));
    const counts =
      pair.manual_result && pair.manual_result !== "pending"
        ? {
            TP: pair.manual_result === "TP" ? 1 : 0,
            FP: pair.manual_result === "FP" ? 1 : 0,
            FN: pair.manual_result === "FN" ? 1 : 0,
          }
        : {
            TP: pair.tp || 0,
            FP: pair.fp || 0,
            FN: pair.fn || 0,
          };
    return {
      id: `PAIR-${pair.id}`,
      serverPairId: pair.id,
      timeKey: pair.time_key || `第${index + 1}组`,
      timestampText: pair.timestamp_text || "",
      originalTimeKey: pair.time_key || `第${index + 1}组`,
      originalTimestampText: pair.timestamp_text || "",
      gtImage: gtAsset ? { fileName: gtAsset.file_name, url: gtAsset.url, width: gtAsset.width, height: gtAsset.height } : null,
      predImage: vendorAsset
        ? { fileName: vendorAsset.file_name, url: vendorAsset.url, width: vendorAsset.width, height: vendorAsset.height }
        : null,
      results,
      score: scoreResults(results),
      iou: pair.iou,
      autoType: formatBatchCounts(counts),
      reason: pair.reason || results.map((item) => item.reason).filter(Boolean).join("；") || "-",
      review: pair.manual_result && pair.manual_result !== "pending" ? pair.manual_result : "AUTO",
    };
  });
  batchState.gtImages = batchState.pairs.map((pair) => pair.gtImage).filter(Boolean);
  batchState.predImages = batchState.pairs.map((pair) => pair.predImage).filter(Boolean);
}

async function hydrateBatchFromTask(task) {
  syncBatchFromTask(task);
}

async function persistBatchTask({ submit = false, silent = false } = {}) {
  if (detailReadOnly.value) return;
  batchOcrGeneration += 1;
  batchUploading.value = false;
  batchState.progress.phase = "保存任务";
  batchState.progress.done = 0;
  batchState.progress.total = 0;
  try {
    const task = await saveTask({ silent: true, refreshList: false });
    if (!task?.id) throw new Error("任务保存失败，请重新登录后再试");
    if (!batchState.pairs.length) {
      if (!silent) setMessage("任务已保存，请继续上传图片集");
      return;
    }

    const pairPayloads = [];
    const pairIndexes = [];
    for (let index = 0; index < batchState.pairs.length; index += 1) {
      const batchPair = batchState.pairs[index];
      let pairId = batchPair.serverPairId || currentPairs.value[index]?.id;
      if (pairId) {
        batchPair.serverPairId = pairId;
      } else {
        pairIndexes.push(index);
        pairPayloads.push({
          time_key: batchPair.timeKey || `第${index + 1}组`,
          timestamp_text: batchPair.timestampText || null,
          sort_order: index + 1,
        });
      }
    }

    if (pairPayloads.length) {
      batchState.progress.phase = "创建图片对";
      batchState.progress.done = 0;
      batchState.progress.total = pairPayloads.length;
      const createdPairs = await api.createPairs(task.id, { pairs: pairPayloads });
      createdPairs.forEach((pair, createdIndex) => {
        const batchIndex = pairIndexes[createdIndex];
        if (batchState.pairs[batchIndex]) {
          batchState.pairs[batchIndex].serverPairId = pair.id;
          batchState.pairs[batchIndex].timeKey = pair.time_key || batchState.pairs[batchIndex].timeKey;
          batchState.pairs[batchIndex].timestampText = pair.timestamp_text || "";
          batchState.pairs[batchIndex].originalTimeKey = batchState.pairs[batchIndex].timeKey || "";
          batchState.pairs[batchIndex].originalTimestampText = batchState.pairs[batchIndex].timestampText || "";
        }
      });
      batchState.progress.done = pairPayloads.length;
    }

    const updateJobs = batchState.pairs.reduce((jobs, batchPair, index) => {
      if (!batchPair.serverPairId) return jobs;
      const nextTimeKey = batchPair.timeKey || `第${index + 1}组`;
      const nextTimestampText = batchPair.timestampText || "";
      if (nextTimeKey !== (batchPair.originalTimeKey || "") || nextTimestampText !== (batchPair.originalTimestampText || "")) {
        jobs.push({
          pairId: batchPair.serverPairId,
          payload: {
            time_key: nextTimeKey,
            timestamp_text: nextTimestampText || null,
            sort_order: index + 1,
          },
          batchPair,
        });
      }
      return jobs;
    }, []);

    if (updateJobs.length) {
      batchState.progress.phase = "更新时间戳";
      batchState.progress.done = 0;
      batchState.progress.total = updateJobs.length;
      await mapWithConcurrency(updateJobs, BATCH_UPLOAD_CONCURRENCY, async (job) => {
        const updated = await api.updatePair(job.pairId, job.payload);
        job.batchPair.timeKey = updated.time_key || job.payload.time_key;
        job.batchPair.timestampText = updated.timestamp_text || "";
        job.batchPair.originalTimeKey = job.batchPair.timeKey || "";
        job.batchPair.originalTimestampText = job.batchPair.timestampText || "";
        batchState.progress.done += 1;
      });
    }

    const uploadJobs = [];
    batchState.pairs.forEach((batchPair) => {
      const pairId = batchPair.serverPairId;
      if (!pairId) return;
      if (batchPair.gtImage?.file) {
        uploadJobs.push({ pairId, role: "gt", file: batchPair.gtImage.file, timeKey: batchPair.timeKey });
      }
      if (batchPair.predImage?.file) {
        uploadJobs.push({ pairId, role: "vendor", file: batchPair.predImage.file, timeKey: batchPair.timeKey });
      }
    });

    if (uploadJobs.length) {
      batchUploading.value = true;
      batchState.progress.phase = "上传图片";
      batchState.progress.done = 0;
      batchState.progress.total = uploadJobs.length;
      await mapWithConcurrency(uploadJobs, BATCH_UPLOAD_CONCURRENCY, async (job) => {
        await api.uploadFile(task.id, job.role, job.file, job.pairId, job.timeKey);
        batchState.progress.done += 1;
      });
      batchUploading.value = false;
    }

    for (const batchPair of batchState.pairs) {
      const pairId = batchPair.serverPairId;
      if (!pairId) continue;
      if (batchPair.review && batchPair.review !== "AUTO") {
        batchState.progress.phase = "保存人工复核";
        await api.reviewPair(pairId, { manual_result: batchPair.review, reason: batchPair.reason || "" });
      }
    }

    batchState.progress.phase = "刷新任务";
    batchState.progress.done = 0;
    batchState.progress.total = 0;
    await refreshTask();
    if (submit) {
      batchState.progress.phase = "提交后台评测";
      batchState.progress.done = 0;
      batchState.progress.total = 0;
      await api.submitTask(task.id);
      await refreshTask();
      setTimeout(refreshTask, 2500);
    }
    await loadTasks();
    if (!silent) {
      setMessage(submit ? "批量评测已保存并提交" : "任务已保存");
    }
  } finally {
    batchUploading.value = false;
    resetBatchProgress();
  }
}

async function scoreAndSaveBatchRecord() {
  if (detailReadOnly.value) return false;
  if (!batchState.gtImages.length && !batchState.predImages.length) {
    setMessage("请先上传标准答案图片集和厂商告警图片集");
    return false;
  }
  loading.value = true;
  try {
    const hasClientImages = batchState.pairs.some((pair) => pair.gtImage?.image || pair.predImage?.image);
    if (hasClientImages) {
      await scoreBatchPairsAsync();
    }
    if (!batchState.pairs.length) {
      setMessage("请先上传标准答案图片集和厂商告警图片集");
      return false;
    }
    await persistBatchTask({ submit: true });
    return true;
  } catch (err) {
    error.value = parseApiError(err);
    setMessage("批量保存失败，请检查后重试");
    return false;
  } finally {
    loading.value = false;
  }
}

async function saveBatchDetailAndBack() {
  const saved = await scoreAndSaveBatchRecord();
  if (saved) {
    backToList();
  }
}

async function syncSingleDebugFromTask(task) {
  resetSingleDebug();
  const pair = task?.pairs?.[0];
  if (!pair) return;
  const gtAsset = imageFor(pair, "gt");
  const vendorAsset = imageFor(pair, "vendor");
  singleDebug.gtImageId = gtAsset?.id || null;
  singleDebug.vendorImageId = vendorAsset?.id || null;
  singleDebug.gtBoxes = (pair.annotations || [])
    .filter((item) => item.role === "gt")
    .map((item) => makeBox("gt", [item.x, item.y, item.width, item.height], item.source === "auto"));
  singleDebug.vendorBoxes = (pair.annotations || [])
    .filter((item) => item.role === "vendor")
    .map((item) => makeBox("vendor", [item.x, item.y, item.width, item.height], item.source === "auto"));
  const [gtImage, vendorImage] = await Promise.all([
    loadRemoteDebugImage(gtAsset),
    loadRemoteDebugImage(vendorAsset),
  ]);
  singleDebug.gtImage = gtImage;
  singleDebug.vendorImage = vendorImage;
  singleDebug.gtTargetFrame = pairTargetFrame(pair, "gt");
  singleDebug.vendorTargetFrame = pairTargetFrame(pair, "vendor");
  singleDebug.gtTargetCenter = frameCenter(singleDebug.gtTargetFrame);
  singleDebug.vendorTargetCenter = frameCenter(singleDebug.vendorTargetFrame);
  calculateSingleDebug({ quiet: true });
  await nextTick();
  drawDebugCanvas();
}

async function loadOptions() {
  vendors.value = await api.vendors();
  scenarios.value = await api.scenarios();
  await resetForm("single");
}

async function loadUsers() {
  users.value = await api.users();
}

async function loadVendors() {
  vendors.value = await api.vendors();
}

function isNavItemActive(key) {
  if (key === "settings") return activeView.value === "settings" || activeView.value === "userCreate";
  if (key === "vendorSettings") return activeView.value === "vendorSettings" || activeView.value === "vendorCreate";
  if (key === "singleList") {
    return activeView.value === "singleList" || (activeView.value === "detail" && detailType.value === "single");
  }
  if (key === "batchList") {
    return activeView.value === "batchList" || (activeView.value === "detail" && detailType.value === "batch");
  }
  return activeView.value === key;
}

function isNavGroupActive(item) {
  return item.children?.some((child) => isNavItemActive(child.key)) ?? false;
}

function toggleNavGroup(key) {
  navGroupOpen.value = navGroupOpen.value === key ? null : key;
  accountMenuOpen.value = false;
}

function toggleAccountMenu(event) {
  event.stopPropagation();
  accountMenuOpen.value = !accountMenuOpen.value;
  navGroupOpen.value = null;
}

function closeAccountMenu() {
  accountMenuOpen.value = false;
}

function syncSessionUser(user) {
  const next = {
    id: user.id,
    username: user.username,
    display_name: user.display_name,
    avatar_url: user.avatar_url || null,
    role: user.role,
    is_active: user.is_active,
  };
  sessionUser.value = next;
  setSession(next);
  headerAvatarBroken.value = false;
}

function openProfile() {
  closeAccountMenu();
  activeView.value = "profile";
  profileForm.display_name = currentUser.value?.display_name || "";
  profileAvatarFile.value = null;
  profileAvatarPreview.value = currentUser.value?.avatar_url || "";
  profileFormError.value = "";
}

function triggerAvatarUpload() {
  avatarFileInput.value?.click();
}

function onAvatarFileChange(event) {
  const file = event.target.files?.[0];
  if (!file) return;
  if (!file.type.startsWith("image/")) {
    profileFormError.value = "请选择图片文件";
    return;
  }
  if (file.size > 2 * 1024 * 1024) {
    profileFormError.value = "头像不能超过 2MB";
    return;
  }
  profileAvatarFile.value = file;
  profileAvatarPreview.value = URL.createObjectURL(file);
  profileFormError.value = "";
}

function onHeaderAvatarError() {
  headerAvatarBroken.value = true;
}

async function submitProfile() {
  const displayName = profileForm.display_name.trim();
  if (!displayName) {
    profileFormError.value = "显示名不能为空";
    return;
  }
  profileSaving.value = true;
  profileFormError.value = "";
  try {
    let user = await api.updateProfile({ display_name: displayName });
    if (profileAvatarFile.value) {
      user = await api.uploadAvatar(profileAvatarFile.value);
      profileAvatarFile.value = null;
      if (avatarFileInput.value) avatarFileInput.value.value = "";
    }
    syncSessionUser(user);
    profileAvatarPreview.value = user.avatar_url || profileAvatarPreview.value;
    setMessage("个人资料已保存");
  } catch (err) {
    profileFormError.value = parseApiError(err);
  } finally {
    profileSaving.value = false;
  }
}

async function enterApp(user, reloadTasks = true) {
  syncSessionUser(user);
  currentUserId.value = user.id;
  setCurrentUserId(user.id);
  isAuthenticated.value = true;
  if (reloadTasks) {
    await loadOptions();
    await loadTasks();
  }
}

async function handleLogin({ username, password }) {
  loginError.value = "";
  if (!username || !password) {
    loginError.value = "请输入用户名和密码";
    return;
  }
  loginLoading.value = true;
  try {
    const user = await api.login({ username, password });
    activeView.value = "overview";
    await enterApp(user, true);
    setMessage(`欢迎回来，${user.display_name}`);
  } catch (err) {
    loginError.value = parseApiError(err);
  } finally {
    loginLoading.value = false;
  }
}

async function restoreSession() {
  const session = getSession();
  if (!session?.id) {
    authReady.value = true;
    return;
  }
  setCurrentUserId(session.id);
  sessionUser.value = session;
  try {
    const user = await api.me();
    activeView.value = "overview";
    await enterApp(user, true);
  } catch {
    clearSession();
    setCurrentUserId(null);
    sessionUser.value = null;
    currentUserId.value = null;
    isAuthenticated.value = false;
  } finally {
    authReady.value = true;
  }
}

function resetUserForm() {
  userForm.id = null;
  userForm.username = "";
  userForm.display_name = "";
  userForm.password = "";
  userForm.role = "member";
  userForm.is_active = true;
  userFormError.value = "";
  showPassword.value = false;
}

function openCreateUserPage() {
  resetUserForm();
  activeView.value = "userCreate";
}

function backToUserList() {
  userFormError.value = "";
  activeView.value = "settings";
}

function cancelCreateUser() {
  resetUserForm();
  backToUserList();
}

function openEditUserModal(user) {
  userForm.id = user.id;
  userForm.username = user.username;
  userForm.display_name = user.display_name;
  userForm.role = user.role || "member";
  userForm.is_active = user.is_active;
  userFormError.value = "";
  userModalVisible.value = true;
}

function closeUserModal() {
  userModalVisible.value = false;
  userFormError.value = "";
}

async function submitCreateUser() {
  userFormError.value = "";
  const username = userForm.username.trim();
  const password = userForm.password;
  if (!username) {
    userFormError.value = "请填写用户名";
    return;
  }
  if (!password || password.length < 6) {
    userFormError.value = "初始密码至少 6 位";
    return;
  }
  try {
    const displayName = userForm.display_name.trim();
    await api.createUser({
      username,
      display_name: displayName || null,
      password,
      role: userForm.role,
      is_active: true,
    });
    setMessage("用户已创建");
    await loadUsers();
    backToUserList();
  } catch (err) {
    userFormError.value = err.message.includes("已存在") ? "用户名已存在" : err.message;
  }
}

async function saveUserModal() {
  userFormError.value = "";
  const displayName = userForm.display_name.trim();
  if (!displayName) {
    userFormError.value = "请填写显示名称";
    return;
  }
  try {
    const updated = await api.updateUser(userForm.id, {
      display_name: displayName,
      role: userForm.role,
      is_active: userForm.is_active,
    });
    if (updated.id === currentUserId.value) {
      sessionUser.value = updated;
      setSession(updated);
    }
    setMessage(`用户「${displayName}」已更新`);
    closeUserModal();
    await loadUsers();
    userListPage.value = 1;
  } catch (err) {
    userFormError.value =
      err.message === "Failed to fetch" ? "无法连接后端，请确认 API 服务已启动" : err.message || "保存失败";
  }
}

function roleLabel(role) {
  return role === "admin" ? "管理员" : "普通用户";
}

function userStatusLabel(isActive) {
  return isActive ? "启用" : "禁用";
}

function goUserListPage(page) {
  userListPage.value = Math.min(Math.max(1, page), userListTotalPages.value);
}

function goUserJumpPage() {
  const page = Number(userJumpPage.value);
  if (!Number.isFinite(page) || page < 1) return;
  goUserListPage(page);
  userJumpPage.value = "";
}

function resetVendorForm() {
  vendorForm.id = null;
  vendorForm.name = "";
  vendorForm.color = "#1890ff";
  vendorFormError.value = "";
}

function openCreateVendorPage() {
  resetVendorForm();
  activeView.value = "vendorCreate";
}

function backToVendorList() {
  vendorFormError.value = "";
  activeView.value = "vendorSettings";
}

function cancelCreateVendor() {
  resetVendorForm();
  backToVendorList();
}

function openEditVendorModal(vendor) {
  vendorForm.id = vendor.id;
  vendorForm.name = vendor.name;
  vendorForm.color = vendor.color || "#1890ff";
  vendorFormError.value = "";
  vendorModalVisible.value = true;
}

function closeVendorModal() {
  vendorModalVisible.value = false;
  vendorFormError.value = "";
}

function openDeleteVendorModal(vendor) {
  vendorPendingDelete.value = vendor;
  vendorDeleteModalVisible.value = true;
}

function closeDeleteVendorModal() {
  if (vendorDeleteSubmitting.value) return;
  vendorDeleteModalVisible.value = false;
  vendorPendingDelete.value = null;
}

async function submitCreateVendor() {
  vendorFormError.value = "";
  const name = vendorForm.name.trim();
  if (!name) {
    vendorFormError.value = "请填写厂商名称";
    return;
  }
  try {
    await api.createVendor({ name, color: vendorForm.color || "#1890ff" });
    setMessage("厂商已创建");
    await loadVendors();
    backToVendorList();
  } catch (err) {
    vendorFormError.value = parseApiError(err);
  }
}

async function saveVendorModal() {
  vendorFormError.value = "";
  const name = vendorForm.name.trim();
  if (!name) {
    vendorFormError.value = "请填写厂商名称";
    return;
  }
  try {
    await api.updateVendor(vendorForm.id, { name, color: vendorForm.color || "#1890ff" });
    setMessage(`厂商「${name}」已更新`);
    closeVendorModal();
    await loadVendors();
    vendorListPage.value = 1;
  } catch (err) {
    vendorFormError.value = parseApiError(err);
  }
}

async function confirmDeleteVendor() {
  if (!vendorPendingDelete.value?.id) return;
  vendorDeleteSubmitting.value = true;
  try {
    await api.deleteVendor(vendorPendingDelete.value.id);
    setMessage(`厂商「${vendorPendingDelete.value.name}」已删除`);
    closeDeleteVendorModal();
    await loadVendors();
    if (vendorListPage.value > vendorListTotalPages.value) {
      vendorListPage.value = vendorListTotalPages.value;
    }
  } catch (err) {
    error.value = parseApiError(err);
  } finally {
    vendorDeleteSubmitting.value = false;
  }
}

function goVendorListPage(page) {
  vendorListPage.value = Math.min(Math.max(1, page), vendorListTotalPages.value);
}

function goVendorJumpPage() {
  const page = Number(vendorJumpPage.value);
  if (!Number.isFinite(page) || page < 1) return;
  goVendorListPage(page);
  vendorJumpPage.value = "";
}

function logout() {
  closeAccountMenu();
  isAuthenticated.value = false;
  sessionUser.value = null;
  currentUserId.value = null;
  setCurrentUserId(null);
  clearSession();
  selectedTask.value = null;
  allTasks.value = [];
  singleTasks.value = [];
  batchTasks.value = [];
  users.value = [];
  vendors.value = [];
  scenarios.value = [];
  activeView.value = "overview";
  loginError.value = "";
  notice.value = "";
  error.value = "";
}

watch(userSearchKeyword, () => {
  userListPage.value = 1;
});

watch(userStatusFilter, () => {
  userListPage.value = 1;
});

watch(userPageSize, () => {
  userListPage.value = 1;
});

watch(filteredUsers, () => {
  if (userListPage.value > userListTotalPages.value) {
    userListPage.value = userListTotalPages.value;
  }
});

watch(vendorSearchKeyword, () => {
  vendorListPage.value = 1;
});

watch(vendorPageSize, () => {
  vendorListPage.value = 1;
});

watch(filteredVendors, () => {
  if (vendorListPage.value > vendorListTotalPages.value) {
    vendorListPage.value = vendorListTotalPages.value;
  }
});

async function loadTasks() {
  const [all, singles, batches] = await Promise.all([api.tasks(), api.tasks("single"), api.tasks("batch")]);
  allTasks.value = all;
  singleTasks.value = singles;
  batchTasks.value = batches;
}

async function refreshTask() {
  if (!selectedTask.value?.id) return;
  selectedTask.value = await api.task(selectedTask.value.id);
  await applyTaskToForm(selectedTask.value);
  if (detailType.value === "batch") {
    await hydrateBatchFromTask(selectedTask.value);
  }
  await loadTasks();
}

async function applyTaskToForm(task) {
  form.name = task.name;
  form.vendor_id = task.vendor?.id || null;
  form.scenario_id = task.scenario?.id || null;
  await loadCategoriesForScenario(form.scenario_id);
  form.category_id = task.category?.id || categories.value[0]?.id || null;
  form.camera_point = task.camera_point || "";
  form.reference_frame = task.reference_frame || "target";
  form.iou_threshold = normalizeIouThreshold(task.iou_threshold ?? 0.5);
}

async function openView(view) {
  activeView.value = view;
  navGroupOpen.value = null;
  accountMenuOpen.value = false;
  if (view === "singleList" || view === "batchList") {
    listPage.value = 1;
  }
  if (view === "settings") {
    await loadUsers();
  }
  if (view === "vendorSettings") {
    await loadVendors();
  }
  if (view === "singleList" || view === "batchList" || view === "overview") {
    await loadTasks();
  }
}

watch(activeView, (view) => {
  if (view === "singleList" || view === "batchList") {
    listPage.value = 1;
    taskSearchKeyword.value = "";
    taskStatusFilter.value = "";
  }
});

watch(taskSearchKeyword, () => {
  listPage.value = 1;
});

watch(taskStatusFilter, () => {
  listPage.value = 1;
});

watch(listPageSize, () => {
  listPage.value = 1;
});

watch(filteredTasks, () => {
  if (listPage.value > listTotalPages.value) {
    listPage.value = listTotalPages.value;
  }
});

watch(currentList, () => {
  if (listPage.value > listTotalPages.value) {
    listPage.value = listTotalPages.value;
  }
});

function goListPage(page) {
  const next = Math.min(Math.max(1, Math.floor(Number(page))), listTotalPages.value);
  listPage.value = next;
  nextTick(() => {
    taskListTableRef.value?.scrollIntoView({ block: "start", behavior: "smooth" });
  });
}

function goListJumpPage() {
  const page = Number(listJumpPage.value);
  if (!Number.isFinite(page) || page < 1) return;
  goListPage(page);
  listJumpPage.value = "";
}

const detailPageTitle = computed(() => {
  const label = detailType.value === "single" ? "单组图片调试任务" : "批量图片集评估任务";
  if (!selectedTask.value?.id) return `新建${label}`;
  return detailReadOnly.value ? `查看${label}` : `编辑${label}`;
});

async function newTask(type) {
  detailType.value = type;
  detailReadOnly.value = false;
  selectedTask.value = null;
  await resetForm(type);
  if (type === "single") resetSingleDebug();
  if (type === "batch") {
    resetBatchState();
    warmupBatchOcr();
  }
  activeView.value = "detail";
}

async function openTask(taskId, type, { readonly = false } = {}) {
  detailType.value = type;
  const preview = allTasks.value.find((item) => item.id === taskId);
  detailReadOnly.value = readonly || (preview ? isTaskViewOnly(preview.status) : false);
  if (preview) form.name = preview.name;
  if (type === "single") resetSingleDebug();
  if (type === "batch") {
    resetBatchState();
    warmupBatchOcr();
  }
  activeView.value = "detail";
  detailLoading.value = true;

  try {
    selectedTask.value = await api.task(taskId);
    detailReadOnly.value = readonly || isTaskViewOnly(selectedTask.value.status);
    if (type === "single") {
      await Promise.all([applyTaskToForm(selectedTask.value), syncSingleDebugFromTask(selectedTask.value)]);
    } else {
      await applyTaskToForm(selectedTask.value);
      await hydrateBatchFromTask(selectedTask.value);
    }
  } catch (err) {
    error.value = parseApiError(err);
    backToList();
  } finally {
    detailLoading.value = false;
  }
}

function openTaskView(taskId, type) {
  return openTask(taskId, type, { readonly: true });
}

function openTaskEdit(taskId, type) {
  const task = allTasks.value.find((item) => item.id === taskId);
  if (task && !canEditTask(task.status)) return openTaskView(taskId, type);
  return openTask(taskId, type, { readonly: false });
}

async function saveTask({ silent = false, refreshList = true } = {}) {
  if (detailReadOnly.value) return null;
  form.iou_threshold = normalizeIouThreshold(form.iou_threshold);
  const payload = {
    name: form.name,
    task_type: detailType.value,
    vendor_id: Number(form.vendor_id) || null,
    scenario_id: Number(form.scenario_id) || null,
    category_id: Number(form.category_id) || null,
    camera_point: form.camera_point || null,
    reference_frame: form.reference_frame,
    iou_threshold: normalizeIouThreshold(form.iou_threshold),
  };

  selectedTask.value = selectedTask.value?.id
    ? await api.updateTask(selectedTask.value.id, payload)
    : await api.createTask(payload);
  if (refreshList) await loadTasks();
  if (!silent) setMessage("任务已保存");
  return selectedTask.value;
}

async function ensureTask() {
  return selectedTask.value?.id ? selectedTask.value : saveTask();
}

function openDeleteTaskModal(task) {
  taskPendingDelete.value = task;
  deleteModalVisible.value = true;
}

function closeDeleteTaskModal() {
  if (deleteSubmitting.value) return;
  deleteModalVisible.value = false;
  taskPendingDelete.value = null;
}

async function confirmDeleteTask() {
  if (!taskPendingDelete.value || deleteSubmitting.value) return;
  deleteSubmitting.value = true;
  try {
    await api.deleteTask(taskPendingDelete.value.id);
    await loadTasks();
    setMessage("任务已删除");
    deleteModalVisible.value = false;
    taskPendingDelete.value = null;
  } catch (err) {
    error.value = parseApiError(err);
  } finally {
    deleteSubmitting.value = false;
  }
}

async function addPair() {
  if (detailReadOnly.value) return;
  const task = await ensureTask();
  await api.createPair(task.id, { time_key: "", sort_order: currentPairs.value.length + 1 });
  await refreshTask();
  setMessage("已新增图片对");
}

function imageFor(pair, role) {
  return pair.images?.find((image) => image.role === role);
}

function annotationsFor(pair, image) {
  if (!image) return [];
  return (pair.annotations || []).filter((item) => item.image_id === image.id);
}

function boxStyle(box, image) {
  const width = image?.width || 1;
  const height = image?.height || 1;
  return {
    left: `${(box.x / width) * 100}%`,
    top: `${(box.y / height) * 100}%`,
    width: `${(box.width / width) * 100}%`,
    height: `${(box.height / height) * 100}%`,
  };
}

async function upload(role, event, pair) {
  if (detailReadOnly.value) return;
  const file = event.target.files?.[0];
  if (!file) return;
  const task = await ensureTask();
  await api.uploadFile(task.id, role, file, pair?.id, pair?.time_key);
  event.target.value = "";
  await refreshTask();
  setMessage("图片已保存到 MinIO");
}

async function submitTask() {
  if (detailReadOnly.value) return;
  if (!selectedTask.value?.id) await saveTask();
  await api.submitTask(selectedTask.value.id);
  await refreshTask();
  setMessage("已提交 Worker 单对评测");
  setTimeout(refreshTask, 1600);
}

async function review(pair, value) {
  if (detailReadOnly.value) return;
  await api.reviewPair(pair.id, { manual_result: value || "pending", reason: pair.reason || "" });
  await refreshTask();
  setMessage("人工复核已保存");
}

function backToList() {
  activeView.value = detailType.value === "single" ? "singleList" : "batchList";
}

async function cancelDetail() {
  await loadTasks();
  backToList();
}

async function saveDetailAndBack() {
  if (detailReadOnly.value) return;
  const hadSingleImage = detailType.value === "single" && Boolean(singleDebug.gtImage || singleDebug.vendorImage);
  const hadBatchPairs = detailType.value === "batch" && batchState.pairs.length > 0;
  if (detailType.value === "batch" && !hadBatchPairs) {
    setMessage("请先上传图片集；仅保存表单不会保留评测结果");
  }
  loading.value = true;
  try {
    if (detailType.value === "single") {
      await saveSingleSample({ silent: true, allowMetadataOnly: true });
    } else if (detailType.value === "batch") {
      await persistBatchTask({ submit: false, silent: true });
    } else {
      await saveTask({ silent: true });
    }
    backToList();
    if (detailType.value === "single") {
      setMessage(hadSingleImage ? "任务已保存并评测" : "任务信息已保存，请上传图片后再次保存");
    } else {
      setMessage(hadBatchPairs ? "任务已保存" : "任务信息已保存，请上传图片集后再次保存");
    }
  } catch (err) {
    error.value = parseApiError(err);
    setMessage("保存失败，请检查图片和网络后重试");
  } finally {
    loading.value = false;
  }
}

function statusLabel(status) {
  return {
    draft: "草稿",
    processing: "评测中",
    completed: "已完成",
    failed: "失败",
  }[normalizeTaskStatus(status)] || status;
}

onMounted(() => {
  restoreSession();
  document.addEventListener("click", closeAccountMenu);
});

onUnmounted(() => {
  document.removeEventListener("click", closeAccountMenu);
});
</script>

<template>
  <div v-if="!authReady" class="auth-boot">正在加载...</div>

  <LoginPage
    v-else-if="!isAuthenticated"
    :loading="loginLoading"
    :error="loginError"
    @submit="handleLogin"
  />

  <template v-else>
  <header class="shell-header">
    <div class="brand">
      <div class="logo" aria-hidden="true">
        <img src="/logo.png" alt="" width="40" height="40" />
      </div>
      <strong>视觉大模型场景验证效果评测平台</strong>
    </div>
    <nav class="top-nav">
      <template v-for="item in navItems" :key="item.key">
        <div
          v-if="item.children?.length"
          class="nav-dropdown"
          :class="{ active: isNavGroupActive(item), open: navGroupOpen === item.key }"
        >
          <button type="button" class="nav-dropdown-trigger" @click="toggleNavGroup(item.key)">
            <span class="nav-icon" :data-icon="item.icon"></span>
            {{ item.label }}
            <span class="nav-dropdown-caret" aria-hidden="true"></span>
          </button>
          <div class="nav-dropdown-menu">
            <button
              v-for="child in item.children"
              :key="child.key"
              type="button"
              :class="{ active: isNavItemActive(child.key) }"
              @click="openView(child.key)"
            >
              <span class="nav-icon" :data-icon="child.icon"></span>
              {{ child.label }}
            </button>
          </div>
        </div>
        <button
          v-else
          type="button"
          :class="{ active: isNavItemActive(item.key) }"
          @click="openView(item.key)"
        >
          <span class="nav-icon" :data-icon="item.icon"></span>
          {{ item.label }}
        </button>
      </template>
    </nav>
    <div v-if="currentUser" class="header-account" :class="{ open: accountMenuOpen }">
      <button type="button" class="header-account-trigger" @click="toggleAccountMenu">
        <span class="header-avatar" aria-hidden="true">
          <img
            v-if="currentUser.avatar_url && !headerAvatarBroken"
            :src="currentUser.avatar_url"
            alt=""
            @error="onHeaderAvatarError"
          />
          <template v-else>{{ currentUser.display_name.slice(0, 1) }}</template>
        </span>
        <span class="header-username">{{ currentUser.display_name }}</span>
        <span class="header-account-caret" aria-hidden="true"></span>
      </button>
      <div class="header-account-menu" @click.stop>
        <button type="button" class="header-account-menu-item" @click="openProfile">
          <span class="header-menu-icon header-menu-icon--profile" aria-hidden="true"></span>
          个人中心
        </button>
        <button type="button" class="header-account-menu-item" @click="logout">
          <span class="header-menu-icon header-menu-icon--logout" aria-hidden="true"></span>
          退出登录
        </button>
      </div>
    </div>
  </header>

  <main class="page-shell">
    <div v-if="notice" class="toast">{{ notice }}</div>
    <div v-if="error" class="error-banner">{{ error }}</div>

    <section v-if="activeView === 'overview'" class="view">
      <div class="stat-grid">
        <article class="stat-card">
          <span>当前第一</span>
          <strong>{{ stats.best.vendor }}</strong>
          <small>F1 {{ fmt(stats.best.f1) }}</small>
        </article>
        <article class="stat-card">
          <span>计分图片</span>
          <strong>{{ stats.imageCount }}</strong>
          <small>已进入评测样本</small>
        </article>
        <article class="stat-card">
          <span>GT 违规目标</span>
          <strong>{{ stats.gtCount }}</strong>
          <small>人工标准答案</small>
        </article>
        <article class="stat-card">
          <span>平均 F1</span>
          <strong>{{ fmt(stats.avgF1) }}</strong>
          <small>厂商均值</small>
        </article>
      </div>

      <section class="panel ranking-panel">
        <div class="panel-head">
          <div>
            <small>RANKING</small>
            <h2>总 F1 排名</h2>
          </div>
          <label class="threshold-control">IoU 阈值
            <input
              v-model.number="iouThreshold"
              type="range"
              min="0.1"
              max="0.9"
              step="0.05"
              :style="{ '--range-progress': `${((iouThreshold - 0.1) / 0.8) * 100}%` }"
            />
            <b>{{ fmt(iouThreshold) }}</b>
          </label>
        </div>
        <table class="data-table">
          <thead>
            <tr>
              <th>序号</th>
              <th>厂商</th>
              <th>F1</th>
              <th>Precision</th>
              <th>Recall</th>
              <th>TP</th>
              <th>FP</th>
              <th>FN</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(row, index) in rankingRows" :key="row.vendor">
              <td><span class="rank-badge">{{ index + 1 }}</span></td>
              <td><span class="dot" :style="{ background: row.color }"></span>{{ row.vendor }}</td>
              <td class="metric-cell"><b>{{ fmt(row.f1) }}</b><i><em :style="{ width: `${row.f1 * 100}%` }"></em></i></td>
              <td>{{ fmt(row.precision) }}</td>
              <td>{{ fmt(row.recall) }}</td>
              <td class="ok">{{ row.tp }}</td>
              <td class="bad">{{ row.fp }}</td>
              <td class="warn">{{ row.fn }}</td>
            </tr>
          </tbody>
        </table>
      </section>

      <div class="overview-bottom">
        <section class="panel">
          <small>SCENE</small>
          <h2>分场景 F1</h2>
          <div class="scene-grid">
            <span></span>
            <b v-for="vendor in ['厂商 A', '厂商 B', '厂商 C', '厂商 D']" :key="vendor">{{ vendor }}</b>
            <template v-for="row in sampleSceneMatrix" :key="row[0]">
              <span>{{ row[0] }}</span>
              <strong
                v-for="(value, index) in row[1]"
                :key="`${row[0]}-${index}`"
                :class="{ good: value >= 0.85, mid: value >= 0.5 && value < 0.85, low: value < 0.5 }"
              >{{ fmt(value) }}</strong>
            </template>
          </div>
        </section>
        <section class="panel">
          <small>ERROR</small>
          <h2>错误归因</h2>
          <div v-for="row in rankingRows" :key="`err-${row.vendor}`" class="error-row">
            <span>{{ row.vendor }} <em>FP {{ row.fp }} / FN {{ row.fn }}</em></span>
            <i><b :style="{ width: `${Math.min(100, row.fp * 12)}%` }"></b><strong :style="{ width: `${Math.min(100, row.fn * 12)}%` }"></strong></i>
          </div>
        </section>
      </div>
    </section>

    <section v-else-if="activeView === 'singleList' || activeView === 'batchList'" class="view task-mgmt-view">
      <section class="user-list-card">
        <div class="user-list-toolbar">
          <h1 class="user-list-title">{{ taskListTitle }}</h1>
          <div class="user-list-actions">
            <button
              type="button"
              class="btn-add-user"
              @click="newTask(activeView === 'singleList' ? 'single' : 'batch')"
            >
              + 新建任务
            </button>
            <select v-model="taskStatusFilter" class="user-status-filter" aria-label="按状态筛选">
              <option value="">全部状态</option>
              <option value="draft">草稿</option>
              <option value="processing">评测中</option>
              <option value="completed">已完成</option>
              <option value="failed">失败</option>
            </select>
            <label class="user-search">
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <path
                  d="M10.5 18a7.5 7.5 0 1 1 0-15 7.5 7.5 0 0 1 0 15Zm8.2 2.3-3.4-3.4"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                />
              </svg>
              <input
                v-model="taskSearchKeyword"
                type="search"
                placeholder="搜索任务名称或厂商"
                autocomplete="off"
              />
            </label>
          </div>
        </div>

        <div ref="taskListTableRef" class="user-table-wrap">
          <table class="user-mgmt-table task-mgmt-table">
            <thead>
              <tr>
                <th class="col-index">序号</th>
                <th class="col-task">任务名称</th>
                <th class="col-center">厂商</th>
                <th class="col-center">违规场景</th>
                <th class="col-center">违规类别</th>
                <th class="col-center">摄像头点位</th>
                <th class="col-center">状态</th>
                <th class="col-center">F1</th>
                <th class="col-center">TP/FP/FN</th>
                <th class="col-center">创建时间</th>
                <th class="col-center">更新时间</th>
                <th class="col-center">创建人</th>
                <th class="col-center">操作</th>
              </tr>
            </thead>
            <tbody :key="`task-page-${listPage}-${normalizedListPageSize}`">
              <tr v-for="(task, index) in paginatedList" :key="task.id">
                <td class="col-index">{{ listRowIndex(listPage, normalizedListPageSize, index) }}</td>
                <td class="col-task">
                  <div class="task-cell">
                    <strong>{{ task.name }}</strong>
                  </div>
                </td>
                <td class="col-center">{{ task.vendor || "-" }}</td>
                <td class="col-center">{{ task.scenario || "-" }}</td>
                <td class="col-center">{{ task.category || "-" }}</td>
                <td class="col-center">{{ task.camera_point || "-" }}</td>
                <td class="col-center">{{ statusLabel(task.status) }}</td>
                <td class="col-center">{{ fmt(task.f1) }}</td>
                <td class="col-center">{{ task.tp }} / {{ task.fp }} / {{ task.fn }}</td>
                <td class="col-center time-cell">{{ formatDateTime(task.created_at) }}</td>
                <td class="col-center time-cell">{{ formatDateTime(task.updated_at) }}</td>
                <td class="col-center">{{ task.user_name || "-" }}</td>
                <td class="col-center user-actions-cell">
                  <div class="user-actions task-row-actions">
                    <button
                      type="button"
                      class="icon-action-btn icon-action-btn-view"
                      title="查看"
                      aria-label="查看"
                      @click="openTaskView(task.id, task.task_type)"
                    >
                      <svg viewBox="0 0 24 24" aria-hidden="true">
                        <path
                          d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7-10-7-10-7Z"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="2"
                        />
                        <circle cx="12" cy="12" r="3" fill="none" stroke="currentColor" stroke-width="2" />
                      </svg>
                    </button>
                    <button
                      v-if="canEditTask(task.status)"
                      type="button"
                      class="icon-action-btn icon-action-btn-edit"
                      title="编辑"
                      aria-label="编辑"
                      @click="openTaskEdit(task.id, task.task_type)"
                    >
                      <svg viewBox="0 0 24 24" aria-hidden="true">
                        <path
                          d="M4 20h4l10-10-4-4L4 16v4Z"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="2"
                          stroke-linejoin="round"
                        />
                        <path d="m14 6 4 4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" />
                      </svg>
                    </button>
                    <button
                      type="button"
                      class="icon-action-btn icon-action-btn-danger"
                      title="删除"
                      aria-label="删除"
                      @click="openDeleteTaskModal(task)"
                    >
                      <svg viewBox="0 0 24 24" aria-hidden="true">
                        <path
                          d="M4 7h16M9 7V5h6v2M7 7l1 12h8l1-12"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="2"
                          stroke-linecap="round"
                          stroke-linejoin="round"
                        />
                      </svg>
                    </button>
                  </div>
                </td>
              </tr>
              <tr v-if="!filteredTasks.length">
                <td colspan="13" class="empty">暂无任务，点击「新建任务」开始创建。</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div v-if="filteredTasks.length" class="user-list-footer">
          <span>
            显示第 {{ listPageSummary.start }}-{{ listPageSummary.end }} 条，共 {{ listPageSummary.total }} 条
          </span>
          <div class="user-pagination">
            <button type="button" class="page-btn" :disabled="listPage <= 1" @click="goListPage(listPage - 1)">‹</button>
            <button
              v-for="page in listPageNumbers"
              :key="page"
              type="button"
              class="page-btn"
              :class="{ active: page === listPage }"
              @click="goListPage(page)"
            >
              {{ page }}
            </button>
            <button
              type="button"
              class="page-btn"
              :disabled="listPage >= listTotalPages"
              @click="goListPage(listPage + 1)"
            >
              ›
            </button>
            <label class="page-size">
              每页条数:
              <select v-model.number="listPageSize">
                <option :value="10">10</option>
                <option :value="20">20</option>
                <option :value="50">50</option>
              </select>
            </label>
            <label class="page-jump">
              跳至
              <input
                v-model="listJumpPage"
                type="number"
                min="1"
                :max="listTotalPages"
                @keyup.enter="goListJumpPage"
              />
              页
            </label>
          </div>
        </div>
      </section>
    </section>

    <section v-else-if="activeView === 'detail'" class="view">
      <section class="panel detail-title">
        <div class="detail-heading">
          <div class="detail-panel-head">
            <h1>{{ detailPageTitle }}</h1>
          </div>
        </div>
        <div class="detail-actions">
          <button type="button" class="back-list-btn" @click="cancelDetail">
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M14.5 6.5 9 12l5.5 5.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" />
            </svg>
            返回列表
          </button>
          <button
            v-if="!detailReadOnly && detailType === 'batch'"
            type="button"
            class="primary-btn"
            :disabled="loading || batchUploading"
            @click="saveBatchDetailAndBack"
          >
            {{ loading ? (batchState.progress.phase || "保存中...") : "批量计算并保存" }}
          </button>
          <button
            v-else-if="!detailReadOnly"
            type="button"
            class="primary-btn"
            :disabled="loading || batchUploading"
            @click="saveDetailAndBack"
          >
            {{ loading ? "保存中..." : "保存" }}
          </button>
        </div>
      </section>

      <div v-if="detailType === 'single'" class="single-debug-workspace" :class="{ 'detail-readonly': detailReadOnly }">
        <section class="upload-grid single-debug-layout">
        <aside class="panel upload-controls form-panel debug-controls">
          <fieldset class="detail-fieldset" :disabled="detailReadOnly">
          <div class="debug-panel-head">
            <small>UPLOAD</small>
            <h2>单组图片调试</h2>
          </div>
          <div class="debug-upload-files">
            <div
              class="upload-drop"
              :class="{ 'is-dragover': uploadDrag.gt, 'has-file': singleDebug.gtImage }"
              @dragover="onDebugDragOver('gt', $event)"
              @dragleave="onDebugDragLeave('gt', $event)"
              @drop="onDebugDrop('gt', $event)"
            >
              <b>标准答案图片</b>
              <div class="upload-drop-body" role="button" tabindex="0" @click="triggerDebugFilePick('gt')" @keydown.enter.prevent="triggerDebugFilePick('gt')">
                <p class="upload-drop-hint">拖拽图片到此处，或点击选择</p>
                <p v-if="singleDebug.gtImage" class="upload-drop-name">{{ singleDebug.gtImage.fileName }}</p>
                <button type="button" class="upload-pick-btn" @click.stop="triggerDebugFilePick('gt')">选择文件</button>
              </div>
              <input ref="gtFileInput" class="upload-drop-input" type="file" accept="image/*" @change="handleDebugUpload('gt', $event)" />
            </div>
            <div
              class="upload-drop"
              :class="{ 'is-dragover': uploadDrag.vendor, 'has-file': singleDebug.vendorImage }"
              @dragover="onDebugDragOver('vendor', $event)"
              @dragleave="onDebugDragLeave('vendor', $event)"
              @drop="onDebugDrop('vendor', $event)"
            >
              <b>厂商告警图片</b>
              <div class="upload-drop-body" role="button" tabindex="0" @click="triggerDebugFilePick('vendor')" @keydown.enter.prevent="triggerDebugFilePick('vendor')">
                <p class="upload-drop-hint">拖拽图片到此处，或点击选择</p>
                <p v-if="singleDebug.vendorImage" class="upload-drop-name">{{ singleDebug.vendorImage.fileName }}</p>
                <button type="button" class="upload-pick-btn" @click.stop="triggerDebugFilePick('vendor')">选择文件</button>
              </div>
              <input ref="vendorFileInput" class="upload-drop-input" type="file" accept="image/*" @change="handleDebugUpload('vendor', $event)" />
            </div>
          </div>
          <div class="debug-metadata-grid">
            <label>任务名称<input v-model="form.name" /></label>
            <label>摄像头点位<input v-model="form.camera_point" placeholder="如 南沙窝桥桥区东向南左桥处" /></label>
            <label>厂商<select v-model="form.vendor_id"><option v-for="item in vendors" :key="item.id" :value="item.id">{{ item.name }}</option></select></label>
            <label>违规场景<select v-model="form.scenario_id" @change="onScenarioChange"><option v-for="item in scenarios" :key="item.id" :value="item.id">{{ item.name }}</option></select></label>
            <label>违规类别<select v-model="form.category_id" :disabled="!categories.length" @change="calculateSingleDebug({ quiet: true })"><option v-for="item in categories" :key="item.id" :value="item.id">{{ item.name }}</option></select></label>
            <label>参考系
              <select v-model="form.reference_frame">
                <option value="target">目标参考系</option>
                <option value="image">图片坐标系</option>
              </select>
            </label>
            <label>IoU 阈值<input v-model.number="form.iou_threshold" type="number" step="0.01" min="0" max="1" inputmode="decimal" @blur="onIouThresholdBlur" /></label>
          </div>
          <div class="plate-grid">
            <label>标准车牌<input v-model="singleDebug.gtPlate" placeholder="可选" @input="calculateSingleDebug({ quiet: true })" /></label>
            <label>厂商车牌<input v-model="singleDebug.vendorPlate" placeholder="可选" @input="calculateSingleDebug({ quiet: true })" /></label>
          </div>
          <div class="draw-toggle" role="group" aria-label="当前标框类型">
            <button :class="{ active: singleDebug.mode === 'gt' }" class="ghost-btn ghost-btn--gt" type="button" @click="setDebugMode('gt')">标准答案框</button>
            <button :class="{ active: singleDebug.mode === 'vendor' }" class="ghost-btn ghost-btn--vendor" type="button" @click="setDebugMode('vendor')">厂商告警框</button>
          </div>
          <div class="upload-actions button-grid">
            <button type="button" class="primary-btn" @click="autoDetectDebugBoxes">自动识别红框</button>
            <button type="button" class="primary-btn" :disabled="targetDetecting" @click="detectSingleDebugTargets()">{{ targetDetecting ? "识别中..." : "识别违规目标" }}</button>
            <button type="button" class="primary-btn" @click="calculateSingleDebugWithTargetDetection()">计算 IoU</button>
            <button type="button" class="ghost-btn" @click="undoDebugBox">撤销一框</button>
            <button type="button" class="ghost-btn" @click="clearDebugBoxes">清空标框</button>
          </div>
          </fieldset>
        </aside>

        <section class="panel upload-stage debug-canvas-panel">
          <div class="evidence-head panel-head">
            <div>
              <small>{{ activeDebugImage() ? `${activeDebugRole() === 'gt' ? '标准答案' : '厂商告警'} · ${activeDebugImage().fileName} · ${activeDebugImage().width}×${activeDebugImage().height}` : '未上传图片' }}</small>
              <h2>{{ activeDebugImage() ? form.name : '上传图片后自动识别红框' }}</h2>
            </div>
            <span class="status-pill score-badge">
              {{ singleDebug.score ? `TP ${singleDebug.score.tp} / FP ${singleDebug.score.fp} / FN ${singleDebug.score.fn}` : `GT ${singleDebug.gtBoxes.length} / 厂商 ${singleDebug.vendorBoxes.length}` }}
            </span>
          </div>
          <div class="canvas-shell upload-canvas-shell">
            <div v-if="detailLoading" class="detail-loading">正在加载任务数据...</div>
            <canvas
              ref="uploadCanvas"
              class="debug-canvas"
              :class="{ 'debug-canvas--readonly': detailReadOnly, 'is-loading': detailLoading }"
              @pointerdown="startDraw"
              @pointermove="moveDraw"
              @pointerup="finishDraw"
              @pointerleave="cancelDraw"
            ></canvas>
          </div>
          <div class="legend-row canvas-legend">
            <span><i class="gt-dot"></i>标准答案框</span>
            <span><i class="vendor-dot"></i>厂商告警框</span>
          </div>
        </section>
        </section>

      <section v-if="detailType === 'single'" class="dashboard-grid upload-results-grid single-result-grid">
        <section class="panel">
          <div class="panel-head compact">
            <div>
              <small>IOU</small>
              <h2>标识框交并比</h2>
            </div>
            <span class="status-pill">{{ singleDebug.comparisons.length ? `${form.reference_frame === 'target' ? '目标参考系' : '图像坐标系'} · 阈值 ${fmt(form.iou_threshold)}` : '待标框' }}</span>
          </div>
          <table class="data-table compact-table">
            <thead><tr><th>标准答案框</th><th>厂商框</th><th>GT 类别</th><th>厂商类别</th><th>IoU</th><th>是否达标</th></tr></thead>
            <tbody>
              <tr v-for="item in singleDebug.comparisons" :key="`${item.gtIndex}-${item.vendorIndex}`">
                <td>GT {{ item.gtIndex + 1 }}</td>
                <td>厂商 {{ item.vendorIndex + 1 }}</td>
                <td>{{ item.gtCategory }}</td>
                <td>{{ item.vendorCategory }}</td>
                <td><b>{{ fmt(item.iou) }}</b></td>
                <td :class="item.pass ? 'ok' : 'bad'">{{ item.pass ? '达标' : '未达标' }}</td>
              </tr>
              <tr v-if="!singleDebug.comparisons.length"><td colspan="6">请先上传图片并自动识别红框</td></tr>
            </tbody>
          </table>
        </section>
        <section class="panel">
          <div class="panel-head compact">
            <div>
              <small>SCORE</small>
              <h2>当前图片判定</h2>
            </div>
            <span class="status-pill">{{ singleDebug.results.length ? '已计算' : '待计算' }}</span>
          </div>
          <table class="data-table compact-table">
            <thead><tr><th>类型</th><th>类别</th><th>IoU</th><th>车牌</th><th>判定说明</th></tr></thead>
            <tbody>
              <tr v-for="item in singleDebug.results" :key="`${item.type}-${item.category}-${item.reason}`">
                <td><b :class="item.type.toLowerCase()">{{ item.type }}</b></td>
                <td>{{ item.category }}</td>
                <td>{{ item.iou == null ? '-' : fmt(item.iou) }}</td>
                <td>{{ item.plate || '-' }}</td>
                <td>{{ item.reason }}</td>
              </tr>
              <tr v-if="!singleDebug.results.length"><td colspan="5">待计算</td></tr>
            </tbody>
          </table>
        </section>
        <section class="panel saved-panel">
          <div class="panel-head compact">
            <div>
              <small>SAVED</small>
              <h2>已保存样本</h2>
            </div>
            <span class="status-pill">{{ singleDebug.savedCases.length }} 个样本</span>
          </div>
          <table class="data-table compact-table">
            <thead><tr><th class="col-index">序号</th><th>样本</th><th>厂商</th><th>F1</th><th>TP</th><th>FP</th><th>FN</th></tr></thead>
            <tbody>
              <tr v-for="(item, index) in singleDebug.savedCases" :key="item.id">
                <td class="col-index">{{ index + 1 }}</td>
                <td><b>{{ item.name }}</b></td>
                <td>{{ item.vendor }}</td>
                <td>{{ fmt(item.score.f1) }}</td>
                <td class="ok">{{ item.score.tp }}</td>
                <td class="bad">{{ item.score.fp }}</td>
                <td class="warn">{{ item.score.fn }}</td>
              </tr>
              <tr v-if="!singleDebug.savedCases.length"><td colspan="7">暂无保存样本</td></tr>
            </tbody>
          </table>
        </section>
      </section>
      </div>

      <div v-else class="batch-detail-workspace" :class="{ 'detail-readonly': detailReadOnly }">
        <section class="panel batch-panel">
          <fieldset class="detail-fieldset" :disabled="detailReadOnly">
            <div class="panel-head batch-panel-head">
              <div class="debug-panel-head">
                <small>BATCH</small>
                <h2>批量图片集评估</h2>
              </div>
              <span class="status-pill">{{ batchScoreSummary }}</span>
            </div>

            <div class="batch-form">
              <label>
                记录名称
                <input v-model="form.name" type="text" placeholder="如 车身广告-公交车-批量评测" />
              </label>
              <label>
                摄像头点位
                <input v-model="form.camera_point" type="text" placeholder="如 南沙窝桥桥区东向南左桥处" />
              </label>
              <label>
                厂商
                <select v-model="form.vendor_id">
                  <option v-for="item in vendors" :key="item.id" :value="item.id">{{ item.name }}</option>
                </select>
              </label>
              <label>
                违规场景
                <select v-model="form.scenario_id" @change="onScenarioChange">
                  <option v-for="item in scenarios" :key="item.id" :value="item.id">{{ item.name }}</option>
                </select>
              </label>
              <label>
                违规类别
                <select v-model="form.category_id" :disabled="!categories.length" @change="scoreBatchPairsAsync()">
                  <option v-for="item in categories" :key="item.id" :value="item.id">{{ item.name }}</option>
                </select>
              </label>
              <label>
                参考系
                <select v-model="form.reference_frame" @change="scoreBatchPairsAsync()">
                  <option value="target">目标参考系</option>
                  <option value="image">图片坐标系</option>
                </select>
              </label>
              <label>
                IoU 阈值
                <input
                  v-model.number="form.iou_threshold"
                  type="number"
                  step="0.01"
                  min="0"
                  max="1"
                  inputmode="decimal"
                  @blur="onIouThresholdBlur"
                />
              </label>
              <label class="file-control">
                <span>标准答案图片集</span>
                <input
                  ref="batchGtInput"
                  type="file"
                  accept="image/*"
                  multiple
                  :disabled="batchUploading || loading"
                  @change="handleBatchFiles('gt', $event)"
                />
                <small>{{ batchState.gtImages.length ? `${batchState.gtImages.length} 个文件` : `单次最多 ${MAX_BATCH_FILES_PER_ROLE} 张` }}</small>
              </label>
              <label class="file-control">
                <span>厂商告警图片集</span>
                <input
                  ref="batchVendorInput"
                  type="file"
                  accept="image/*"
                  multiple
                  :disabled="batchUploading || loading"
                  @change="handleBatchFiles('vendor', $event)"
                />
                <small>{{ batchState.predImages.length ? `${batchState.predImages.length} 个文件` : `单次最多 ${MAX_BATCH_FILES_PER_ROLE} 张` }}</small>
              </label>
            </div>

            <p
              v-if="batchUploading || batchState.progress.phase"
              class="batch-progress-hint batch-actions-hint"
            >
              {{ batchState.progress.phase || "处理中" }}
              <template v-if="batchState.progress.total">：{{ batchState.progress.done }} / {{ batchState.progress.total }}</template>
            </p>

            <div class="table-wrap batch-table-wrap">
              <table class="batch-results-table">
                <thead>
                  <tr>
                    <th class="col-index">序号</th>
                    <th>时间戳</th>
                    <th>标准答案</th>
                    <th>厂商告警</th>
                    <th>IoU</th>
                    <th>自动判定</th>
                    <th>人工核查</th>
                    <th>原因</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(pair, index) in batchState.pairs" :key="pair.id">
                    <td class="col-index">{{ index + 1 }}</td>
                    <td>
                      <input
                        v-model="pair.timestampText"
                        class="time-key-input"
                        placeholder="上传标准答案图后自动识别"
                        :readonly="detailReadOnly"
                      />
                    </td>
                    <td>{{ pair.gtImage?.fileName || "-" }}</td>
                    <td>{{ pair.predImage?.fileName || "-" }}</td>
                    <td>{{ pair.iou == null ? "-" : Number(pair.iou).toFixed(3) }}</td>
                    <td :class="batchPairRowClass(pair)"><b>{{ pair.autoType }}</b></td>
                    <td>
                      <select v-model="pair.review" class="review-select" :disabled="detailReadOnly">
                        <option value="AUTO">自动</option>
                        <option value="TP">TP</option>
                        <option value="FP">FP</option>
                        <option value="FN">FN</option>
                      </select>
                    </td>
                    <td>{{ pair.reason }}</td>
                  </tr>
                  <tr v-if="!batchState.pairs.length">
                    <td colspan="8">上传标准答案图片集和厂商告警图片集后开始批量评测</td>
                  </tr>
                </tbody>
              </table>
            </div>
          </fieldset>
        </section>
      </div>
    </section>

    <section v-else-if="activeView === 'settings'" class="view user-mgmt-view">
      <section class="user-list-card">
        <div class="user-list-toolbar">
          <h1 class="user-list-title">用户列表</h1>
          <div class="user-list-actions">
            <button type="button" class="btn-add-user" @click="openCreateUserPage">+ 新增用户</button>
            <select v-model="userStatusFilter" class="user-status-filter" aria-label="按状态筛选">
              <option value="">全部状态</option>
              <option value="enabled">启用</option>
              <option value="disabled">禁用</option>
            </select>
            <label class="user-search">
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <path
                  d="M10.5 18a7.5 7.5 0 1 1 0-15 7.5 7.5 0 0 1 0 15Zm8.2 2.3-3.4-3.4"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                />
              </svg>
              <input v-model="userSearchKeyword" type="search" placeholder="搜索用户名或显示名" autocomplete="off" />
            </label>
          </div>
        </div>

        <div class="user-table-wrap">
          <table class="user-mgmt-table">
            <thead>
              <tr>
                <th class="col-index">序号</th>
                <th class="col-user">用户</th>
                <th class="col-center">角色</th>
                <th class="col-center">状态</th>
                <th class="col-center">创建时间</th>
                <th class="col-center">更新时间</th>
                <th class="col-center">更新人</th>
                <th class="col-center">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr
                v-for="(user, index) in paginatedUsers"
                :key="user.id"
                :class="{ 'is-current': user.id === currentUserId }"
              >
                <td class="col-index">{{ listRowIndex(userListPage, userPageSize, index) }}</td>
                <td class="col-user">
                  <div class="user-cell">
                    <strong>{{ user.display_name }}</strong>
                    <span>{{ user.username }}</span>
                  </div>
                </td>
                <td class="col-center">{{ roleLabel(user.role) }}</td>
                <td class="col-center">
                  <span class="status-enabled">{{ userStatusLabel(user.is_active) }}</span>
                </td>
                <td class="col-center time-cell">{{ formatDateTime(user.created_at) }}</td>
                <td class="col-center time-cell">{{ formatDateTime(user.updated_at) }}</td>
                <td class="col-center">{{ user.updated_by || "-" }}</td>
                <td class="col-center user-actions-cell">
                  <div class="user-actions">
                    <button
                      type="button"
                      class="icon-action-btn icon-action-btn-edit"
                      title="编辑"
                      aria-label="编辑"
                      @click="openEditUserModal(user)"
                    >
                      <svg viewBox="0 0 24 24" aria-hidden="true">
                        <path
                          d="M4 20h4l10-10-4-4L4 16v4Z"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="2"
                          stroke-linejoin="round"
                        />
                        <path d="m14 6 4 4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" />
                      </svg>
                    </button>
                  </div>
                </td>
              </tr>
              <tr v-if="!filteredUsers.length">
                <td colspan="8" class="empty">暂无用户，点击「新增用户」创建。</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div v-if="filteredUsers.length" class="user-list-footer">
          <span>当前筛选结果 {{ filteredUsers.length }} 条</span>
          <div class="user-pagination">
            <button type="button" class="page-btn" :disabled="userListPage <= 1" @click="goUserListPage(userListPage - 1)">
              ‹
            </button>
            <button
              v-for="page in userListTotalPages"
              :key="page"
              type="button"
              class="page-btn"
              :class="{ active: page === userListPage }"
              @click="goUserListPage(page)"
            >
              {{ page }}
            </button>
            <button
              type="button"
              class="page-btn"
              :disabled="userListPage >= userListTotalPages"
              @click="goUserListPage(userListPage + 1)"
            >
              ›
            </button>
            <label class="page-size">
              每页条数:
              <select v-model.number="userPageSize">
                <option :value="10">10</option>
                <option :value="20">20</option>
                <option :value="50">50</option>
              </select>
            </label>
            <label class="page-jump">
              跳至
              <input v-model="userJumpPage" type="number" min="1" :max="userListTotalPages" @keyup.enter="goUserJumpPage" />
              页
            </label>
          </div>
        </div>
      </section>
    </section>

    <section v-else-if="activeView === 'userCreate'" class="view user-create-view">
      <section class="user-create-card">
        <header class="user-create-head">
          <div class="user-create-intro">
            <small class="user-create-tag">NEW USER</small>
            <h1>新增用户</h1>
          </div>
          <button type="button" class="back-list-btn" @click="backToUserList">
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M14.5 6.5 9 12l5.5 5.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" />
            </svg>
            返回列表
          </button>
        </header>

        <form class="user-create-form" @submit.prevent="submitCreateUser">
          <div class="user-create-fields">
            <input
              v-model="userForm.username"
              type="text"
              class="user-create-input"
              placeholder="用户名"
              autocomplete="off"
            />
            <input
              v-model="userForm.display_name"
              type="text"
              class="user-create-input"
              placeholder="显示名称 (可选)"
              autocomplete="off"
            />
            <label class="user-create-input password-input">
              <input
                v-model="userForm.password"
                :type="showPassword ? 'text' : 'password'"
                placeholder="初始密码 (至少 6 位)"
                autocomplete="new-password"
              />
              <button type="button" class="password-toggle" :aria-label="showPassword ? '隐藏密码' : '显示密码'" @click="showPassword = !showPassword">
                <svg v-if="showPassword" viewBox="0 0 24 24" aria-hidden="true">
                  <path
                    d="M3 3l18 18M10.5 12.5a3 3 0 0 0 4.2 4.2M6.7 6.8A10.8 10.8 0 0 0 12 5c5 0 9.3 4 11 7-1 1.8-3.2 3.6-5.5 4.7M9.9 9.9A3 3 0 0 0 12 15a3 3 0 0 0 2.1-.9"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                    stroke-linecap="round"
                  />
                </svg>
                <svg v-else viewBox="0 0 24 24" aria-hidden="true">
                  <path
                    d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12Zm10 3a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z"
                    fill="none"
                    stroke="currentColor"
                    stroke-width="2"
                  />
                </svg>
              </button>
            </label>
            <select v-model="userForm.role" class="user-create-select">
              <option value="member">普通用户</option>
              <option value="admin">管理员</option>
            </select>
          </div>
          <p v-if="userFormError" class="form-error user-create-error">{{ userFormError }}</p>
          <div class="user-create-actions">
            <button type="submit" class="btn-create-user">创建用户</button>
            <button type="button" class="ghost-btn user-create-cancel" @click="cancelCreateUser">取消</button>
          </div>
        </form>
      </section>
    </section>

    <section v-else-if="activeView === 'vendorSettings'" class="view user-mgmt-view">
      <section class="user-list-card">
        <div class="user-list-toolbar">
          <h1 class="user-list-title">厂商列表</h1>
          <div class="user-list-actions">
            <button type="button" class="btn-add-user" @click="openCreateVendorPage">+ 新增厂商</button>
            <label class="user-search">
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <path
                  d="M10.5 18a7.5 7.5 0 1 1 0-15 7.5 7.5 0 0 1 0 15Zm8.2 2.3-3.4-3.4"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                />
              </svg>
              <input v-model="vendorSearchKeyword" type="search" placeholder="搜索厂商名称" autocomplete="off" />
            </label>
          </div>
        </div>

        <div class="user-table-wrap">
          <table class="user-mgmt-table">
            <thead>
              <tr>
                <th class="col-index">序号</th>
                <th class="col-user">厂商</th>
                <th class="col-center">标识色</th>
                <th class="col-center">关联任务数</th>
                <th class="col-center">创建时间</th>
                <th class="col-center">更新时间</th>
                <th class="col-center">更新人</th>
                <th class="col-center">操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(vendor, index) in paginatedVendors" :key="vendor.id">
                <td class="col-index">{{ listRowIndex(vendorListPage, vendorPageSize, index) }}</td>
                <td class="col-user">
                  <div class="user-cell">
                    <strong>{{ vendor.name }}</strong>
                  </div>
                </td>
                <td class="col-center">
                  <span class="vendor-color-chip">
                    <span class="dot" :style="{ background: vendor.color || '#1890ff' }"></span>
                    {{ vendor.color || "-" }}
                  </span>
                </td>
                <td class="col-center">{{ vendor.task_count || 0 }}</td>
                <td class="col-center time-cell">{{ formatDateTime(vendor.created_at) }}</td>
                <td class="col-center time-cell">{{ formatDateTime(vendor.updated_at) }}</td>
                <td class="col-center">{{ vendor.updated_by || "-" }}</td>
                <td class="col-center user-actions-cell">
                  <div class="user-actions">
                    <button
                      type="button"
                      class="icon-action-btn icon-action-btn-edit"
                      title="编辑"
                      aria-label="编辑"
                      @click="openEditVendorModal(vendor)"
                    >
                      <svg viewBox="0 0 24 24" aria-hidden="true">
                        <path
                          d="M4 20h4l10-10-4-4L4 16v4Z"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="2"
                          stroke-linejoin="round"
                        />
                        <path d="m14 6 4 4" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" />
                      </svg>
                    </button>
                    <button
                      type="button"
                      class="icon-action-btn icon-action-btn-danger"
                      title="删除"
                      aria-label="删除"
                      @click="openDeleteVendorModal(vendor)"
                    >
                      <svg viewBox="0 0 24 24" aria-hidden="true">
                        <path
                          d="M4 7h16M9 7V5h6v2M10 11v6M14 11v6M6 7l1 14h10l1-14"
                          fill="none"
                          stroke="currentColor"
                          stroke-width="2"
                          stroke-linecap="round"
                          stroke-linejoin="round"
                        />
                      </svg>
                    </button>
                  </div>
                </td>
              </tr>
              <tr v-if="!filteredVendors.length">
                <td colspan="8" class="empty">暂无厂商，点击「新增厂商」创建。</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div v-if="filteredVendors.length" class="user-list-footer">
          <span>当前筛选结果 {{ filteredVendors.length }} 条</span>
          <div class="user-pagination">
            <button type="button" class="page-btn" :disabled="vendorListPage <= 1" @click="goVendorListPage(vendorListPage - 1)">
              ‹
            </button>
            <button
              v-for="page in vendorListTotalPages"
              :key="page"
              type="button"
              class="page-btn"
              :class="{ active: page === vendorListPage }"
              @click="goVendorListPage(page)"
            >
              {{ page }}
            </button>
            <button
              type="button"
              class="page-btn"
              :disabled="vendorListPage >= vendorListTotalPages"
              @click="goVendorListPage(vendorListPage + 1)"
            >
              ›
            </button>
            <label class="page-size">
              每页条数:
              <select v-model.number="vendorPageSize">
                <option :value="10">10</option>
                <option :value="20">20</option>
                <option :value="50">50</option>
              </select>
            </label>
            <label class="page-jump">
              跳至
              <input v-model="vendorJumpPage" type="number" min="1" :max="vendorListTotalPages" @keyup.enter="goVendorJumpPage" />
              页
            </label>
          </div>
        </div>
      </section>
    </section>

    <section v-else-if="activeView === 'vendorCreate'" class="view user-create-view">
      <section class="user-create-card">
        <header class="user-create-head">
          <div class="user-create-intro">
            <small class="user-create-tag">NEW VENDOR</small>
            <h1>新增厂商</h1>
          </div>
          <button type="button" class="back-list-btn" @click="backToVendorList">
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M14.5 6.5 9 12l5.5 5.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" />
            </svg>
            返回列表
          </button>
        </header>

        <form class="user-create-form" @submit.prevent="submitCreateVendor">
          <div class="user-create-fields">
            <input
              v-model="vendorForm.name"
              type="text"
              class="user-create-input"
              placeholder="厂商名称，如 厂商 E"
              autocomplete="off"
            />
            <label class="user-create-input vendor-color-field">
              <span>标识色</span>
              <input v-model="vendorForm.color" type="color" aria-label="厂商标识色" />
              <input v-model="vendorForm.color" type="text" placeholder="#1890ff" autocomplete="off" />
            </label>
          </div>
          <p v-if="vendorFormError" class="form-error user-create-error">{{ vendorFormError }}</p>
          <div class="user-create-actions">
            <button type="submit" class="btn-create-user">创建厂商</button>
            <button type="button" class="ghost-btn user-create-cancel" @click="cancelCreateVendor">取消</button>
          </div>
        </form>
      </section>
    </section>

    <section v-else-if="activeView === 'profile'" class="view profile-view">
      <div class="profile-shell">
        <section class="profile-card">
          <header class="profile-head">
            <div class="profile-head-copy">
              <h1>个人中心</h1>
            </div>
            <button type="button" class="profile-back-btn" @click="openView('overview')">
              <svg viewBox="0 0 24 24" aria-hidden="true">
                <path d="M14.5 6.5 9 12l5.5 5.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" />
              </svg>
              返回首页
            </button>
          </header>

          <form class="profile-form" @submit.prevent="submitProfile">
            <div class="profile-layout">
              <aside class="profile-side">
                <div class="profile-avatar-panel">
                  <div class="profile-avatar-ring">
                    <div class="profile-avatar-preview">
                      <img v-if="profileAvatarPreview" :src="profileAvatarPreview" alt="" />
                      <span v-else>{{ profileForm.display_name.slice(0, 1) || "?" }}</span>
                    </div>
                  </div>
                  <button type="button" class="profile-upload-btn" @click="triggerAvatarUpload">更换头像</button>
                  <small class="profile-upload-hint">PNG / JPG / WEBP / GIF · 最大 2MB</small>
                  <input
                    ref="avatarFileInput"
                    type="file"
                    accept="image/png,image/jpeg,image/webp,image/gif"
                    hidden
                    @change="onAvatarFileChange"
                  />
                </div>

                <div class="profile-meta">
                  <div class="profile-meta-item">
                    <span>登录账号</span>
                    <strong>{{ currentUser?.username || "-" }}</strong>
                  </div>
                  <div class="profile-meta-item">
                    <span>账户角色</span>
                    <strong>{{ roleLabel(currentUser?.role) }}</strong>
                  </div>
                </div>
              </aside>

              <div class="profile-main">
                <div class="profile-field-group">
                  <label class="profile-field">
                    <span>用户名</span>
                    <input :value="currentUser?.username || ''" type="text" class="profile-input" disabled />
                  </label>
                  <label class="profile-field">
                    <span>显示名</span>
                    <input
                      v-model="profileForm.display_name"
                      type="text"
                      class="profile-input"
                      placeholder="界面展示名称"
                      autocomplete="off"
                    />
                  </label>
                </div>

                <p v-if="profileFormError" class="profile-error">{{ profileFormError }}</p>

                <div class="profile-actions">
                  <button type="submit" class="profile-save-btn" :disabled="profileSaving">
                    {{ profileSaving ? "保存中..." : "保存资料" }}
                  </button>
                </div>
              </div>
            </div>
          </form>
        </section>
      </div>
    </section>

    <section v-else-if="activeView === 'rules'" class="view rules-view">
      <header class="rules-hero">
        <h1>评测规则</h1>
        <p class="rules-lead">
          说明平台如何保存图片对、识别红框、按 IoU 匹配并计算 Precision / Recall / F1 等核心指标。
        </p>
      </header>

      <div class="rules-grid">
        <article class="rules-card rules-card-flow">
          <div class="rules-card-head">
            <span class="rules-card-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24">
                <path
                  d="M5 3h14a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2Zm2 4h10v2H7V7Zm0 4h10v2H7v-2Zm0 4h7v2H7v-2Z"
                  fill="currentColor"
                />
              </svg>
            </span>
            <h2>评测流程</h2>
          </div>
          <p class="rules-flow-intro">
            系统按<strong>违规场景</strong>、<strong>摄像头点位</strong>、<strong>厂商</strong>与<strong>图片对</strong>保存评测记录。每个图片对由标准答案图片与厂商告警图片组成。
          </p>
          <div class="rules-flow-track" role="list" aria-label="评测流程图">
            <div class="rules-flow-step" role="listitem">
              <div class="rules-flow-step-head">
                <span class="rules-flow-badge">1</span>
                <strong>组建样本</strong>
              </div>
              <p>上传或选择标准答案图、厂商告警图，组成一对样本。</p>
            </div>
            <div class="rules-flow-connector" aria-hidden="true">
              <svg viewBox="0 0 24 24"><path d="M9 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" /></svg>
            </div>
            <div class="rules-flow-step" role="listitem">
              <div class="rules-flow-step-head">
                <span class="rules-flow-badge">2</span>
                <strong>识别红框</strong>
              </div>
              <p>Worker 自动识别画面中的红色标识框。</p>
            </div>
            <div class="rules-flow-connector" aria-hidden="true">
              <svg viewBox="0 0 24 24"><path d="M9 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" /></svg>
            </div>
            <div class="rules-flow-step" role="listitem">
              <div class="rules-flow-step-head">
                <span class="rules-flow-badge">3</span>
                <strong>框匹配</strong>
              </div>
              <p>按任务配置的 IoU 阈值进行框匹配，产出 <em>TP</em> / <em>FP</em> / <em>FN</em>。</p>
            </div>
            <div class="rules-flow-connector" aria-hidden="true">
              <svg viewBox="0 0 24 24"><path d="M9 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" /></svg>
            </div>
            <div class="rules-flow-step" role="listitem">
              <div class="rules-flow-step-head">
                <span class="rules-flow-badge">4</span>
                <strong>指标输出</strong>
              </div>
              <p>汇总计算 Precision、Recall、F1，并在列表与详情中展示。</p>
            </div>
          </div>
        </article>

        <article class="rules-card rules-card-metrics">
          <div class="rules-card-head">
            <span class="rules-card-icon rules-card-icon-metrics" aria-hidden="true">
              <svg viewBox="0 0 24 24">
                <path
                  d="M4 19V5m0 14h16M8 17V9m4 8V7m4 10v-6"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                />
              </svg>
            </span>
            <h2>指标定义</h2>
          </div>
          <div class="rules-metric-tags">
            <span class="rules-metric-tag rules-metric-tag-tp"><em>TP</em> 匹配成功</span>
            <span class="rules-metric-tag rules-metric-tag-fp"><em>FP</em> 厂商多报</span>
            <span class="rules-metric-tag rules-metric-tag-fn"><em>FN</em> 厂商漏报</span>
          </div>
          <div class="rules-formula-list">
            <div class="rules-formula-item">
              <span class="rules-formula-label">Precision</span>
              <code>TP ÷ (TP + FP)</code>
            </div>
            <div class="rules-formula-item">
              <span class="rules-formula-label">Recall</span>
              <code>TP ÷ (TP + FN)</code>
            </div>
            <div class="rules-formula-item">
              <span class="rules-formula-label">F1</span>
              <code>2 × P × R ÷ (P + R)</code>
            </div>
          </div>
          <p class="rules-footnote">任务列表与详情中的 F1、TP/FP/FN 等指标统一保留两位小数。</p>
        </article>

        <article class="rules-card rules-card-ref">
          <div class="rules-card-head">
            <span class="rules-card-icon rules-card-icon-ref" aria-hidden="true">
              <svg viewBox="0 0 24 24">
                <path
                  d="M12 3 4 8v8l8 5 8-5V8l-8-5Zm0 3.2 5 3.1v4.2l-5 3.1-5-3.1V9.3l5-3.1Z"
                  fill="currentColor"
                />
              </svg>
            </span>
            <h2>参考系说明</h2>
          </div>
          <p>
            参考系默认为<strong>目标参考系</strong>，用于减轻同一帧图片因截图尺寸、拍摄方向或画面位置偏移带来的绝对坐标差异，使跨图对比更稳定。
          </p>
          <ul class="rules-bullets">
            <li>单组调试：可切换标准答案框 / 厂商告警框，支持手动绘制与自动识别。</li>
            <li>批量评估：按文件名或顺序配对两集图片，批量计算后写入任务记录。</li>
            <li>红框颜色：标准答案为红色，厂商告警为黄色，便于叠加对比。</li>
          </ul>
        </article>
      </div>
    </section>
  </main>

  <div v-if="userModalVisible" class="modal-overlay" @click.self="closeUserModal">
    <section class="user-modal" role="dialog" aria-modal="true" aria-label="编辑用户">
      <header class="user-modal-head">
        <h2>编辑用户</h2>
        <button type="button" class="modal-close" aria-label="关闭" @click="closeUserModal">×</button>
      </header>
      <form class="user-modal-form" @submit.prevent="saveUserModal">
        <label>
          <span>用户名</span>
          <input :value="userForm.username" type="text" disabled />
        </label>
        <label>
          <span>显示名称</span>
          <input v-model="userForm.display_name" type="text" placeholder="界面展示名称" autocomplete="off" />
        </label>
        <label>
          <span>角色</span>
          <select v-model="userForm.role">
            <option value="admin">管理员</option>
            <option value="member">普通用户</option>
          </select>
        </label>
        <label>
          <span>状态</span>
          <select v-model="userForm.is_active">
            <option :value="true">启用</option>
            <option :value="false">禁用</option>
          </select>
        </label>
        <p v-if="userFormError" class="form-error">{{ userFormError }}</p>
        <footer class="user-modal-actions">
          <button type="button" class="ghost-btn" @click="closeUserModal">取消</button>
          <button type="submit" class="btn-add-user">保存</button>
        </footer>
      </form>
    </section>
  </div>

  <div v-if="vendorModalVisible" class="modal-overlay" @click.self="closeVendorModal">
    <section class="user-modal" role="dialog" aria-modal="true" aria-label="编辑厂商">
      <header class="user-modal-head">
        <h2>编辑厂商</h2>
        <button type="button" class="modal-close" aria-label="关闭" @click="closeVendorModal">×</button>
      </header>
      <form class="user-modal-form" @submit.prevent="saveVendorModal">
        <label>
          <span>厂商名称</span>
          <input v-model="vendorForm.name" type="text" placeholder="如 厂商 A" autocomplete="off" />
        </label>
        <label class="vendor-color-field vendor-color-field-modal">
          <span>标识色</span>
          <div class="vendor-color-inputs">
            <input v-model="vendorForm.color" type="color" aria-label="厂商标识色" />
            <input v-model="vendorForm.color" type="text" placeholder="#1890ff" autocomplete="off" />
          </div>
        </label>
        <p v-if="vendorFormError" class="form-error">{{ vendorFormError }}</p>
        <footer class="user-modal-actions">
          <button type="button" class="ghost-btn" @click="closeVendorModal">取消</button>
          <button type="submit" class="btn-add-user">保存</button>
        </footer>
      </form>
    </section>
  </div>

  <div v-if="vendorDeleteModalVisible" class="modal-overlay" @click.self="closeDeleteVendorModal">
    <section class="user-modal delete-modal" role="dialog" aria-modal="true" aria-label="删除厂商确认">
      <header class="user-modal-head">
        <h2>删除厂商</h2>
        <button type="button" class="modal-close" aria-label="关闭" :disabled="vendorDeleteSubmitting" @click="closeDeleteVendorModal">×</button>
      </header>
      <div class="delete-modal-body">
        <p class="delete-warning">确认删除该厂商吗？若已有评测任务关联将无法删除。</p>
        <div class="delete-task-name">{{ vendorPendingDelete?.name || "-" }}</div>
      </div>
      <footer class="user-modal-actions delete-modal-actions">
        <button type="button" class="ghost-btn" :disabled="vendorDeleteSubmitting" @click="closeDeleteVendorModal">取消</button>
        <button type="button" class="danger-btn" :disabled="vendorDeleteSubmitting" @click="confirmDeleteVendor">
          {{ vendorDeleteSubmitting ? "删除中..." : "确认删除" }}
        </button>
      </footer>
    </section>
  </div>

  <div v-if="deleteModalVisible" class="modal-overlay" @click.self="closeDeleteTaskModal">
    <section class="user-modal delete-modal" role="dialog" aria-modal="true" aria-label="删除任务确认">
      <header class="user-modal-head">
        <h2>删除任务</h2>
        <button type="button" class="modal-close" aria-label="关闭" :disabled="deleteSubmitting" @click="closeDeleteTaskModal">×</button>
      </header>
      <div class="delete-modal-body">
        <p class="delete-warning">确认删除该任务吗？删除后不可恢复。</p>
        <div class="delete-task-name">{{ taskPendingDelete?.name || "-" }}</div>
      </div>
      <footer class="user-modal-actions delete-modal-actions">
        <button type="button" class="ghost-btn" :disabled="deleteSubmitting" @click="closeDeleteTaskModal">取消</button>
        <button type="button" class="danger-btn" :disabled="deleteSubmitting" @click="confirmDeleteTask">
          {{ deleteSubmitting ? "删除中..." : "确认删除" }}
        </button>
      </footer>
    </section>
  </div>
  </template>
</template>
