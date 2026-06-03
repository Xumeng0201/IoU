<script setup>
import { onMounted, reactive, ref } from "vue";

defineProps({
  loading: { type: Boolean, default: false },
  error: { type: String, default: "" },
});

const emit = defineEmits(["submit"]);

const REMEMBER_USERNAME_KEY = "iou_remember_username";

const form = reactive({
  username: "",
  password: "",
});

const rememberPassword = ref(false);
const showPassword = ref(false);

onMounted(() => {
  const savedUsername = localStorage.getItem(REMEMBER_USERNAME_KEY);
  if (savedUsername) {
    form.username = savedUsername;
    rememberPassword.value = true;
  }
});

function onSubmit() {
  const username = form.username.trim();
  if (rememberPassword.value && username) {
    localStorage.setItem(REMEMBER_USERNAME_KEY, username);
  } else {
    localStorage.removeItem(REMEMBER_USERNAME_KEY);
  }
  emit("submit", {
    username,
    password: form.password,
  });
}

function onForgotPassword() {
  window.alert("请联系系统管理员重置密码。");
}
</script>

<template>
  <div class="login-page">
    <section class="login-shell">
      <aside class="login-panel login-panel-brand">
        <div class="login-brand-copy">
          <h1>视觉大模型场景验证效果评测平台</h1>
          <p>面向多场景、多厂商的视觉算法效果评测与对比分析，助力精准验证与高效决策。</p>
        </div>
        <div class="login-devices" aria-hidden="true">
          <svg viewBox="12 0 408 132" fill="none" preserveAspectRatio="xMinYMid meet">
            <!-- IoU 框对比 -->
            <rect x="12" y="38" width="168" height="88" rx="12" stroke="currentColor" stroke-width="2.5" />
            <rect x="24" y="50" width="144" height="64" rx="4" fill="currentColor" opacity="0.14" />
            <rect x="38" y="62" width="58" height="42" rx="3" stroke="currentColor" stroke-width="2" fill="currentColor" opacity="0.1" />
            <rect x="72" y="74" width="58" height="42" rx="3" stroke="currentColor" stroke-width="2" stroke-dasharray="5 4" fill="currentColor" opacity="0.06" />
            <rect x="72" y="74" width="24" height="28" rx="2" fill="currentColor" opacity="0.28" />
            <path
              d="M118 66h16M126 58v16"
              stroke="currentColor"
              stroke-width="1.8"
              stroke-linecap="round"
              opacity="0.45"
            />

            <!-- P/R/F1 指标 -->
            <rect x="196" y="22" width="108" height="104" rx="8" stroke="currentColor" stroke-width="2.5" />
            <line x1="208" y1="114" x2="292" y2="114" stroke="currentColor" stroke-width="1.5" opacity="0.35" />
            <rect x="212" y="88" width="16" height="26" rx="2" fill="currentColor" opacity="0.32" />
            <rect x="238" y="74" width="16" height="40" rx="2" fill="currentColor" opacity="0.48" />
            <rect x="264" y="58" width="16" height="56" rx="2" fill="currentColor" opacity="0.68" />
            <polyline
              points="218,98 244,82 270,66"
              stroke="currentColor"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
              opacity="0.55"
            />
            <circle cx="270" cy="66" r="3" fill="currentColor" opacity="0.7" />

            <!-- 厂商对比与判定 -->
            <rect x="322" y="8" width="86" height="116" rx="12" stroke="currentColor" stroke-width="2.5" />
            <rect x="336" y="24" width="58" height="10" rx="3" fill="currentColor" opacity="0.22" />
            <rect x="336" y="44" width="46" height="10" rx="3" fill="currentColor" opacity="0.38" />
            <rect x="336" y="64" width="34" height="10" rx="3" fill="currentColor" opacity="0.54" />
            <circle cx="350" cy="29" r="4.5" fill="currentColor" opacity="0.35" />
            <circle cx="350" cy="49" r="4.5" fill="currentColor" opacity="0.35" />
            <circle cx="350" cy="69" r="4.5" fill="currentColor" opacity="0.35" />
            <path
              d="M334 96l5 5 10-10"
              stroke="currentColor"
              stroke-width="2"
              stroke-linecap="round"
              stroke-linejoin="round"
              opacity="0.75"
            />
            <path
              d="M378 92l8 8M386 92l-8 8"
              stroke="currentColor"
              stroke-width="2"
              stroke-linecap="round"
              opacity="0.45"
            />
            <path d="M348 108h28" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" opacity="0.35" />
          </svg>
        </div>
      </aside>

      <div class="login-panel login-panel-form">
        <form class="login-form" @submit.prevent="onSubmit">
          <div class="login-form-head">
            <h2>欢迎登录</h2>
            <span class="login-form-line" aria-hidden="true"></span>
          </div>

          <label class="login-field">
            <span class="field-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24">
                <path
                  d="M12 12a4.5 4.5 0 1 0 0-9 4.5 4.5 0 0 0 0 9Zm-7 9a7 7 0 0 1 14 0"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="1.8"
                  stroke-linecap="round"
                />
              </svg>
            </span>
            <span class="field-divider" aria-hidden="true"></span>
            <input v-model="form.username" type="text" placeholder="请输入账号" autocomplete="username" />
          </label>

          <label class="login-field">
            <span class="field-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24">
                <rect x="5" y="11" width="14" height="10" rx="2" fill="none" stroke="currentColor" stroke-width="1.8" />
                <path
                  d="M8 11V8a4 4 0 0 1 8 0v3"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="1.8"
                  stroke-linecap="round"
                />
              </svg>
            </span>
            <span class="field-divider" aria-hidden="true"></span>
            <input
              v-model="form.password"
              :type="showPassword ? 'text' : 'password'"
              placeholder="请输入密码"
              autocomplete="current-password"
            />
            <button
              type="button"
              class="field-eye"
              :aria-label="showPassword ? '隐藏密码' : '显示密码'"
              @click="showPassword = !showPassword"
            >
              <svg v-if="showPassword" viewBox="0 0 24 24" aria-hidden="true">
                <path
                  d="M3 3l18 18M10.5 12.5a3 3 0 0 0 4.2 4.2M6.7 6.8A10.8 10.8 0 0 0 12 5c5 0 9.3 4 11 7-1 1.8-3.2 3.6-5.5 4.7"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="1.8"
                  stroke-linecap="round"
                />
              </svg>
              <svg v-else viewBox="0 0 24 24" aria-hidden="true">
                <path
                  d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12Zm10 3a3 3 0 1 0 0-6 3 3 0 0 0 0 6Z"
                  fill="none"
                  stroke="currentColor"
                  stroke-width="1.8"
                />
              </svg>
            </button>
          </label>

          <label class="login-remember">
            <input v-model="rememberPassword" type="checkbox" />
            <span>记住密码</span>
          </label>

          <p v-if="error" class="login-error">{{ error }}</p>

          <button type="submit" class="login-submit" :disabled="loading">
            {{ loading ? "登录中..." : "登录" }}
          </button>

          <button type="button" class="login-forgot" @click="onForgotPassword">忘记密码</button>
        </form>
      </div>
    </section>

    <footer class="login-footer">Copyright © 2026 视觉大模型场景验证效果评测平台</footer>
  </div>
</template>
