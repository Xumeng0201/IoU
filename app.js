const vendors = [
  { id: "vendor-a", name: "厂商 A", color: "#1d746d" },
  { id: "vendor-b", name: "厂商 B", color: "#376da3" },
  { id: "vendor-c", name: "厂商 C", color: "#b66f14" },
  { id: "vendor-d", name: "厂商 D", color: "#6b5e95" },
];

const scenarios = [
  { id: "street-drying", name: "沿街晾晒", group: "城市管理" },
  { id: "street-business", name: "占道经营", group: "城市管理" },
  { id: "muck-truck", name: "渣土车", group: "城市管理/交通治理" },
  { id: "vehicle-ad", name: "车身广告", group: "城市管理/交通治理" },
  { id: "delivery-traffic", name: "快递即配违法", group: "交通治理" },
];

const violationCategories = [
  "沿街晾晒",
  "占道经营",
  "渣土车-未苫盖",
  "渣土车-车身脏污",
  "渣土车-号牌问题",
  "车身广告-互联网企业车辆",
  "车身广告-公交车",
  "车身广告-其他社会车辆",
  "快递即配-三轮车占用非机动车道",
  "快递即配-非机动车占机动车道",
  "快递即配-逆行",
  "快递即配-闯红灯",
  "快递即配-越线停车",
];

const frames = [
  {
    id: "F001",
    camera: "朝阳路-01",
    timestamp: "2026-05-26 07:32:00",
    scenarioId: "street-drying",
    scene: "drying",
    scored: true,
    exclusionReason: "",
  },
  {
    id: "F002",
    camera: "朝阳路-02",
    timestamp: "2026-05-26 07:33:00",
    scenarioId: "street-drying",
    scene: "emptyStreet",
    scored: true,
    exclusionReason: "",
  },
  {
    id: "F003",
    camera: "中山街-03",
    timestamp: "2026-05-26 10:12:00",
    scenarioId: "street-business",
    scene: "business",
    scored: true,
    exclusionReason: "",
  },
  {
    id: "F004",
    camera: "工地东门-04",
    timestamp: "2026-05-26 14:08:00",
    scenarioId: "muck-truck",
    scene: "truck",
    scored: true,
    exclusionReason: "",
  },
  {
    id: "F005",
    camera: "青年路口-05",
    timestamp: "2026-05-26 16:20:00",
    scenarioId: "vehicle-ad",
    scene: "adCar",
    scored: true,
    exclusionReason: "",
  },
  {
    id: "F006",
    camera: "学校路口-06",
    timestamp: "2026-05-26 18:01:00",
    scenarioId: "delivery-traffic",
    scene: "delivery",
    scored: true,
    exclusionReason: "",
  },
  {
    id: "F007",
    camera: "中山街-03",
    timestamp: "2026-05-26 06:58:00",
    scenarioId: "street-business",
    scene: "business",
    scored: false,
    exclusionReason: "开业筹备时段",
  },
  {
    id: "F008",
    camera: "青年路口-05",
    timestamp: "2026-05-26 16:26:00",
    scenarioId: "vehicle-ad",
    scene: "emptyRoad",
    scored: true,
    exclusionReason: "",
  },
];

const gtAnnotations = [
  gt("G001", "F001", "沿街晾晒", [300, 118, 180, 74]),
  gt("G002", "F003", "占道经营", [150, 275, 220, 155]),
  gt("G003", "F003", "占道经营", [610, 288, 150, 125]),
  gt("G004", "F004", "渣土车-未苫盖", [205, 228, 455, 160], "京A12345"),
  gt("G005", "F004", "渣土车-车身脏污", [205, 228, 455, 160], "京A12345"),
  gt("G006", "F004", "渣土车-号牌问题", [205, 228, 455, 160]),
  gt("G007", "F005", "车身广告-互联网企业车辆", [330, 245, 310, 130], "沪B23456"),
  gt("G008", "F006", "快递即配-逆行", [505, 286, 120, 95]),
  gt("G009", "F006", "快递即配-闯红灯", [505, 286, 120, 95]),
  gt("G010", "F006", "快递即配-非机动车占机动车道", [690, 270, 100, 110]),
  gt("G011", "F007", "占道经营", [165, 280, 210, 140]),
];

const predictions = [
  pred("P001", "vendor-a", "F001", "沿街晾晒", [292, 112, 190, 80], 0.94),
  pred("P002", "vendor-a", "F003", "占道经营", [145, 270, 224, 160], 0.91),
  pred("P003", "vendor-a", "F003", "占道经营", [615, 290, 145, 122], 0.88),
  pred("P004", "vendor-a", "F004", "渣土车-未苫盖", [210, 230, 450, 158], 0.96, "京A12345"),
  pred("P005", "vendor-a", "F004", "渣土车-车身脏污", [210, 230, 450, 158], 0.92, "京A12345"),
  pred("P006", "vendor-a", "F004", "渣土车-号牌问题", [212, 232, 446, 155], 0.89),
  pred("P007", "vendor-a", "F004", "渣土车-未苫盖", [212, 232, 446, 155], 0.74, "京A12345"),
  pred("P008", "vendor-a", "F005", "车身广告-互联网企业车辆", [326, 242, 316, 136], 0.93, "沪B23456"),
  pred("P009", "vendor-a", "F006", "快递即配-逆行", [502, 282, 124, 98], 0.86),
  pred("P010", "vendor-a", "F006", "快递即配-非机动车占机动车道", [685, 266, 106, 115], 0.82),

  pred("P101", "vendor-b", "F001", "沿街晾晒", [304, 120, 172, 70], 0.89),
  pred("P102", "vendor-b", "F003", "占道经营", [148, 274, 216, 148], 0.84),
  pred("P103", "vendor-b", "F004", "渣土车-未苫盖", [208, 228, 448, 156], 0.88, "京A12345"),
  pred("P104", "vendor-b", "F004", "渣土车-号牌问题", [208, 228, 448, 156], 0.81),
  pred("P105", "vendor-b", "F005", "车身广告-互联网企业车辆", [332, 248, 300, 126], 0.85, "沪B23456"),
  pred("P106", "vendor-b", "F006", "快递即配-逆行", [512, 290, 112, 90], 0.78),

  pred("P201", "vendor-c", "F001", "沿街晾晒", [296, 116, 186, 80], 0.93),
  pred("P202", "vendor-c", "F001", "沿街晾晒", [720, 110, 88, 62], 0.61),
  pred("P203", "vendor-c", "F002", "沿街晾晒", [180, 150, 110, 70], 0.67),
  pred("P204", "vendor-c", "F003", "占道经营", [150, 274, 220, 152], 0.91),
  pred("P205", "vendor-c", "F003", "占道经营", [606, 284, 160, 132], 0.87),
  pred("P206", "vendor-c", "F003", "占道经营", [405, 320, 92, 80], 0.58),
  pred("P207", "vendor-c", "F004", "渣土车-未苫盖", [200, 226, 462, 164], 0.94, "京A12345"),
  pred("P208", "vendor-c", "F004", "渣土车-车身脏污", [200, 226, 462, 164], 0.89, "京A12345"),
  pred("P209", "vendor-c", "F004", "渣土车-号牌问题", [200, 226, 462, 164], 0.84),
  pred("P210", "vendor-c", "F005", "车身广告-其他社会车辆", [328, 242, 316, 136], 0.73, "沪B23456"),
  pred("P211", "vendor-c", "F006", "快递即配-逆行", [502, 282, 126, 98], 0.9),
  pred("P212", "vendor-c", "F006", "快递即配-闯红灯", [502, 282, 126, 98], 0.88),
  pred("P213", "vendor-c", "F006", "快递即配-非机动车占机动车道", [682, 265, 112, 118], 0.82),
  pred("P214", "vendor-c", "F006", "快递即配-闯红灯", [500, 280, 130, 104], 0.63),

  pred("P301", "vendor-d", "F001", "沿街晾晒", [332, 142, 70, 32], 0.72),
  pred("P302", "vendor-d", "F003", "占道经营", [148, 275, 220, 150], 0.77),
  pred("P303", "vendor-d", "F003", "沿街晾晒", [610, 286, 150, 126], 0.52),
  pred("P304", "vendor-d", "F004", "渣土车-未苫盖", [220, 235, 400, 135], 0.7, "京A12345"),
  pred("P305", "vendor-d", "F004", "渣土车-车身广告", [215, 232, 420, 150], 0.51, "京A12345"),
  pred("P306", "vendor-d", "F005", "车身广告-互联网企业车辆", [330, 245, 310, 130], 0.8, "沪B00000"),
  pred("P307", "vendor-d", "F006", "快递即配-闯红灯", [507, 290, 112, 88], 0.69),
  pred("P308", "vendor-d", "F008", "车身广告-公交车", [390, 245, 220, 110], 0.57),
];

const state = {
  view: "overview",
  uploadMode: "single",
  iouThreshold: 0.5,
  strictPlate: true,
  selectedVendorId: "vendor-a",
  selectedScenarioId: "all",
  selectedResult: "all",
  selectedFrameId: null,
};

const uploadState = {
  mode: "gt",
  gtImage: null,
  predImage: null,
  gtBoxes: [],
  predBoxes: [],
  savedCases: [],
  lastResults: [],
  referenceMode: "target",
  isDrawing: false,
  startPoint: null,
  draftBox: null,
};

const batchState = {
  gtImages: [],
  predImages: [],
  pairs: [],
  savedRecords: [],
};

const els = {};

document.addEventListener("DOMContentLoaded", () => {
  bindElements();
  bindEvents();
  populateFilters();
  render();
});

function gt(id, frameId, category, bbox, plate = "") {
  return {
    id,
    frameId,
    category,
    bbox,
    plate,
    plateRequired: Boolean(plate),
  };
}

function pred(id, vendorId, frameId, category, bbox, confidence, plate = "") {
  return { id, vendorId, frameId, category, bbox, confidence, plate };
}

function bindElements() {
  [
    "summaryMetrics",
    "rankingBody",
    "scenarioMatrix",
    "errorBars",
    "iouThreshold",
    "thresholdLabel",
    "strictPlateToggle",
    "vendorFilter",
    "scenarioFilter",
    "resultFilter",
    "caseList",
    "evidenceCanvas",
    "selectedCamera",
    "selectedFrame",
    "scoreBadge",
    "caseDetailBody",
    "datasetBody",
    "datasetSummary",
    "pageTitle",
    "exportBtn",
    "gtImageInput",
    "predImageInput",
    "uploadCaseName",
    "uploadVendorSelect",
    "uploadScenarioSelect",
    "uploadCategorySelect",
    "uploadReferenceMode",
    "gtUploadPlate",
    "predUploadPlate",
    "drawGtBtn",
    "drawPredBtn",
    "autoDetectUploadBoxes",
    "undoUploadBox",
    "clearUploadBoxes",
    "scoreUploadCase",
    "saveUploadCase",
    "uploadCanvas",
    "uploadImageMeta",
    "uploadCaseTitle",
    "uploadStatusBadge",
    "uploadScoreSummary",
    "uploadIouSummary",
    "uploadIouBody",
    "uploadResultBody",
    "uploadCasesBody",
    "uploadSavedSummary",
    "batchRecordName",
    "batchScenarioSelect",
    "batchCameraInput",
    "batchVendorSelect",
    "batchCategorySelect",
    "batchReferenceMode",
    "batchGtInput",
    "batchPredInput",
    "scoreBatchUpload",
    "clearBatchUpload",
    "batchScoreSummary",
    "batchPairsBody",
    "savedBatchSummary",
    "savedBatchBody",
    "newSingleTaskBtn",
    "newTaskBtn",
    "closeTaskDetail",
    "singleTaskListPage",
    "taskListPage",
    "taskDetailPanel",
    "taskDetailTitle",
    "singleImageTab",
    "batchSetTab",
    "singleTaskListBody",
    "singleTaskListCount",
    "singleTaskSearchInput",
    "singleTaskStatusFilter",
    "taskListBody",
    "taskListCount",
    "taskSearchInput",
    "taskStatusFilter",
  ].forEach((id) => {
    els[id] = document.getElementById(id);
  });
}

