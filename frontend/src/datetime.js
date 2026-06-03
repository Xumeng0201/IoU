const BEIJING_TZ = "Asia/Shanghai";

export function parseApiDateTime(value) {
  if (!value) return null;
  const raw = String(value).trim();
  if (!raw) return null;
  if (raw.endsWith("Z") || /[+-]\d{2}:\d{2}$/.test(raw)) {
    return new Date(raw);
  }
  return new Date(`${raw}Z`);
}

export function formatDateTime(value) {
  const date = parseApiDateTime(value);
  if (!date || Number.isNaN(date.getTime())) return "-";
  return date.toLocaleString("zh-CN", {
    timeZone: BEIJING_TZ,
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false,
  });
}

/** 任务默认名称后缀：YYYYMMDDHHmm（北京时间） */
export function formatTaskNameTimestamp(date = new Date()) {
  const parts = Object.fromEntries(
    new Intl.DateTimeFormat("en-GB", {
      timeZone: BEIJING_TZ,
      year: "numeric",
      month: "2-digit",
      day: "2-digit",
      hour: "2-digit",
      minute: "2-digit",
      hour12: false,
    })
      .formatToParts(date)
      .map((part) => [part.type, part.value]),
  );
  return `${parts.year}${parts.month}${parts.day}${parts.hour}${parts.minute}`;
}

const TASK_NAME_PREFIX = {
  single: "单组图片调试任务",
  batch: "批量评测任务",
};

export function defaultTaskName(type) {
  const prefix = TASK_NAME_PREFIX[type] || "任务";
  return `${prefix}-${formatTaskNameTimestamp()}`;
}