function bindEvents() {
  document.querySelectorAll(".nav-tab").forEach((button) => {
    button.addEventListener("click", () => {
      state.view = button.dataset.view;
      if (button.dataset.uploadMode) {
        state.uploadMode = button.dataset.uploadMode;
      }
      document.querySelectorAll(".nav-tab").forEach((tab) => tab.classList.remove("active"));
      button.classList.add("active");
      document.querySelectorAll(".view").forEach((view) => view.classList.remove("active"));
      document.getElementById(`${state.view}View`).classList.add("active");
      if (state.view === "upload") {
        els.taskDetailPanel.classList.add("hidden");
      }
      els.pageTitle.textContent = pageTitle(state.view);
      render();
    });
  });

  els.iouThreshold.addEventListener("input", (event) => {
    state.iouThreshold = Number(event.target.value);
    render();
  });

  els.strictPlateToggle.addEventListener("change", (event) => {
    state.strictPlate = event.target.checked;
    render();
  });

  els.vendorFilter.addEventListener("change", (event) => {
    state.selectedVendorId = event.target.value;
    state.selectedFrameId = null;
    renderReview();
  });

  els.scenarioFilter.addEventListener("change", (event) => {
    state.selectedScenarioId = event.target.value;
    state.selectedFrameId = null;
    renderReview();
  });

  els.resultFilter.addEventListener("change", (event) => {
    state.selectedResult = event.target.value;
    state.selectedFrameId = null;
    renderReview();
  });

  els.exportBtn.addEventListener("click", exportCsv);

  els.gtImageInput.addEventListener("change", (event) => handleImageUpload("gt", event.target.files[0]));
  els.predImageInput.addEventListener("change", (event) => handleImageUpload("pred", event.target.files[0]));
  els.drawGtBtn.addEventListener("click", () => setUploadMode("gt"));
  els.drawPredBtn.addEventListener("click", () => setUploadMode("pred"));
  els.autoDetectUploadBoxes.addEventListener("click", autoDetectUploadBoxes);
  els.undoUploadBox.addEventListener("click", undoUploadBox);
  els.clearUploadBoxes.addEventListener("click", clearUploadBoxes);
  els.scoreUploadCase.addEventListener("click", () => scoreUploadCase());
  els.saveUploadCase.addEventListener("click", saveUploadCase);
  els.uploadCaseName.addEventListener("input", () => renderUploadStatus());
  els.uploadCategorySelect.addEventListener("change", () => {
    refreshUploadBoxMetadata();
    renderUpload();
  });
  els.uploadReferenceMode.addEventListener("change", (event) => {
    uploadState.referenceMode = event.target.value;
    renderUpload();
  });
  els.gtUploadPlate.addEventListener("input", () => {
    refreshUploadBoxMetadata();
    renderUpload();
  });
  els.predUploadPlate.addEventListener("input", () => {
    refreshUploadBoxMetadata();
    renderUpload();
  });
  els.uploadCanvas.addEventListener("pointerdown", startUploadDraw);
  els.uploadCanvas.addEventListener("pointermove", moveUploadDraw);
  els.uploadCanvas.addEventListener("pointerup", finishUploadDraw);
  els.uploadCanvas.addEventListener("pointerleave", cancelUploadDraft);

  els.batchGtInput.addEventListener("change", (event) => handleBatchFiles("gt", event.target.files));
  els.batchPredInput.addEventListener("change", (event) => handleBatchFiles("pred", event.target.files));
  els.scoreBatchUpload.addEventListener("click", scoreAndSaveBatchRecord);
  els.clearBatchUpload.addEventListener("click", clearBatchUpload);
  els.batchReferenceMode.addEventListener("change", () => scoreBatchPairs());
  els.batchCategorySelect.addEventListener("change", () => scoreBatchPairs());
  els.batchRecordName.addEventListener("input", renderTaskList);
  els.batchCameraInput.addEventListener("input", renderTaskList);
  els.batchScenarioSelect.addEventListener("change", renderTaskList);
  els.batchVendorSelect.addEventListener("change", renderTaskList);
  els.batchPairsBody.addEventListener("change", handleBatchPairChange);
  els.batchPairsBody.addEventListener("input", handleBatchPairInput);
  els.newSingleTaskBtn.addEventListener("click", newSingleTask);
  els.newTaskBtn.addEventListener("click", newBatchTask);
  els.closeTaskDetail.addEventListener("click", hideTaskDetail);
  els.singleTaskSearchInput.addEventListener("input", renderSingleTaskList);
  els.singleTaskStatusFilter.addEventListener("change", renderSingleTaskList);
  els.singleTaskListBody.addEventListener("click", handleSingleTaskListClick);
  els.taskSearchInput.addEventListener("input", renderTaskList);
  els.taskStatusFilter.addEventListener("change", renderTaskList);
  els.taskListBody.addEventListener("click", handleTaskListClick);
  document.querySelectorAll(".detail-tab").forEach((button) => {
    button.addEventListener("click", () => setTaskDetailTab(button.dataset.detailTab));
  });
}

function populateFilters() {
  els.vendorFilter.innerHTML = vendors
    .map((vendor) => `<option value="${vendor.id}">${vendor.name}</option>`)
    .join("");

  els.scenarioFilter.innerHTML = [
    `<option value="all">全部场景</option>`,
    ...scenarios.map((scenario) => `<option value="${scenario.id}">${scenario.name}</option>`),
  ].join("");

  els.uploadVendorSelect.innerHTML = vendors
    .map((vendor) => `<option value="${vendor.id}">${vendor.name}</option>`)
    .join("");

  els.uploadScenarioSelect.innerHTML = scenarios
    .map((scenario) => `<option value="${scenario.id}">${scenario.name}</option>`)
    .join("");

  els.uploadCategorySelect.innerHTML = violationCategories
    .map((category) => `<option value="${category}">${category}</option>`)
    .join("");

  els.batchVendorSelect.innerHTML = vendors
    .map((vendor) => `<option value="${vendor.id}">${vendor.name}</option>`)
    .join("");

  els.batchScenarioSelect.innerHTML = scenarios
    .map((scenario) => `<option value="${scenario.id}">${scenario.name}</option>`)
    .join("");

  els.batchCategorySelect.innerHTML = violationCategories
    .map((category) => `<option value="${category}">${category}</option>`)
    .join("");
}

function render() {
  els.thresholdLabel.textContent = state.iouThreshold.toFixed(2);
  if (state.view === "overview") {
    renderOverview();
  }
  if (state.view === "review") {
    renderReview();
  }
  if (state.view === "upload") {
    renderUpload();
  }
  if (state.view === "dataset") {
    renderDataset();
  }
}

function renderOverview() {
  const ranking = getRanking();
  const best = ranking[0];
  const includedFrames = frames.filter((frame) => frame.scored).length;
  const gtCount = gtAnnotations.filter((item) => frameById(item.frameId).scored).length;
  const averageF1 = average(ranking.map((row) => row.score.f1));

  els.summaryMetrics.innerHTML = [
    metricCard("当前第一", best.vendor.name, `F1 ${percent(best.score.f1)}`),
    metricCard("计分图片", includedFrames, `${frames.length - includedFrames} 张排除`),
    metricCard("GT 违规目标", gtCount, "人工标准答案"),
    metricCard("平均 F1", percent(averageF1), "四家厂商均值"),
  ].join("");

  els.rankingBody.innerHTML = ranking
    .map(
      (row, index) => `
        <tr>
          <td><span class="rank-cell">${index + 1}</span></td>
          <td>
            <div class="vendor-cell">
              <i class="vendor-dot" style="background:${row.vendor.color}"></i>
              <strong>${row.vendor.name}</strong>
            </div>
          </td>
          <td>
            <div class="f1-cell">
              <strong>${percent(row.score.f1)}</strong>
              <span class="bar-track"><span class="bar-fill" style="width:${row.score.f1 * 100}%;background:${row.vendor.color}"></span></span>
            </div>
          </td>
          <td>${percent(row.score.precision)}</td>
          <td>${percent(row.score.recall)}</td>
          <td class="ok">${row.score.tp}</td>
          <td class="bad">${row.score.fp}</td>
          <td class="warn">${row.score.fn}</td>
        </tr>
      `,
    )
    .join("");

  renderScenarioMatrix();
  renderErrorBars(ranking);
}

function renderScenarioMatrix() {
  const rows = scenarios.map((scenario) => {
    const cells = vendors
      .map((vendor) => {
        const result = evaluateVendor(vendor.id, { scenarioId: scenario.id });
        return `<div class="heat-cell" title="${vendor.name}" style="background:${heatColor(result.score.f1)}">${percent(result.score.f1)}</div>`;
      })
      .join("");
    return `<div class="scenario-row"><div class="scenario-name">${scenario.name}</div>${cells}</div>`;
  });

  els.scenarioMatrix.innerHTML = [
    `<div class="scenario-row">
      <div class="scenario-name"></div>
      ${vendors.map((vendor) => `<div class="scenario-name">${vendor.name}</div>`).join("")}
    </div>`,
    ...rows,
  ].join("");
}

function renderErrorBars(ranking) {
  const maxErrors = Math.max(...ranking.map((row) => row.score.fp + row.score.fn), 1);
  els.errorBars.innerHTML = ranking
    .map((row) => {
      const fpWidth = (row.score.fp / maxErrors) * 100;
      const fnWidth = (row.score.fn / maxErrors) * 100;
      return `
        <div class="error-row">
          <div class="error-label">
            <strong>${row.vendor.name}</strong>
            <span>FP ${row.score.fp} / FN ${row.score.fn}</span>
          </div>
          <div class="stack">
            <span class="fp" style="width:${fpWidth}%"></span>
            <span class="fn" style="width:${fnWidth}%"></span>
          </div>
        </div>
      `;
    })
    .join("");
}

function renderReview() {
  const evaluation = evaluateVendor(state.selectedVendorId, {
    scenarioId: state.selectedScenarioId,
  });
  const frameSummaries = getFrameSummaries(evaluation.results);
  const visibleSummaries = frameSummaries.filter((summary) => {
    if (state.selectedResult === "all") return true;
    return summary.counts[state.selectedResult] > 0;
  });

  if (!state.selectedFrameId && visibleSummaries.length) {
    state.selectedFrameId = visibleSummaries[0].frame.id;
  }

  els.caseList.innerHTML = visibleSummaries.length
    ? visibleSummaries.map(renderCaseItem).join("")
    : `<div class="case-item"><strong>没有匹配样本</strong><span>当前筛选条件下无结果</span></div>`;

  document.querySelectorAll(".case-item[data-frame-id]").forEach((item) => {
    item.addEventListener("click", () => {
      state.selectedFrameId = item.dataset.frameId;
      renderReview();
    });
  });

  const selected = visibleSummaries.find((summary) => summary.frame.id === state.selectedFrameId) || visibleSummaries[0];
  if (!selected) {
    clearEvidence();
    return;
  }

  const frameResults = evaluation.results.filter((item) => item.frameId === selected.frame.id);
  renderEvidence(selected.frame, frameResults);
}

function renderCaseItem(summary) {
  const active = summary.frame.id === state.selectedFrameId ? "active" : "";
  return `
    <button class="case-item ${active}" type="button" data-frame-id="${summary.frame.id}">
      <strong>${summary.frame.id} · ${scenarioById(summary.frame.scenarioId).name}</strong>
      <span>${summary.frame.camera} / ${summary.frame.timestamp}</span>
      <div class="case-badges">
        <i class="case-badge TP">TP ${summary.counts.TP}</i>
        <i class="case-badge FP">FP ${summary.counts.FP}</i>
        <i class="case-badge FN">FN ${summary.counts.FN}</i>
      </div>
    </button>
  `;
}

function renderEvidence(frame, results) {
  const vendor = vendorById(state.selectedVendorId);
  els.selectedCamera.textContent = `${frame.camera} · ${frame.timestamp}`;
  els.selectedFrame.textContent = `${frame.id} · ${scenarioById(frame.scenarioId).name}`;
  const counts = countResults(results);
  els.scoreBadge.textContent = `${vendor.name}  TP ${counts.TP} / FP ${counts.FP} / FN ${counts.FN}`;

  drawFrame(frame, results);

  els.caseDetailBody.innerHTML = results
    .map((item) => {
      const plate = item.plate || "-";
      return `
        <tr>
          <td class="${resultClass(item.type)}">${item.type}</td>
          <td>${item.category}</td>
          <td>${item.iou === null ? "-" : item.iou.toFixed(2)}</td>
          <td>${plate}</td>
          <td>${item.reason}</td>
        </tr>
      `;
    })
    .join("");
}

function clearEvidence() {
  els.selectedCamera.textContent = "摄像头";
  els.selectedFrame.textContent = "样本帧";
  els.scoreBadge.textContent = "待选择";
  els.caseDetailBody.innerHTML = "";
  const ctx = els.evidenceCanvas.getContext("2d");
  ctx.clearRect(0, 0, els.evidenceCanvas.width, els.evidenceCanvas.height);
}

function renderDataset() {
  const includedFrames = frames.filter((frame) => frame.scored).length;
  const gtCount = gtAnnotations.filter((item) => frameById(item.frameId).scored).length;
  els.datasetSummary.textContent = `${includedFrames} 张计分 / ${gtCount} 个 GT`;
  els.datasetBody.innerHTML = frames
    .map((frame) => {
      const gtCountInFrame = gtAnnotations.filter((item) => item.frameId === frame.id).length;
      return `
        <tr>
          <td><strong>${frame.id}</strong></td>
          <td>${frame.camera}</td>
          <td>${frame.timestamp}</td>
          <td>${scenarioById(frame.scenarioId).name}</td>
          <td>${gtCountInFrame}</td>
          <td class="${frame.scored ? "ok" : "warn"}">${frame.scored ? "计分" : "排除"}</td>
          <td>${frame.exclusionReason || "-"}</td>
        </tr>
      `;
    })
    .join("");
}

function renderUpload() {
  syncUploadPages();
  renderSingleTaskList();
  renderTaskList();
  renderUploadCanvas();
  const hasBoxes = uploadState.gtBoxes.length || uploadState.predBoxes.length;
  if (hasBoxes) {
    const evaluation = evaluateUploadCase();
    uploadState.lastResults = evaluation.results;
    renderUploadIouComparisons();
    renderUploadResults(uploadState.lastResults);
    renderUploadStatus(evaluation.score);
  } else {
    renderUploadStatus();
    els.uploadIouSummary.textContent = "待标框";
    els.uploadIouBody.innerHTML = `<tr><td colspan="6">请先绘制标准答案框和厂商告警框</td></tr>`;
    els.uploadScoreSummary.textContent = "待计算";
    els.uploadResultBody.innerHTML = `<tr><td colspan="5">待计算</td></tr>`;
  }
  renderSavedUploadCases();
  renderBatchPairs();
  renderSavedBatchRecords();
}

async function handleImageUpload(kind, file) {
  if (!file) return;
  const imageData = await loadImage(file);
  if (kind === "gt") {
    uploadState.gtImage = imageData;
    uploadState.gtBoxes = detectImageBoxes(imageData, "gt");
    setUploadMode("gt");
  } else {
    uploadState.predImage = imageData;
    uploadState.predBoxes = detectImageBoxes(imageData, "pred");
    setUploadMode("pred");
  }
  uploadState.lastResults = [];
  renderUpload();
}

function loadImage(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const image = new Image();
      image.onload = () => {
        resolve({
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

function setUploadMode(mode) {
  uploadState.mode = mode;
  els.drawGtBtn.classList.toggle("active", mode === "gt");
  els.drawPredBtn.classList.toggle("active", mode === "pred");
  renderUpload();
}

function startUploadDraw(event) {
  const imageData = activeUploadImage();
  if (!imageData) return;
  uploadState.isDrawing = true;
  uploadState.startPoint = uploadCanvasPoint(event);
  uploadState.draftBox = null;
  els.uploadCanvas.setPointerCapture(event.pointerId);
}

function moveUploadDraw(event) {
  if (!uploadState.isDrawing || !uploadState.startPoint) return;
  const point = uploadCanvasPoint(event);
  uploadState.draftBox = normalizeDraftBox(uploadState.startPoint, point);
  renderUploadCanvas();
}

function finishUploadDraw(event) {
  if (!uploadState.isDrawing || !uploadState.startPoint) return;
  const point = uploadCanvasPoint(event);
  const bbox = normalizeDraftBox(uploadState.startPoint, point);
  uploadState.isDrawing = false;
  uploadState.startPoint = null;
  uploadState.draftBox = null;
  if (bbox[2] < 8 || bbox[3] < 8) {
    renderUploadCanvas();
    return;
  }

  const annotation = {
    id: `${uploadState.mode.toUpperCase()}-${Date.now()}`,
    category: els.uploadCategorySelect.value,
    plate: uploadState.mode === "gt" ? els.gtUploadPlate.value.trim() : els.predUploadPlate.value.trim(),
    plateRequired: uploadState.mode === "gt" && Boolean(els.gtUploadPlate.value.trim()),
    bbox,
  };

  if (uploadState.mode === "gt") {
    uploadState.gtBoxes.push(annotation);
  } else {
    uploadState.predBoxes.push(annotation);
  }
  uploadState.lastResults = [];
  renderUpload();
}

function cancelUploadDraft() {
  if (!uploadState.isDrawing) return;
  uploadState.isDrawing = false;
  uploadState.startPoint = null;
  uploadState.draftBox = null;
  renderUploadCanvas();
}

function undoUploadBox() {
  const boxes = uploadState.mode === "gt" ? uploadState.gtBoxes : uploadState.predBoxes;
  boxes.pop();
  uploadState.lastResults = [];
  renderUpload();
}

function clearUploadBoxes() {
  uploadState.gtBoxes = [];
  uploadState.predBoxes = [];
  uploadState.lastResults = [];
  renderUpload();
}

function autoDetectUploadBoxes() {
  if (uploadState.gtImage) {
    uploadState.gtBoxes = detectImageBoxes(uploadState.gtImage, "gt");
  }
  if (uploadState.predImage) {
    uploadState.predBoxes = detectImageBoxes(uploadState.predImage, "pred");
  }
  uploadState.lastResults = [];
  renderUpload();
}

function scoreUploadCase(options = {}) {
  refreshUploadBoxMetadata();
  const evaluation = evaluateUploadCase();
  uploadState.lastResults = evaluation.results;
  renderUploadIouComparisons();
  renderUploadResults(evaluation.results);
  renderUploadStatus(evaluation.score);
  if (!options.quiet) {
    renderUploadCanvas();
  }
  return evaluation;
}

function saveUploadCase() {
  const evaluation = scoreUploadCase({ quiet: true });
  if (!evaluation.results.length) return;
  uploadState.savedCases.push({
    id: `UPLOAD-${uploadState.savedCases.length + 1}`,
    name: els.uploadCaseName.value.trim() || `上传样本-${uploadState.savedCases.length + 1}`,
    vendorId: els.uploadVendorSelect.value,
    scenarioId: els.uploadScenarioSelect.value,
    category: els.uploadCategorySelect.value,
    referenceMode: uploadState.referenceMode,
    createdAt: formatDateTime(new Date()),
    score: evaluation.score,
    results: evaluation.results,
    gtImage: uploadState.gtImage,
    predImage: uploadState.predImage,
    gtBoxes: uploadState.gtBoxes.map((box) => ({ ...box })),
    predBoxes: uploadState.predBoxes.map((box) => ({ ...box })),
  });
  hideTaskDetail();
  clearSingleUploadTask();
  renderSingleTaskList();
  renderSavedUploadCases();
}

function evaluateUploadCase() {
  refreshUploadBoxMetadata();
  const gtImage = uploadState.gtImage || uploadState.predImage;
  const predImage = uploadState.predImage || uploadState.gtImage;
  if (!gtImage || !predImage) {
    return { results: [], score: scoreResults([]) };
  }

  const gtItems = uploadState.gtBoxes.map((box) => ({ ...box }));
  const predItems = uploadState.predBoxes.map((box) => ({
    ...box,
    originalBbox: box.bbox,
    bbox: projectBox(box.bbox, predImage, gtImage),
  }));
  const results = evaluateAnnotationItems(gtItems, predItems, {
    iouFn: (gtItem, predItem) => uploadPairIou(gtItem.bbox, predItem.originalBbox || predItem.bbox, gtImage, predImage),
    imageIouFn: (gtItem, predItem) => iou(gtItem.bbox, predItem.bbox),
  });
  return { results, score: scoreResults(results) };
}

function getUploadIouComparisons() {
  const gtImage = uploadState.gtImage || uploadState.predImage;
  const predImage = uploadState.predImage || uploadState.gtImage;
  if (!gtImage || !predImage) return [];

  return uploadState.gtBoxes.flatMap((gtBox, gtIndex) =>
    uploadState.predBoxes.map((predBox, predIndex) => {
      const mappedPredBbox = projectBox(predBox.bbox, predImage, gtImage);
      const overlap = uploadPairIou(gtBox.bbox, predBox.bbox, gtImage, predImage);
      return {
        gtIndex,
        predIndex,
        gtCategory: gtBox.category,
        predCategory: predBox.category,
        iou: overlap,
        imageIou: iou(gtBox.bbox, mappedPredBbox),
        pass: overlap >= state.iouThreshold,
      };
    }),
  );
}

function uploadPairIou(gtBbox, predBbox, gtImage, predImage) {
  if (uploadState.referenceMode === "image") {
    return iou(gtBbox, projectBox(predBbox, predImage, gtImage));
  }
  return targetReferenceIou(gtBbox, predBbox, gtImage, predImage);
}

function targetReferenceIou(gtBbox, predBbox, gtImage, predImage) {
  const gtWidth = gtBbox[2] / gtImage.width;
  const gtHeight = gtBbox[3] / gtImage.height;
  const predWidth = predBbox[2] / predImage.width;
  const predHeight = predBbox[3] / predImage.height;
  const intersection = Math.min(gtWidth, predWidth) * Math.min(gtHeight, predHeight);
  const union = gtWidth * gtHeight + predWidth * predHeight - intersection;
  return union <= 0 ? 0 : intersection / union;
}

function refreshUploadBoxMetadata() {
  const category = els.uploadCategorySelect.value;
  const gtPlate = els.gtUploadPlate.value.trim();
  const predPlate = els.predUploadPlate.value.trim();
  uploadState.gtBoxes = uploadState.gtBoxes.map((box) => ({
    ...box,
    category,
    plate: gtPlate,
    plateRequired: Boolean(gtPlate),
  }));
  uploadState.predBoxes = uploadState.predBoxes.map((box) => ({
    ...box,
    category,
    plate: predPlate,
  }));
}

function detectImageBoxes(imageData, kind) {
  const canvas = document.createElement("canvas");
  canvas.width = imageData.width;
  canvas.height = imageData.height;
  const ctx = canvas.getContext("2d", { willReadFrequently: true });
  ctx.drawImage(imageData.image, 0, 0, imageData.width, imageData.height);
  const pixels = ctx.getImageData(0, 0, imageData.width, imageData.height).data;
  const mask = createRedMask(pixels, imageData.width, imageData.height);
  const rectangles = findRectanglesFromMask(mask, imageData.width, imageData.height);
  const fallbackComponents = findRedComponentsFromMask(mask, imageData.width, imageData.height).filter((item) =>
    isLikelyAnnotationBox(item, imageData.width, imageData.height),
  );
  const candidates = rectangles.length ? rectangles : fallbackComponents;
  return candidates
    .sort((a, b) => b.width * b.height - a.width * a.height)
    .slice(0, 12)
    .map((item, index) => ({
      id: `${kind.toUpperCase()}-AUTO-${index + 1}`,
      category: els.uploadCategorySelect.value,
      plate: kind === "gt" ? els.gtUploadPlate.value.trim() : els.predUploadPlate.value.trim(),
      plateRequired: kind === "gt" && Boolean(els.gtUploadPlate.value.trim()),
      bbox: [item.x, item.y, item.width, item.height],
      autoDetected: true,
    }));
}

function createRedMask(pixels, width, height) {
  const total = width * height;
  const mask = new Uint8Array(total);
  for (let index = 0; index < total; index += 1) {
    const offset = index * 4;
    const r = pixels[offset];
    const g = pixels[offset + 1];
    const b = pixels[offset + 2];
    if (r > 170 && g < 135 && b < 135 && r > g * 1.35 && r > b * 1.35) {
      mask[index] = 1;
    }
  }
  return mask;
}

function findRectanglesFromMask(mask, width, height) {
  const rowCounts = new Uint32Array(height);
  const colCounts = new Uint32Array(width);
  for (let y = 0; y < height; y += 1) {
    const rowOffset = y * width;
    for (let x = 0; x < width; x += 1) {
      if (!mask[rowOffset + x]) continue;
      rowCounts[y] += 1;
      colCounts[x] += 1;
    }
  }

  const minHorizontalRun = Math.max(10, Math.round(width * 0.01));
  const minVerticalRun = Math.max(10, Math.round(height * 0.01));
  const horizontalBands = groupLineBands(rowCounts, minHorizontalRun);
  const verticalBands = groupLineBands(colCounts, minVerticalRun);
  const rectangles = [];

  for (let topIndex = 0; topIndex < horizontalBands.length; topIndex += 1) {
    for (let bottomIndex = topIndex + 1; bottomIndex < horizontalBands.length; bottomIndex += 1) {
      const top = horizontalBands[topIndex];
      const bottom = horizontalBands[bottomIndex];
      for (let leftIndex = 0; leftIndex < verticalBands.length; leftIndex += 1) {
        for (let rightIndex = leftIndex + 1; rightIndex < verticalBands.length; rightIndex += 1) {
          const left = verticalBands[leftIndex];
          const right = verticalBands[rightIndex];
          const x = left.start;
          const y = top.start;
          const boxWidth = right.end - left.start + 1;
          const boxHeight = bottom.end - top.start + 1;
          if (!passesBoxSize(boxWidth, boxHeight, width, height)) continue;

          const topCoverage = horizontalStripCoverage(mask, width, height, top, x, right.end);
          const bottomCoverage = horizontalStripCoverage(mask, width, height, bottom, x, right.end);
          const leftCoverage = verticalStripCoverage(mask, width, height, left, y, bottom.end);
          const rightCoverage = verticalStripCoverage(mask, width, height, right, y, bottom.end);
          const edgeScore = (topCoverage + bottomCoverage + leftCoverage + rightCoverage) / 4;
          if (topCoverage < 0.45 || bottomCoverage < 0.45 || leftCoverage < 0.45 || rightCoverage < 0.45) continue;

          rectangles.push({
            x,
            y,
            width: boxWidth,
            height: boxHeight,
            score: edgeScore * boxWidth * boxHeight,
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
        iou([candidate.x, candidate.y, candidate.width, candidate.height], [box.x, box.y, box.width, box.height]) >
        threshold,
      );
      if (!overlaps) kept.push(candidate);
    });
  return kept;
}

function findRedComponentsFromMask(mask, width, height) {
  const total = width * height;
  const visited = new Uint8Array(total);

  const components = [];
  const stack = [];

  for (let index = 0; index < total; index += 1) {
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
      if (x < minX) minX = x;
      if (x > maxX) maxX = x;
      if (y < minY) minY = y;
      if (y > maxY) maxY = y;

      const left = current - 1;
      const right = current + 1;
      const up = current - width;
      const down = current + width;
      if (x > 0 && mask[left] && !visited[left]) {
        visited[left] = 1;
        stack.push(left);
      }
      if (x < width - 1 && mask[right] && !visited[right]) {
        visited[right] = 1;
        stack.push(right);
      }
      if (y > 0 && mask[up] && !visited[up]) {
        visited[up] = 1;
        stack.push(up);
      }
      if (y < height - 1 && mask[down] && !visited[down]) {
        visited[down] = 1;
        stack.push(down);
      }
    }

    if (count >= 40) {
      components.push({
        count,
        x: minX,
        y: minY,
        width: maxX - minX + 1,
        height: maxY - minY + 1,
      });
    }
  }

  return components;
}

function isLikelyAnnotationBox(component, imageWidth, imageHeight) {
  const area = component.width * component.height;
  const density = component.count / Math.max(1, area);
  const widthRatio = component.width / imageWidth;
  const heightRatio = component.height / imageHeight;
  const perimeterEstimate = 2 * (component.width + component.height);
  return (
    component.width >= 12 &&
    component.height >= 12 &&
    widthRatio >= 0.008 &&
    heightRatio >= 0.01 &&
    component.count >= perimeterEstimate * 0.65 &&
    density >= 0.004 &&
    density <= 0.24
  );
}

function passesBoxSize(width, height, imageWidth, imageHeight) {
  return (
    width >= 12 &&
    height >= 12 &&
    width / imageWidth >= 0.008 &&
    height / imageHeight >= 0.01 &&
    (width * height) / (imageWidth * imageHeight) >= 0.00035
  );
}

function evaluateAnnotationItems(gtItems, predItems, options = {}) {
  const itemIou = options.iouFn || ((gtItem, predItem) => iou(gtItem.bbox, predItem.bbox));
  const imageIou = options.imageIouFn || ((gtItem, predItem) => iou(gtItem.bbox, predItem.bbox));
  const candidates = [];
  const results = [];

  gtItems.forEach((gtItem) => {
    predItems.forEach((predItem) => {
      const overlap = itemIou(gtItem, predItem);
      if (
        gtItem.category === predItem.category &&
        overlap >= state.iouThreshold &&
        plateMatches(gtItem, predItem)
      ) {
        candidates.push({ gtItem, predItem, overlap });
      }
    });
  });

  candidates.sort((a, b) => b.overlap - a.overlap);

  const matchedGt = new Set();
  const matchedPred = new Set();

  candidates.forEach((candidate) => {
    if (matchedGt.has(candidate.gtItem.id) || matchedPred.has(candidate.predItem.id)) return;
    matchedGt.add(candidate.gtItem.id);
    matchedPred.add(candidate.predItem.id);
    results.push({
      type: "TP",
      frameId: "UPLOAD",
      category: candidate.gtItem.category,
      bbox: candidate.predItem.bbox,
      gtBbox: candidate.gtItem.bbox,
      predBbox: candidate.predItem.bbox,
      iou: candidate.overlap,
      plate: candidate.predItem.plate || candidate.gtItem.plate,
      reason: "同类别、IoU达标、字段一致",
    });
  });

  predItems.forEach((predItem) => {
    if (matchedPred.has(predItem.id)) return;
    const nearest = nearestAnnotationItem(
      gtItems,
      (gtItem) => itemIou(gtItem, predItem),
      (gtItem) => imageIou(gtItem, predItem),
    );
    results.push({
      type: "FP",
      frameId: "UPLOAD",
      category: predItem.category,
      bbox: predItem.bbox,
      predBbox: predItem.bbox,
      gtBbox: nearest.item ? nearest.item.bbox : null,
      iou: nearest.iou,
      plate: predItem.plate,
      reason: fpReason(predItem, nearest, matchedGt),
    });
  });

  gtItems.forEach((gtItem) => {
    if (matchedGt.has(gtItem.id)) return;
    const nearest = nearestAnnotationItem(
      predItems,
      (predItem) => itemIou(gtItem, predItem),
      (predItem) => imageIou(gtItem, predItem),
    );
    results.push({
      type: "FN",
      frameId: "UPLOAD",
      category: gtItem.category,
      bbox: gtItem.bbox,
      gtBbox: gtItem.bbox,
      predBbox: nearest.item ? nearest.item.bbox : null,
      iou: nearest.iou,
      plate: gtItem.plate,
      reason: fnReason(gtItem, nearest),
    });
  });

  return results;
}

function nearestAnnotationItem(items, iouFn, imageIouFn = null) {
  if (!items.length) return { item: null, iou: null };
  return items
    .map((item) => ({ item, iou: iouFn(item), imageIou: imageIouFn ? imageIouFn(item) : null }))
    .sort((a, b) => b.iou - a.iou)[0];
}

function renderUploadResults(results) {
  const score = scoreResults(results);
  els.uploadScoreSummary.textContent = `F1 ${percent(score.f1)} / P ${percent(score.precision)} / R ${percent(score.recall)}`;
  els.uploadResultBody.innerHTML = results.length
    ? results
        .map(
          (item) => `
            <tr>
              <td class="${resultClass(item.type)}">${item.type}</td>
              <td>${item.category}</td>
              <td>${item.iou === null ? "-" : item.iou.toFixed(2)}</td>
              <td>${item.plate || "-"}</td>
              <td>${item.reason}</td>
            </tr>
          `,
        )
        .join("")
    : `<tr><td colspan="5">暂无可计算标框</td></tr>`;
}

function renderUploadIouComparisons() {
  const comparisons = getUploadIouComparisons();
  if (!uploadState.gtBoxes.length || !uploadState.predBoxes.length) {
    els.uploadIouSummary.textContent = `GT ${uploadState.gtBoxes.length} / 厂商 ${uploadState.predBoxes.length}`;
    els.uploadIouBody.innerHTML = `<tr><td colspan="6">需要至少 1 个标准答案框和 1 个厂商告警框</td></tr>`;
    return;
  }

  const best = comparisons.reduce((current, item) => (item.iou > current.iou ? item : current), comparisons[0]);
  const modeLabel = uploadState.referenceMode === "target" ? "目标参考系" : "图像坐标系";
  els.uploadIouSummary.textContent = `${modeLabel}最高 IoU ${best.iou.toFixed(2)} / 阈值 ${state.iouThreshold.toFixed(2)}`;
  els.uploadIouBody.innerHTML = comparisons
    .sort((a, b) => b.iou - a.iou)
    .map(
      (item) => `
        <tr>
          <td>GT ${item.gtIndex + 1}</td>
          <td>厂商 ${item.predIndex + 1}</td>
          <td>${item.gtCategory}</td>
          <td>${item.predCategory}</td>
          <td><strong title="图像坐标系IoU ${item.imageIou.toFixed(3)}">${item.iou.toFixed(3)}</strong></td>
          <td class="${item.pass ? "ok" : "bad"}">${item.pass ? "达标" : "未达标"}</td>
        </tr>
      `,
    )
    .join("");
}

function renderSavedUploadCases() {
  els.uploadSavedSummary.textContent = `${uploadState.savedCases.length} 个样本`;
  els.uploadCasesBody.innerHTML = uploadState.savedCases.length
    ? uploadState.savedCases
        .map((item) => {
          const vendor = vendorById(item.vendorId);
          return `
            <tr>
              <td><strong>${item.name}</strong></td>
              <td>${vendor.name}</td>
              <td>${percent(item.score.f1)}</td>
              <td class="ok">${item.score.tp}</td>
              <td class="bad">${item.score.fp}</td>
              <td class="warn">${item.score.fn}</td>
            </tr>
          `;
        })
        .join("")
    : `<tr><td colspan="6">暂无保存样本</td></tr>`;
}

function renderSingleTaskList() {
  const query = (els.singleTaskSearchInput?.value || "").trim().toLowerCase();
  const status = els.singleTaskStatusFilter?.value || "all";
  const rows = getSingleTaskRows().filter((row) => {
    const haystack = [row.name, row.scenarioName, row.vendorName, row.category].join(" ").toLowerCase();
    const queryMatch = !query || haystack.includes(query);
    const statusMatch = status === "all" || row.status === status;
    return queryMatch && statusMatch;
  });

  els.singleTaskListCount.textContent = `当前筛选结果 ${rows.length} 条`;
  els.singleTaskListBody.innerHTML = rows.length
    ? rows
        .map(
          (row) => `
            <tr>
              <td><strong>${row.name}</strong></td>
              <td>${row.scenarioName}</td>
              <td>${row.vendorName}</td>
              <td>${row.createdAt}</td>
              <td><span class="status-pill ${row.status}">${row.status === "completed" ? "已完成" : "草稿"}</span></td>
              <td>${row.score ? percent(row.score.f1) : "-"}</td>
              <td>${row.score ? `${row.score.tp}/${row.score.fp}/${row.score.fn}` : "-"}</td>
              <td>
                <div class="row-actions">
                  <button class="text-btn" type="button" data-action="open" data-task-id="${row.id}">查看</button>
                  ${
                    row.status === "completed"
                      ? `<button class="text-btn danger" type="button" data-action="delete" data-task-id="${row.id}">删除</button>`
                      : ""
                  }
                </div>
              </td>
            </tr>
          `,
        )
        .join("")
    : `<tr><td colspan="8">暂无单组图片调试任务，点击“新建单组图片调试”开始</td></tr>`;
}

function getSingleTaskRows() {
  const savedRows = uploadState.savedCases.map((record) => {
    const vendor = vendorById(record.vendorId);
    const scenario = scenarioById(record.scenarioId);
    return {
      id: record.id,
      name: record.name,
      scenarioName: scenario.name,
      vendorName: vendor.name,
      category: record.category,
      createdAt: record.createdAt || "-",
      status: "completed",
      score: record.score,
    };
  });

  if (!hasSingleDraft()) {
    return savedRows;
  }

  const draftScore = evaluateUploadCase().score;
  const draftScenario = scenarioById(els.uploadScenarioSelect.value);
  const draftVendor = vendorById(els.uploadVendorSelect.value);
  return [
    {
      id: "single-draft",
      name: els.uploadCaseName.value.trim() || "未命名单组图片调试",
      scenarioName: draftScenario.name,
      vendorName: draftVendor.name,
      category: els.uploadCategorySelect.value,
      createdAt: "当前草稿",
      status: "draft",
      score: draftScore,
    },
    ...savedRows,
  ];
}

function hasSingleDraft() {
  return Boolean(
    uploadState.gtImage ||
      uploadState.predImage ||
      uploadState.gtBoxes.length ||
      uploadState.predBoxes.length ||
      uploadState.lastResults.length,
  );
}

function renderTaskList() {
  const query = (els.taskSearchInput?.value || "").trim().toLowerCase();
  const status = els.taskStatusFilter?.value || "all";
  const rows = getTaskRows().filter((row) => {
    const haystack = [row.name, row.scenarioName, row.camera, row.vendorName, row.category].join(" ").toLowerCase();
    const queryMatch = !query || haystack.includes(query);
    const statusMatch = status === "all" || row.status === status;
    return queryMatch && statusMatch;
  });

  els.taskListCount.textContent = `当前筛选结果 ${rows.length} 条`;
  els.taskListBody.innerHTML = rows.length
    ? rows
        .map(
          (row) => `
            <tr>
              <td><strong>${row.name}</strong></td>
              <td>${row.scenarioName}</td>
              <td>${row.camera}</td>
              <td>${row.vendorName}</td>
              <td>${row.createdAt}</td>
              <td><span class="status-pill ${row.status}">${row.status === "completed" ? "已完成" : "草稿"}</span></td>
              <td>${row.pairCount}</td>
              <td>${row.score ? percent(row.score.f1) : "-"}</td>
              <td>${row.score ? `${row.score.tp}/${row.score.fp}/${row.score.fn}` : "-"}</td>
              <td>
                <div class="row-actions">
                  <button class="text-btn" type="button" data-action="open" data-task-id="${row.id}">查看</button>
                  ${
                    row.status === "completed"
                      ? `<button class="text-btn danger" type="button" data-action="delete" data-task-id="${row.id}">删除</button>`
                      : ""
                  }
                </div>
              </td>
            </tr>
          `,
        )
        .join("")
    : `<tr><td colspan="10">暂无评测任务，点击“新建评测任务”开始上传图片集</td></tr>`;
}

function getTaskRows() {
  const savedRows = batchState.savedRecords.map((record) => {
    const vendor = vendorById(record.vendorId);
    const scenario = scenarioById(record.scenarioId);
    return {
      id: record.id,
      name: record.name,
      scenarioName: scenario.name,
      camera: record.camera,
      vendorName: vendor.name,
      category: record.category,
      createdAt: record.createdAt,
      status: "completed",
      pairCount: record.pairCount,
      score: record.score,
    };
  });

  if (!batchState.pairs.length && !batchState.gtImages.length && !batchState.predImages.length) {
    return savedRows;
  }

  const draftScore = aggregateBatchScore();
  const draftScenario = scenarioById(els.batchScenarioSelect.value);
  const draftVendor = vendorById(els.batchVendorSelect.value);
  return [
    {
      id: "draft",
      name: els.batchRecordName.value.trim() || "未命名批量评测",
      scenarioName: draftScenario.name,
      camera: els.batchCameraInput.value.trim() || "未填写点位",
      vendorName: draftVendor.name,
      category: els.batchCategorySelect.value,
      createdAt: "当前草稿",
      status: "draft",
      pairCount: batchState.pairs.length,
      score: draftScore,
    },
    ...savedRows,
  ];
}

function newBatchTask() {
  clearBatchUpload();
  els.batchRecordName.value = "车身广告-公交车-批量评测";
  els.batchCameraInput.value = "";
  els.taskDetailTitle.textContent = "新建批量图片集评估";
  showTaskDetail("batch");
}

function newSingleTask() {
  clearSingleUploadTask();
  els.uploadCaseName.value = `上传样本-${uploadState.savedCases.length + 1}`;
  els.taskDetailTitle.textContent = "新建单组图片调试";
  showTaskDetail("single");
  renderUpload();
}

function clearSingleUploadTask() {
  uploadState.mode = "gt";
  uploadState.gtImage = null;
  uploadState.predImage = null;
  uploadState.gtBoxes = [];
  uploadState.predBoxes = [];
  uploadState.lastResults = [];
  uploadState.referenceMode = "target";
  uploadState.isDrawing = false;
  uploadState.startPoint = null;
  uploadState.draftBox = null;
  els.gtImageInput.value = "";
  els.predImageInput.value = "";
  els.gtUploadPlate.value = "";
  els.predUploadPlate.value = "";
  els.uploadReferenceMode.value = "target";
  setUploadMode("gt");
}

function showTaskDetail(tab = "batch") {
  const activeTab = tab === "single" ? "single" : "batch";
  state.uploadMode = activeTab;
  els.singleTaskListPage.classList.add("hidden");
  els.taskListPage.classList.add("hidden");
  els.taskDetailPanel.classList.remove("hidden");
  setTaskDetailTab(activeTab);
}

function hideTaskDetail() {
  els.taskDetailPanel.classList.add("hidden");
  syncUploadPages();
  renderSingleTaskList();
  renderTaskList();
}

function syncUploadPages() {
  const detailOpen = !els.taskDetailPanel.classList.contains("hidden");
  els.singleTaskListPage.classList.toggle("hidden", detailOpen || state.uploadMode !== "single");
  els.taskListPage.classList.toggle("hidden", detailOpen || state.uploadMode !== "batch");
}

function setTaskDetailTab(tab) {
  const activeTab = tab === "single" ? "single" : "batch";
  document.querySelectorAll(".detail-tab").forEach((button) => {
    button.classList.toggle("active", button.dataset.detailTab === activeTab);
  });
  els.singleImageTab.classList.toggle("active", activeTab === "single");
  els.batchSetTab.classList.toggle("active", activeTab === "batch");
  if (activeTab === "single") {
    renderUploadCanvas();
  }
}

function handleTaskListClick(event) {
  const button = event.target.closest("button[data-action]");
  if (!button) return;
  const action = button.dataset.action;
  const taskId = button.dataset.taskId;
  if (action === "open") {
    openTask(taskId);
  }
  if (action === "delete") {
    batchState.savedRecords = batchState.savedRecords.filter((record) => record.id !== taskId);
    renderTaskList();
    renderSavedBatchRecords();
  }
}

function handleSingleTaskListClick(event) {
  const button = event.target.closest("button[data-action]");
  if (!button) return;
  const action = button.dataset.action;
  const taskId = button.dataset.taskId;
  if (action === "open") {
    openSingleTask(taskId);
  }
  if (action === "delete") {
    uploadState.savedCases = uploadState.savedCases.filter((record) => record.id !== taskId);
    renderSingleTaskList();
    renderSavedUploadCases();
  }
}

function openSingleTask(taskId) {
  if (taskId === "single-draft") {
    els.taskDetailTitle.textContent = "草稿单组图片调试";
    showTaskDetail("single");
    renderUpload();
    return;
  }
  const record = uploadState.savedCases.find((item) => item.id === taskId);
  if (!record) return;
  uploadState.gtImage = record.gtImage || null;
  uploadState.predImage = record.predImage || null;
  uploadState.gtBoxes = (record.gtBoxes || []).map((box) => ({ ...box }));
  uploadState.predBoxes = (record.predBoxes || []).map((box) => ({ ...box }));
  uploadState.lastResults = (record.results || []).map((result) => ({ ...result }));
  uploadState.referenceMode = record.referenceMode || "target";
  els.uploadCaseName.value = record.name;
  els.uploadVendorSelect.value = record.vendorId;
  els.uploadScenarioSelect.value = record.scenarioId;
  els.uploadCategorySelect.value = record.category;
  els.uploadReferenceMode.value = uploadState.referenceMode;
  els.taskDetailTitle.textContent = record.name;
  showTaskDetail("single");
  renderUpload();
}

function openTask(taskId) {
  if (taskId === "draft") {
    els.taskDetailTitle.textContent = "草稿评测任务";
    showTaskDetail("batch");
    return;
  }
  const record = batchState.savedRecords.find((item) => item.id === taskId);
  if (!record) return;
  els.batchRecordName.value = record.name;
  els.batchScenarioSelect.value = record.scenarioId;
  els.batchCameraInput.value = record.camera;
  els.batchVendorSelect.value = record.vendorId;
  els.batchCategorySelect.value = record.category;
  els.batchReferenceMode.value = record.referenceMode;
  batchState.pairs = record.pairs.map((pair) => ({ ...pair }));
  batchState.gtImages = batchState.pairs.map((pair) => pair.gtImage).filter(Boolean);
  batchState.predImages = batchState.pairs.map((pair) => pair.predImage).filter(Boolean);
  els.taskDetailTitle.textContent = record.name;
  showTaskDetail("batch");
  renderBatchPairs();
}

async function handleBatchFiles(kind, fileList) {
  const files = [...fileList];
  const images = await Promise.all(files.map(loadBatchImage));
  if (kind === "gt") {
    batchState.gtImages = images;
  } else {
    batchState.predImages = images;
  }
  buildBatchPairs();
  scoreBatchPairs();
}

async function loadBatchImage(file) {
  const imageData = await loadImage(file);
  const timeKey = await readBatchTimeKey(imageData, file.name);
  return {
    ...imageData,
    timeKey: timeKey || file.name.replace(/\.[^.]+$/, ""),
    rawTimeKey: timeKey,
  };
}

async function readBatchTimeKey(imageData, fileName) {
  const ocrKey = await ocrTopRightTime(imageData);
  return ocrKey || extractTimeKey(fileName);
}

async function ocrTopRightTime(imageData) {
  try {
    const crop = cropTopRightTimestamp(imageData);
    const response = await fetch("/api/ocr-time", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ image: crop }),
    });
    if (!response.ok) return "";
    const data = await response.json();
    return data.timeKey || "";
  } catch {
    return "";
  }
}

function cropTopRightTimestamp(imageData) {
  const canvas = document.createElement("canvas");
  const sx = Math.floor(imageData.width * 0.52);
  const sy = 0;
  const sw = Math.floor(imageData.width * 0.46);
  const sh = Math.floor(imageData.height * 0.18);
  canvas.width = sw;
  canvas.height = sh;
  const ctx = canvas.getContext("2d");
  ctx.drawImage(imageData.image, sx, sy, sw, sh, 0, 0, sw, sh);
  return canvas.toDataURL("image/png");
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

function createBatchPair(gtImage, predImage, index) {
  return {
    id: `PAIR-${Date.now()}-${index}`,
    timeKey: gtImage?.timeKey || predImage?.timeKey || `第${index + 1}组`,
    gtImage,
    predImage,
    results: [],
    score: scoreResults([]),
    iou: null,
    autoType: "待计算",
    reason: "待计算",
    review: "AUTO",
  };
}

function compareBatchImages(a, b) {
  return a.timeKey.localeCompare(b.timeKey, "zh-CN", { numeric: true }) || a.fileName.localeCompare(b.fileName);
}

function extractTimeKey(fileName) {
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

function scoreBatchPairs() {
  batchState.pairs = batchState.pairs.map((pair) => evaluateBatchPair(pair));
  renderBatchPairs();
}

function evaluateBatchPair(pair) {
  const category = els.batchCategorySelect.value;
  const referenceMode = els.batchReferenceMode.value;
  const gtImage = pair.gtImage;
  const predImage = pair.predImage;

  if (!gtImage && !predImage) {
    return { ...pair, results: [], score: scoreResults([]), iou: null, autoType: "待计算", reason: "无图片" };
  }
  if (!gtImage) {
    const result = {
      type: "FP",
      category,
      iou: null,
      plate: "",
      reason: "厂商有告警图片，但未匹配到同时间标准答案",
    };
    return finishBatchPair(pair, [result], null);
  }
  if (!predImage) {
    const result = {
      type: "FN",
      category,
      iou: null,
      plate: "",
      reason: "标准答案存在，但未匹配到同时间厂商告警图片",
    };
    return finishBatchPair(pair, [result], null);
  }

  const gtBoxes = detectImageBoxes(gtImage, "gt").map((box) => ({ ...box, category }));
  const predBoxes = detectImageBoxes(predImage, "pred").map((box) => ({ ...box, category }));

  if (!gtBoxes.length && !predBoxes.length) {
    return finishBatchPair(pair, [], null, "两张图片均未识别到红色标识框");
  }
  if (!gtBoxes.length) {
    return finishBatchPair(
      pair,
      predBoxes.map((box) => ({
        type: "FP",
        category,
        iou: null,
        predBbox: box.bbox,
        reason: "厂商图片有红框，标准答案图片未识别到红框",
      })),
      null,
    );
  }
  if (!predBoxes.length) {
    return finishBatchPair(
      pair,
      gtBoxes.map((box) => ({
        type: "FN",
        category,
        iou: null,
        gtBbox: box.bbox,
        reason: "标准答案图片有红框，厂商图片未识别到红框",
      })),
      null,
    );
  }

  const predItems = predBoxes.map((box) => ({
    ...box,
    originalBbox: box.bbox,
    bbox: projectBox(box.bbox, predImage, gtImage),
  }));
  const results = evaluateAnnotationItems(gtBoxes, predItems, {
    iouFn: (gtItem, predItem) =>
      pairIouByMode(gtItem.bbox, predItem.originalBbox || predItem.bbox, gtImage, predImage, referenceMode),
    imageIouFn: (gtItem, predItem) => iou(gtItem.bbox, predItem.bbox),
  });
  const bestIou = Math.max(
    ...gtBoxes.flatMap((gtBox) =>
      predBoxes.map((predBox) => pairIouByMode(gtBox.bbox, predBox.bbox, gtImage, predImage, referenceMode)),
    ),
  );
  return finishBatchPair(pair, results, bestIou);
}

function finishBatchPair(pair, results, bestIou, forcedReason = "") {
  const score = scoreResults(results);
  const counts = countResults(results);
  const autoType = formatCounts(counts);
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

function renderBatchPairs() {
  const summary = aggregateBatchScore();
  els.batchScoreSummary.textContent = batchState.pairs.length
    ? `${batchState.pairs.length} 组 / F1 ${percent(summary.f1)} / TP ${summary.tp} FP ${summary.fp} FN ${summary.fn}`
    : "未上传";
  els.batchPairsBody.innerHTML = batchState.pairs.length
    ? batchState.pairs
        .map(
          (pair) => `
            <tr>
              <td>
                <input class="time-key-input" data-pair-id="${pair.id}" value="${escapeAttr(pair.timeKey)}" />
              </td>
              <td>${pair.gtImage?.fileName || "-"}</td>
              <td>${pair.predImage?.fileName || "-"}</td>
              <td>${pair.iou === null ? "-" : pair.iou.toFixed(3)}</td>
              <td class="${pairClass(pair)}">${pair.autoType}</td>
              <td>
                <select class="review-select" data-pair-id="${pair.id}">
                  <option value="AUTO" ${pair.review === "AUTO" ? "selected" : ""}>自动</option>
                  <option value="TP" ${pair.review === "TP" ? "selected" : ""}>TP</option>
                  <option value="FP" ${pair.review === "FP" ? "selected" : ""}>FP</option>
                  <option value="FN" ${pair.review === "FN" ? "selected" : ""}>FN</option>
                </select>
              </td>
              <td>${pair.reason}</td>
            </tr>
          `,
        )
        .join("")
    : `<tr><td colspan="7">上传标准答案图片集和厂商告警图片集后开始批量评测</td></tr>`;
}

function handleBatchPairChange(event) {
  if (!event.target.classList.contains("review-select")) return;
  const pair = batchState.pairs.find((item) => item.id === event.target.dataset.pairId);
  if (!pair) return;
  pair.review = event.target.value;
  renderBatchPairs();
}

function handleBatchPairInput(event) {
  if (!event.target.classList.contains("time-key-input")) return;
  const pair = batchState.pairs.find((item) => item.id === event.target.dataset.pairId);
  if (!pair) return;
  pair.timeKey = event.target.value;
}

function scoreAndSaveBatchRecord() {
  scoreBatchPairs();
  if (!batchState.pairs.length) return;
  const score = aggregateBatchScore();
  batchState.savedRecords.push({
    id: `BATCH-${batchState.savedRecords.length + 1}`,
    name: els.batchRecordName.value.trim() || `批量记录-${batchState.savedRecords.length + 1}`,
    scenarioId: els.batchScenarioSelect.value,
    camera: els.batchCameraInput.value.trim() || "未填写点位",
    vendorId: els.batchVendorSelect.value,
    category: els.batchCategorySelect.value,
    referenceMode: els.batchReferenceMode.value,
    pairCount: batchState.pairs.length,
    score,
    createdAt: formatDateTime(new Date()),
    pairs: batchState.pairs.map((pair) => ({ ...pair })),
  });
  hideTaskDetail();
  clearBatchUpload();
  renderSavedBatchRecords();
  renderTaskList();
}

function clearBatchUpload() {
  batchState.gtImages = [];
  batchState.predImages = [];
  batchState.pairs = [];
  els.batchGtInput.value = "";
  els.batchPredInput.value = "";
  renderBatchPairs();
  renderTaskList();
}

function renderSavedBatchRecords() {
  els.savedBatchSummary.textContent = `${batchState.savedRecords.length} 条记录`;
  els.savedBatchBody.innerHTML = batchState.savedRecords.length
    ? batchState.savedRecords
        .map((record) => {
          const vendor = vendorById(record.vendorId);
          const scenario = scenarioById(record.scenarioId);
          return `
            <tr>
              <td><strong>${record.name}</strong></td>
              <td>${scenario.name}</td>
              <td>${record.camera}</td>
              <td>${vendor.name}</td>
              <td>${record.pairCount}</td>
              <td>${percent(record.score.f1)}</td>
              <td class="ok">${record.score.tp}</td>
              <td class="bad">${record.score.fp}</td>
              <td class="warn">${record.score.fn}</td>
            </tr>
          `;
        })
        .join("")
    : `<tr><td colspan="9">暂无保存的批量记录</td></tr>`;
}

function aggregateBatchScore() {
  const counts = batchState.pairs.reduce(
    (acc, pair) => {
      const pairCounts = effectivePairCounts(pair);
      acc.TP += pairCounts.TP;
      acc.FP += pairCounts.FP;
      acc.FN += pairCounts.FN;
      return acc;
    },
    { TP: 0, FP: 0, FN: 0 },
  );
  return scoreFromCounts(counts);
}

function effectivePairCounts(pair) {
  if (pair.review && pair.review !== "AUTO") {
    return { TP: pair.review === "TP" ? 1 : 0, FP: pair.review === "FP" ? 1 : 0, FN: pair.review === "FN" ? 1 : 0 };
  }
  return countResults(pair.results || []);
}

function scoreFromCounts(counts) {
  const precision = counts.TP + counts.FP === 0 ? 0 : counts.TP / (counts.TP + counts.FP);
  const recall = counts.TP + counts.FN === 0 ? 0 : counts.TP / (counts.TP + counts.FN);
  const f1 = precision + recall === 0 ? 0 : (2 * precision * recall) / (precision + recall);
  return { tp: counts.TP, fp: counts.FP, fn: counts.FN, precision, recall, f1 };
}

function formatCounts(counts) {
  if (counts.TP === 1 && counts.FP === 0 && counts.FN === 0) return "TP";
  if (counts.TP === 0 && counts.FP === 1 && counts.FN === 0) return "FP";
  if (counts.TP === 0 && counts.FP === 0 && counts.FN === 1) return "FN";
  return `TP ${counts.TP} / FP ${counts.FP} / FN ${counts.FN}`;
}

function formatDateTime(date) {
  const pad = (value) => String(value).padStart(2, "0");
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())} ${pad(date.getHours())}:${pad(
    date.getMinutes(),
  )}:${pad(date.getSeconds())}`;
}

function pairClass(pair) {
  const counts = effectivePairCounts(pair);
  if (counts.TP > 0 && counts.FP === 0 && counts.FN === 0) return "ok";
  if (counts.FN > 0) return "warn";
  if (counts.FP > 0) return "bad";
  return "";
}

function pairIouByMode(gtBbox, predBbox, gtImage, predImage, mode) {
  if (mode === "image") {
    return iou(gtBbox, projectBox(predBbox, predImage, gtImage));
  }
  return targetReferenceIou(gtBbox, predBbox, gtImage, predImage);
}

function escapeAttr(value) {
  return String(value || "")
    .replace(/&/g, "&amp;")
    .replace(/"/g, "&quot;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function renderUploadStatus(score = null) {
  const active = activeUploadImage();
  const gtCount = uploadState.gtBoxes.length;
  const predCount = uploadState.predBoxes.length;
  els.uploadCaseTitle.textContent = els.uploadCaseName.value.trim() || "上传样本";
  els.uploadImageMeta.textContent = active
    ? `${uploadState.mode === "gt" ? "标准答案" : "厂商告警"} · ${active.fileName} · ${active.width}×${active.height}`
    : "未上传图片";
  if (score) {
    els.uploadStatusBadge.textContent = `TP ${score.tp} / FP ${score.fp} / FN ${score.fn}`;
  } else {
    els.uploadStatusBadge.textContent = `GT ${gtCount} / 厂商 ${predCount}`;
  }
}

function renderUploadCanvas() {
  const canvas = els.uploadCanvas;
  const ctx = canvas.getContext("2d");
  const active = activeUploadImage();
  if (active) {
    canvas.width = active.width;
    canvas.height = active.height;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.drawImage(active.image, 0, 0, canvas.width, canvas.height);
  } else {
    canvas.width = 960;
    canvas.height = 540;
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = "#e3e9e5";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = "#65716d";
    ctx.font = "22px sans-serif";
    ctx.fillText("上传图片后自动识别红框", 340, 270);
  }

  drawUploadAnnotations(ctx, canvas);

  if (uploadState.draftBox) {
    drawBox(ctx, uploadState.draftBox, uploadState.mode === "gt" ? "#35845d" : "#b94a48", "当前框", true);
  }
}

function drawUploadAnnotations(ctx, canvas) {
  const gtImage = uploadState.gtImage || uploadState.predImage;
  const predImage = uploadState.predImage || uploadState.gtImage;
  const active = activeUploadImage();
  if (!active || !gtImage || !predImage) return;

  uploadState.gtBoxes.forEach((box, index) => {
    const bbox = projectBox(box.bbox, gtImage, active);
    drawBox(ctx, bbox, "#35845d", `GT ${index + 1}`, true);
  });

  uploadState.predBoxes.forEach((box, index) => {
    const bbox = projectBox(box.bbox, predImage, active);
    drawBox(ctx, bbox, "#b94a48", `厂商 ${index + 1}`, false);
  });
}

function activeUploadImage() {
  if (uploadState.mode === "gt") {
    return uploadState.gtImage || uploadState.predImage;
  }
  return uploadState.predImage || uploadState.gtImage;
}

function uploadCanvasPoint(event) {
  const canvas = els.uploadCanvas;
  const rect = canvas.getBoundingClientRect();
  return {
    x: clamp(((event.clientX - rect.left) / rect.width) * canvas.width, 0, canvas.width),
    y: clamp(((event.clientY - rect.top) / rect.height) * canvas.height, 0, canvas.height),
  };
}

function normalizeDraftBox(start, end) {
  const x = Math.min(start.x, end.x);
  const y = Math.min(start.y, end.y);
  const width = Math.abs(end.x - start.x);
  const height = Math.abs(end.y - start.y);
  return [roundCoord(x), roundCoord(y), roundCoord(width), roundCoord(height)];
}

function projectBox(bbox, fromImage, toImage) {
  if (!fromImage || !toImage) return bbox;
  const scaleX = toImage.width / fromImage.width;
  const scaleY = toImage.height / fromImage.height;
  return [
    roundCoord(bbox[0] * scaleX),
    roundCoord(bbox[1] * scaleY),
    roundCoord(bbox[2] * scaleX),
    roundCoord(bbox[3] * scaleY),
  ];
}

function evaluateVendor(vendorId, options = {}) {
  const scenarioId = options.scenarioId || "all";
  const scopedFrames = frames.filter((frame) => {
    if (!frame.scored) return false;
    return scenarioId === "all" || frame.scenarioId === scenarioId;
  });

  const results = [];

  scopedFrames.forEach((frame) => {
    const gtItems = gtAnnotations.filter((item) => item.frameId === frame.id);
    const predItems = predictions.filter((item) => item.vendorId === vendorId && item.frameId === frame.id);
    const candidates = [];

    gtItems.forEach((gtItem) => {
      predItems.forEach((predItem) => {
        const overlap = iou(gtItem.bbox, predItem.bbox);
        if (
          gtItem.category === predItem.category &&
          overlap >= state.iouThreshold &&
          plateMatches(gtItem, predItem)
        ) {
          candidates.push({ gtItem, predItem, overlap });
        }
      });
    });

    candidates.sort((a, b) => b.overlap - a.overlap);

    const matchedGt = new Set();
    const matchedPred = new Set();

    candidates.forEach((candidate) => {
      if (matchedGt.has(candidate.gtItem.id) || matchedPred.has(candidate.predItem.id)) return;
      matchedGt.add(candidate.gtItem.id);
      matchedPred.add(candidate.predItem.id);
      results.push({
        type: "TP",
        frameId: frame.id,
        category: candidate.gtItem.category,
        bbox: candidate.predItem.bbox,
        gtBbox: candidate.gtItem.bbox,
        predBbox: candidate.predItem.bbox,
        iou: candidate.overlap,
        plate: candidate.predItem.plate || candidate.gtItem.plate,
        reason: "同类别、IoU达标、字段一致",
      });
    });

    predItems.forEach((predItem) => {
      if (matchedPred.has(predItem.id)) return;
      const nearest = nearestGt(predItem, gtItems);
      results.push({
        type: "FP",
        frameId: frame.id,
        category: predItem.category,
        bbox: predItem.bbox,
        predBbox: predItem.bbox,
        gtBbox: nearest.item ? nearest.item.bbox : null,
        iou: nearest.iou,
        plate: predItem.plate,
        reason: fpReason(predItem, nearest, matchedGt),
      });
    });

    gtItems.forEach((gtItem) => {
      if (matchedGt.has(gtItem.id)) return;
      const nearest = nearestPrediction(gtItem, predItems);
      results.push({
        type: "FN",
        frameId: frame.id,
        category: gtItem.category,
        bbox: gtItem.bbox,
        gtBbox: gtItem.bbox,
        predBbox: nearest.item ? nearest.item.bbox : null,
        iou: nearest.iou,
        plate: gtItem.plate,
        reason: fnReason(gtItem, nearest),
      });
    });
  });

  return { vendorId, results, score: scoreResults(results) };
}

function scoreResults(results) {
  const counts = countResults(results);
  const precision = counts.TP + counts.FP === 0 ? 0 : counts.TP / (counts.TP + counts.FP);
  const recall = counts.TP + counts.FN === 0 ? 0 : counts.TP / (counts.TP + counts.FN);
  const f1 = precision + recall === 0 ? 0 : (2 * precision * recall) / (precision + recall);
  return {
    tp: counts.TP,
    fp: counts.FP,
    fn: counts.FN,
    precision,
    recall,
    f1,
  };
}

function countResults(results) {
  return results.reduce(
    (acc, item) => {
      acc[item.type] += 1;
      return acc;
    },
    { TP: 0, FP: 0, FN: 0 },
  );
}

function getRanking() {
  return vendors
    .map((vendor) => ({
      vendor,
      score: evaluateVendor(vendor.id).score,
    }))
    .sort((a, b) => {
      if (b.score.f1 !== a.score.f1) return b.score.f1 - a.score.f1;
      if (b.score.recall !== a.score.recall) return b.score.recall - a.score.recall;
      return b.score.precision - a.score.precision;
    });
}

function getFrameSummaries(results) {
  const map = new Map();
  results.forEach((item) => {
    const frame = frameById(item.frameId);
    if (!map.has(item.frameId)) {
      map.set(item.frameId, {
        frame,
        counts: { TP: 0, FP: 0, FN: 0 },
      });
    }
    map.get(item.frameId).counts[item.type] += 1;
  });
  return [...map.values()].sort((a, b) => a.frame.id.localeCompare(b.frame.id));
}

function iou(a, b) {
  const ax2 = a[0] + a[2];
  const ay2 = a[1] + a[3];
  const bx2 = b[0] + b[2];
  const by2 = b[1] + b[3];
  const x1 = Math.max(a[0], b[0]);
  const y1 = Math.max(a[1], b[1]);
  const x2 = Math.min(ax2, bx2);
  const y2 = Math.min(ay2, by2);
  const width = Math.max(0, x2 - x1);
  const height = Math.max(0, y2 - y1);
  const intersection = width * height;
  const union = a[2] * a[3] + b[2] * b[3] - intersection;
  return union <= 0 ? 0 : intersection / union;
}

function plateMatches(gtItem, predItem) {
  if (!state.strictPlate || !gtItem.plateRequired) return true;
  return normalizePlate(gtItem.plate) === normalizePlate(predItem.plate);
}

function normalizePlate(value) {
  return String(value || "")
    .replace(/\s+/g, "")
    .toUpperCase();
}

function nearestGt(predItem, gtItems) {
  return nearestByBox(predItem.bbox, gtItems);
}

function nearestPrediction(gtItem, predItems) {
  return nearestByBox(gtItem.bbox, predItems);
}

function nearestByBox(bbox, items) {
  if (!items.length) return { item: null, iou: null };
  return items
    .map((item) => ({ item, iou: iou(bbox, item.bbox) }))
    .sort((a, b) => b.iou - a.iou)[0];
}

function fpReason(predItem, nearest, matchedGt) {
  if (!nearest.item) return "画面内无对应违规行为";
  if (
    nearest.item.category === predItem.category &&
    nearest.iou >= state.iouThreshold &&
    plateMatches(nearest.item, predItem) &&
    matchedGt.has(nearest.item.id)
  ) {
    if (nearest.imageIou !== null && nearest.imageIou < 0.05) {
      return "非违规目标误报（多标FP）";
    }
    return "同一违规目标重复标注";
  }
  if (nearest.item.category !== predItem.category && nearest.iou >= state.iouThreshold) {
    return "位置接近但违规类别不一致";
  }
  if (
    nearest.item.category === predItem.category &&
    nearest.iou >= state.iouThreshold &&
    !plateMatches(nearest.item, predItem)
  ) {
    return "车牌号不一致";
  }
  if (nearest.iou !== null && nearest.iou < state.iouThreshold) {
    return "IoU未达阈值，视为错误标注";
  }
  return "未成为最佳匹配框";
}

function fnReason(gtItem, nearest) {
  if (!nearest.item) return "厂商未告警";
  if (nearest.item.category !== gtItem.category && nearest.iou >= state.iouThreshold) {
    return "被错误违规类别覆盖";
  }
  if (nearest.item.category === gtItem.category && nearest.iou < state.iouThreshold) {
    return "同类别框IoU未达阈值";
  }
  if (
    nearest.item.category === gtItem.category &&
    nearest.iou >= state.iouThreshold &&
    !plateMatches(gtItem, nearest.item)
  ) {
    return "车牌号不一致，未形成有效TP";
  }
  return "未被合格框匹配";
}

function drawFrame(frame, results) {
  const canvas = els.evidenceCanvas;
  const ctx = canvas.getContext("2d");
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  drawScene(ctx, frame);

  results.forEach((item) => {
    if (item.type === "TP") {
      drawBox(ctx, item.gtBbox, "#35845d", `GT ${shortLabel(item.category)}`, true);
      drawBox(ctx, item.predBbox, "#376da3", `TP ${item.iou.toFixed(2)}`, false);
    }
    if (item.type === "FP") {
      drawBox(ctx, item.predBbox, "#b94a48", `FP ${shortLabel(item.category)}`, false);
    }
    if (item.type === "FN") {
      drawBox(ctx, item.gtBbox, "#b66f14", `FN ${shortLabel(item.category)}`, true);
    }
  });
}

function drawScene(ctx, frame) {
  drawBase(ctx);
  if (frame.scene === "drying") drawDrying(ctx);
  if (frame.scene === "emptyStreet") drawEmptyStreet(ctx);
  if (frame.scene === "business") drawBusiness(ctx);
  if (frame.scene === "truck") drawTruck(ctx);
  if (frame.scene === "adCar") drawAdCar(ctx);
  if (frame.scene === "delivery") drawDelivery(ctx);
  if (frame.scene === "emptyRoad") drawEmptyRoad(ctx);

  ctx.fillStyle = "rgba(23, 33, 31, 0.74)";
  ctx.fillRect(18, 18, 222, 34);
  ctx.fillStyle = "#ffffff";
  ctx.font = "16px sans-serif";
  ctx.fillText(`${frame.camera}  ${frame.id}`, 30, 40);
}

function drawBase(ctx) {
  ctx.fillStyle = "#dce7ea";
  ctx.fillRect(0, 0, 960, 220);
  ctx.fillStyle = "#cfd8d2";
  ctx.fillRect(0, 180, 960, 140);
  ctx.fillStyle = "#646c69";
  ctx.fillRect(0, 320, 960, 220);
  ctx.fillStyle = "#e7d76d";
  for (let x = 20; x < 960; x += 150) {
    ctx.fillRect(x, 424, 90, 6);
  }
}

function drawDrying(ctx) {
  drawStorefront(ctx, 80, 80, 430, 230, "#d5c7ae");
  ctx.strokeStyle = "#4d5653";
  ctx.lineWidth = 4;
  ctx.beginPath();
  ctx.moveTo(290, 130);
  ctx.lineTo(510, 130);
  ctx.stroke();
  ["#d94f4f", "#f1e9ce", "#376da3", "#58a56d"].forEach((color, index) => {
    ctx.fillStyle = color;
    ctx.fillRect(310 + index * 42, 136, 28, 54 + (index % 2) * 12);
  });
}

function drawEmptyStreet(ctx) {
  drawStorefront(ctx, 120, 86, 380, 224, "#cfbea1");
  ctx.fillStyle = "#60706a";
  ctx.fillRect(620, 230, 70, 90);
  ctx.fillStyle = "#9da7a1";
  ctx.fillRect(632, 248, 46, 56);
}

function drawBusiness(ctx) {
  drawStorefront(ctx, 80, 84, 680, 230, "#d1b48b");
  ctx.fillStyle = "#b94a48";
  ctx.beginPath();
  ctx.moveTo(132, 270);
  ctx.lineTo(382, 270);
  ctx.lineTo(342, 208);
  ctx.lineTo(172, 208);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = "#efe3bb";
  ctx.fillRect(150, 306, 220, 92);
  ctx.fillStyle = "#4b6f61";
  ctx.fillRect(188, 292, 48, 42);
  ctx.fillRect(260, 294, 56, 38);
  ctx.fillStyle = "#dca957";
  ctx.fillRect(610, 300, 150, 80);
  ctx.fillStyle = "#43708d";
  ctx.fillRect(628, 278, 42, 48);
}

function drawTruck(ctx) {
  ctx.fillStyle = "#b98742";
  ctx.fillRect(205, 228, 455, 160);
  ctx.fillStyle = "#345b67";
  ctx.fillRect(575, 190, 120, 198);
  ctx.fillStyle = "#2f3534";
  ctx.fillRect(235, 250, 300, 58);
  ctx.fillStyle = "#8a643a";
  ctx.fillRect(220, 314, 420, 58);
  ctx.fillStyle = "#1d1d1b";
  [260, 560, 650].forEach((x) => {
    ctx.beginPath();
    ctx.arc(x, 390, 34, 0, Math.PI * 2);
    ctx.fill();
  });
  ctx.fillStyle = "#f4f6f3";
  ctx.fillRect(590, 350, 78, 20);
  ctx.fillStyle = "#17211f";
  ctx.font = "14px sans-serif";
  ctx.fillText("京A12345", 595, 365);
}

function drawAdCar(ctx) {
  ctx.fillStyle = "#f0f3f1";
  ctx.fillRect(320, 244, 330, 118);
  ctx.fillStyle = "#376da3";
  ctx.fillRect(356, 260, 210, 70);
  ctx.fillStyle = "#fff";
  ctx.font = "28px sans-serif";
  ctx.fillText("同城速运", 382, 305);
  ctx.fillStyle = "#2c3432";
  ctx.fillRect(366, 222, 190, 42);
  ctx.fillStyle = "#1d1d1b";
  [372, 592].forEach((x) => {
    ctx.beginPath();
    ctx.arc(x, 365, 26, 0, Math.PI * 2);
    ctx.fill();
  });
}

function drawDelivery(ctx) {
  ctx.fillStyle = "#5e6663";
  ctx.fillRect(430, 180, 110, 360);
  ctx.fillStyle = "#e7d76d";
  ctx.fillRect(480, 190, 6, 110);
  ctx.fillRect(480, 420, 6, 110);
  ctx.fillStyle = "#ffffff";
  for (let y = 220; y < 510; y += 52) {
    ctx.fillRect(538, y, 120, 8);
  }
  ctx.fillStyle = "#17211f";
  ctx.fillRect(422, 110, 40, 112);
  ["#b94a48", "#b66f14", "#35845d"].forEach((color, index) => {
    ctx.fillStyle = color;
    ctx.beginPath();
    ctx.arc(442, 132 + index * 34, 12, 0, Math.PI * 2);
    ctx.fill();
  });
  drawRider(ctx, 540, 334, "#e8bb35");
  drawRider(ctx, 725, 325, "#4a8dcb");
}

function drawEmptyRoad(ctx) {
  ctx.fillStyle = "#9aa49f";
  ctx.fillRect(340, 250, 280, 104);
  ctx.fillStyle = "#1d1d1b";
  [386, 570].forEach((x) => {
    ctx.beginPath();
    ctx.arc(x, 358, 24, 0, Math.PI * 2);
    ctx.fill();
  });
}

function drawStorefront(ctx, x, y, w, h, color) {
  ctx.fillStyle = color;
  ctx.fillRect(x, y, w, h);
  ctx.fillStyle = "#7c5140";
  ctx.fillRect(x, y, w, 48);
  ctx.fillStyle = "#e8ece8";
  ctx.fillRect(x + 28, y + 76, 110, 110);
  ctx.fillRect(x + 170, y + 76, 110, 110);
}

function drawRider(ctx, x, y, color) {
  ctx.fillStyle = color;
  ctx.fillRect(x - 25, y - 42, 52, 48);
  ctx.fillStyle = "#17211f";
  ctx.beginPath();
  ctx.arc(x - 12, y + 18, 18, 0, Math.PI * 2);
  ctx.arc(x + 34, y + 18, 18, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = "#17211f";
  ctx.lineWidth = 5;
  ctx.beginPath();
  ctx.moveTo(x - 12, y + 18);
  ctx.lineTo(x + 10, y - 18);
  ctx.lineTo(x + 34, y + 18);
  ctx.stroke();
}

function drawBox(ctx, bbox, color, label, dashed) {
  if (!bbox) return;
  ctx.save();
  ctx.strokeStyle = color;
  ctx.lineWidth = 4;
  ctx.setLineDash(dashed ? [8, 6] : []);
  ctx.strokeRect(bbox[0], bbox[1], bbox[2], bbox[3]);
  ctx.setLineDash([]);
  ctx.fillStyle = color;
  const labelWidth = Math.max(72, Math.min(240, label.length * 13));
  const y = Math.max(4, bbox[1] - 28);
  ctx.fillRect(bbox[0], y, labelWidth, 24);
  ctx.fillStyle = "#fff";
  ctx.font = "14px sans-serif";
  ctx.fillText(label, bbox[0] + 7, y + 17);
  ctx.restore();
}

function metricCard(label, value, note) {
  return `
    <div class="metric-card">
      <span>${label}</span>
      <strong>${value}</strong>
      <small>${note}</small>
    </div>
  `;
}

function pageTitle(view) {
  return {
    overview: "首页",
    review: "TP / FP / FN 复核",
    upload: state.uploadMode === "single" ? "单组图片调试" : "批量图片集评估",
    dataset: "测试数据集",
    rules: "评分规则",
  }[view];
}

function frameById(id) {
  return frames.find((frame) => frame.id === id);
}

function scenarioById(id) {
  return scenarios.find((scenario) => scenario.id === id);
}

function vendorById(id) {
  return vendors.find((vendor) => vendor.id === id);
}

function percent(value) {
  return value.toFixed(2);
}

function average(values) {
  return values.length ? values.reduce((sum, value) => sum + value, 0) / values.length : 0;
}

function clamp(value, min, max) {
  return Math.min(Math.max(value, min), max);
}

function roundCoord(value) {
  return Math.round(value * 10) / 10;
}

function heatColor(value) {
  if (value >= 0.85) return "#dff0e7";
  if (value >= 0.7) return "#e7ead0";
  if (value >= 0.5) return "#f2dfc5";
  return "#f3d8d6";
}

function shortLabel(category) {
  return category.replace("快递即配-", "").replace("车身广告-", "").replace("渣土车-", "");
}

function resultClass(type) {
  if (type === "TP") return "ok";
  if (type === "FP") return "bad";
  return "warn";
}

function exportCsv() {
  const rows = [
    ["排名", "厂商", "F1", "Precision", "Recall", "TP", "FP", "FN"],
    ...getRanking().map((row, index) => [
      index + 1,
      row.vendor.name,
      row.score.f1.toFixed(4),
      row.score.precision.toFixed(4),
      row.score.recall.toFixed(4),
      row.score.tp,
      row.score.fp,
      row.score.fn,
    ]),
  ];
  const csv = rows.map((row) => row.join(",")).join("\n");
  const blob = new Blob([`\ufeff${csv}`], { type: "text/csv;charset=utf-8" });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = "poc-iou-ranking.csv";
  link.click();
  URL.revokeObjectURL(url);
}
