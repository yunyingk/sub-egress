<template>
    <div v-if="visible" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs">
      <div class="bg-white dark:bg-slate-800 rounded-2xl border border-slate-200 dark:border-slate-700 shadow-2xl max-w-xl w-full p-6 space-y-5 max-h-[92vh] flex flex-col">
        <!-- 弹窗标题 -->
        <div class="flex items-center justify-between border-b border-slate-100 dark:border-slate-700 pb-3 shrink-0">
          <div class="flex items-center gap-2.5">
            <div class="w-8 h-8 rounded-lg bg-sky-100 dark:bg-sky-950 text-sky-600 dark:text-sky-400 flex items-center justify-center">
              <i class="fa-solid fa-sliders"></i>
            </div>
            <div>
              <h3 class="font-bold text-base text-slate-900 dark:text-white">订阅偏好与分流规则设置</h3>
              <p class="text-xs text-slate-500 dark:text-slate-400">配置用户级直连域名、双出站端口与自定义规则</p>
            </div>
          </div>
          <button @click="$emit('close')" class="text-slate-400 hover:text-slate-600 dark:hover:text-slate-200">
            <i class="fa-solid fa-xmark text-lg"></i>
          </button>
        </div>

        <!-- 标签页导航 -->
        <div class="flex border-b border-slate-200 dark:border-slate-700 shrink-0">
          <button @click="activeTab = 'rules'" 
                  :class="{'border-sky-500 text-sky-600 dark:text-sky-400 font-bold': activeTab === 'rules', 'border-transparent text-slate-500': activeTab !== 'rules'}"
                  class="pb-2.5 px-4 text-xs border-b-2 transition-all flex items-center gap-1.5 cursor-pointer">
            <i class="fa-solid fa-route"></i>
            <span>直连与分流规则 (用户级)</span>
          </button>
          <button @click="activeTab = 'lookup'" 
                  :class="{'border-sky-500 text-sky-600 dark:text-sky-400 font-bold': activeTab === 'lookup', 'border-transparent text-slate-500': activeTab !== 'lookup'}"
                  class="pb-2.5 px-4 text-xs border-b-2 transition-all flex items-center gap-1.5 cursor-pointer">
            <i class="fa-solid fa-magnifying-glass-location"></i>
            <span>分流清单速查</span>
          </button>
          <button @click="activeTab = 'ports'" 
                  :class="{'border-sky-500 text-sky-600 dark:text-sky-400 font-bold': activeTab === 'ports', 'border-transparent text-slate-500': activeTab !== 'ports'}"
                  class="pb-2.5 px-4 text-xs border-b-2 transition-all flex items-center gap-1.5 cursor-pointer">
            <i class="fa-solid fa-network-wired"></i>
            <span>双端口与订阅参数</span>
          </button>
          <button v-if="false" @click="activeTab = 'security'" 
                  :class="{'border-sky-500 text-sky-600 dark:text-sky-400 font-bold': activeTab === 'security', 'border-transparent text-slate-500': activeTab !== 'security'}"
                  class="pb-2.5 px-4 text-xs border-b-2 transition-all flex items-center gap-1.5">
            <i class="fa-solid fa-key"></i>
            <span>安全令牌</span>
          </button>
        </div>

        <!-- 表单主体 (支持内部滚动) -->
        <div class="flex-1 overflow-y-auto space-y-4 pr-1">

          <!-- TAB 1: 域名直连与分流规则 (用户级核心) -->
          <div v-if="activeTab === 'rules'" class="space-y-4">
            <!-- 1. 强制直连域名清单 -->
            <div class="p-3.5 rounded-xl bg-emerald-50/60 dark:bg-emerald-950/30 border border-emerald-200/80 dark:border-emerald-800/60 space-y-2">
              <div class="flex items-center justify-between">
                <label class="block text-xs font-bold text-emerald-900 dark:text-emerald-200 flex items-center gap-1.5">
                  <i class="fa-solid fa-shield-halved text-emerald-600"></i>
                  <span>强制直连域名清单 (Custom Direct Domains)</span>
                </label>
                <span class="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-100 dark:bg-emerald-900 text-emerald-800 dark:text-emerald-200 font-bold">
                  DIRECT 置顶
                </span>
              </div>
              <p class="text-[11px] text-emerald-800 dark:text-emerald-300/80 leading-relaxed">
                这些域名及其子域名将作为<strong>最高优先级规则</strong>直接走本地直连出站，绝不经过任何代理节点，且自动注入 DNS <span class="font-mono font-bold">fake-ip-filter</span> 避障白名单。
              </p>
              <textarea v-model="editSettings.custom_direct_domains" rows="3" 
                        placeholder="每行一个或逗号分隔，例如:&#10;ying-qing.cn&#10;hosecloud.com&#10;ekuaibao.com"
                        class="w-full px-3 py-2 text-xs font-mono rounded-lg border border-emerald-300 dark:border-emerald-800 bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-200 focus:outline-none focus:ring-1 focus:ring-emerald-500"></textarea>
              <div class="text-[10px] text-emerald-700 dark:text-emerald-400 flex items-center gap-1">
                <i class="fa-solid fa-circle-info"></i>
                <span>默认已包含 <code class="font-bold">ying-qing.cn</code>，确保您的家庭内网穿透与私有云服务永久直连。</span>
              </div>
            </div>

            <!-- 2. 强制普通代理域名清单 -->
            <div>
              <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">
                强制走主代理域名 (Custom Proxy Domains)
              </label>
              <p class="text-[11px] text-slate-500 dark:text-slate-400 mb-2">
                需要强制经由普通「主出站」分流的域名（可用来把系统内置高级域名拉回便宜节点，逗号或换行分隔）。
              </p>
              <input v-model="editSettings.custom_proxy_domains" type="text" placeholder="例如: huggingface.co, docker.io"
                     class="w-full px-3 py-2 text-xs font-mono rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900 text-slate-800 dark:text-slate-200 focus:outline-none focus:ring-1 focus:ring-sky-500">
            </div>

            <!-- 3. 我的精选高级域名清单 -->
            <div class="p-3.5 rounded-xl bg-amber-50/60 dark:bg-amber-950/25 border border-amber-200/80 dark:border-amber-800/60 space-y-2">
              <div class="flex items-center justify-between">
                <label class="block text-xs font-bold text-amber-900 dark:text-amber-200 flex items-center gap-1.5">
                  <i class="fa-solid fa-star text-amber-500"></i>
                  <span>我的精选高级域名 (Custom Premium Domains)</span>
                </label>
                <span class="text-[10px] font-mono px-2 py-0.5 rounded bg-amber-100 dark:bg-amber-900/70 text-amber-800 dark:text-amber-200 font-bold">
                  仅对本人订阅生效
                </span>
              </div>
              <p class="text-[11px] text-amber-800/90 dark:text-amber-300/80 leading-relaxed">
                追加你想额外走自己「精选高级」线路的域名（每行一个或逗号分隔）。留空则沿用系统内置 AI 域名与平台全局配置。
              </p>
              <textarea v-model="editSettings.custom_premium_domains" rows="3"
                        placeholder="例如:&#10;sora.com&#10;manus.im"
                        class="w-full px-3 py-2 text-xs font-mono rounded-lg border border-amber-300 dark:border-amber-800 bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-200 focus:outline-none focus:ring-1 focus:ring-amber-500"></textarea>
            </div>

            <!-- 4. 自定义原生 Clash 分流规则注入 -->
            <div>
              <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">
                原生 Clash 自定义分流规则注入 (Custom Rules Inject)
              </label>
              <p class="text-[11px] text-slate-500 dark:text-slate-400 mb-2">
                直接注入到订阅配置的规则流中（支持 <code>__MAIN_PROXY__</code> 主出站与 <code>__PREMIUM_PROXY__</code> 精选高级占位符），支持注释。
              </p>
              <textarea v-model="editSettings.custom_rules" rows="3" 
                        placeholder="例如:&#10;DOMAIN-KEYWORD,google,__MAIN_PROXY__&#10;DOMAIN-SUFFIX,openai.com,__PREMIUM_PROXY__&#10;IP-CIDR,192.168.100.0/24,DIRECT"
                        class="w-full px-3 py-2 text-xs font-mono rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900 text-slate-800 dark:text-slate-200 focus:outline-none focus:ring-1 focus:ring-sky-500"></textarea>
            </div>
          </div>

          <!-- TAB 2: 当前分流清单速查与域名测试 -->
          <div v-else-if="activeTab === 'lookup'" class="space-y-4">
            <div class="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-700 space-y-2.5">
              <div class="flex items-center justify-between gap-2 flex-wrap">
                <span class="text-xs font-bold text-slate-800 dark:text-slate-200 flex items-center gap-1.5">
                  <i class="fa-solid fa-flask text-sky-500"></i>
                  <span>域名分流速测</span>
                </span>
                <span v-if="overview"
                      :class="overview.has_premium_nodes ? 'bg-amber-50 text-amber-700 border-amber-200 dark:bg-amber-950/60 dark:text-amber-300 dark:border-amber-800' : 'bg-slate-100 text-slate-600 border-slate-200 dark:bg-slate-800 dark:text-slate-300 dark:border-slate-700'"
                      class="px-2 py-0.5 text-[10px] font-medium rounded-full border">
                  {{ overview.has_premium_nodes ? '已接入精选高级节点' : '当前无精选高级节点（将自动回落主出站）' }}
                </span>
              </div>
              <div class="flex items-center gap-2">
                <input v-model="routeQuery" @keyup.enter="runRouteCheck" type="text"
                       placeholder="输入任意域名或网址，如 gemini.google.com / youtube.com"
                       class="flex-1 px-3 py-2 text-xs font-mono rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-200 focus:outline-none focus:ring-1 focus:ring-sky-500">
                <button type="button" @click="runRouteCheck" :disabled="checkingRoute || !routeQuery.trim()"
                        class="px-3.5 py-2 text-xs font-bold rounded-lg bg-sky-600 hover:bg-sky-500 text-white transition cursor-pointer disabled:opacity-50 shrink-0">
                  {{ checkingRoute ? '检测中...' : '测一下' }}
                </button>
              </div>
              <div v-if="routeCheckError" class="text-[11px] text-rose-600 dark:text-rose-400">{{ routeCheckError }}</div>
              <div v-if="routeResult" class="p-3 rounded-lg bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 space-y-1.5 text-xs">
                <div class="flex items-center justify-between gap-2 flex-wrap">
                  <span class="font-mono text-slate-700 dark:text-slate-200 font-semibold">{{ routeResult.normalized }}</span>
                  <span :class="categoryBadgeClass(routeResult.category)" class="px-2 py-0.5 text-[11px] font-bold rounded-md border">
                    {{ routeResult.target_group }}
                  </span>
                </div>
                <div class="text-[11px] text-slate-500 dark:text-slate-400">
                  来源：<strong>{{ routeResult.source }}</strong> · 命中规则：<code class="font-mono text-slate-700 dark:text-slate-300">{{ routeResult.matched_rule }}</code>
                </div>
                <div v-if="routeResult.effective_note" class="text-[11px] text-amber-700 dark:text-amber-300">
                  {{ routeResult.effective_note }}
                </div>
              </div>
              <p class="text-[10px] text-slate-400">速查与测试基于已保存生效的配置；若刚修改了规则，请先点击下方「保存配置」。</p>
            </div>

            <div v-if="loadingOverview" class="p-6 text-center text-xs text-slate-400">
              <i class="fa-solid fa-circle-notch fa-spin mr-1"></i> 正在加载当前账号生效的分流清单...
            </div>
            <div v-else-if="overview" class="space-y-3 text-xs">
              <!-- 精选高级域名清单 -->
              <div class="p-3.5 rounded-xl bg-amber-50/50 dark:bg-amber-950/20 border border-amber-200/70 dark:border-amber-800/50 space-y-2">
                <div class="flex items-center justify-between">
                  <span class="font-bold text-amber-900 dark:text-amber-200 flex items-center gap-1.5">
                    <i class="fa-solid fa-star text-amber-500"></i>
                    <span>走「{{ overview.premium_group_name }}」的域名</span>
                  </span>
                  <span class="text-[10px] text-amber-700 dark:text-amber-400 font-mono">
                    我的 {{ overview.premium.user.length }} · 平台 {{ overview.premium.admin.length }} · 内置 {{ overview.premium.default.length }}
                  </span>
                </div>
                <div v-if="overview.premium.user.length" class="space-y-1">
                  <div class="text-[11px] font-semibold text-amber-800 dark:text-amber-300">我追加的：</div>
                  <div class="flex flex-wrap gap-1.5">
                    <span v-for="d in overview.premium.user" :key="'up-' + d" class="px-2 py-0.5 rounded bg-amber-100 dark:bg-amber-900/60 text-amber-900 dark:text-amber-200 font-mono text-[11px]">{{ d }}</span>
                  </div>
                </div>
                <div v-if="overview.premium.admin.length" class="space-y-1">
                  <div class="text-[11px] font-semibold text-amber-800 dark:text-amber-300">平台全局追加：</div>
                  <div class="flex flex-wrap gap-1.5">
                    <span v-for="d in overview.premium.admin" :key="'ap-' + d" class="px-2 py-0.5 rounded bg-white dark:bg-slate-900 border border-amber-200 dark:border-amber-800 text-slate-700 dark:text-slate-300 font-mono text-[11px]">{{ d }}</span>
                  </div>
                </div>
                <div>
                  <button type="button" @click="showDefaultPremiumList = !showDefaultPremiumList" class="text-[11px] text-amber-700 dark:text-amber-400 hover:underline flex items-center gap-1 cursor-pointer">
                    <i class="fa-solid text-[10px]" :class="showDefaultPremiumList ? 'fa-chevron-down' : 'fa-chevron-right'"></i>
                    <span>系统内置 AI / 高风控域名（{{ overview.premium.default.length }} 个后缀）</span>
                  </button>
                  <div v-if="showDefaultPremiumList" class="mt-1.5 p-2.5 rounded-lg bg-white/80 dark:bg-slate-900/70 border border-amber-200/60 dark:border-amber-800/40 font-mono text-[10px] text-slate-600 dark:text-slate-300 leading-relaxed max-h-32 overflow-y-auto space-y-1">
                    <div>{{ overview.premium.default.join(', ') }}</div>
                    <div class="text-slate-400">精确/关键词/IP：{{ [...overview.premium.default_exact, ...overview.premium.default_keywords, ...overview.premium.default_ip_cidrs].join(', ') }}</div>
                  </div>
                </div>
              </div>

              <!-- 直连与主出站覆盖 -->
              <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
                <div class="p-3 rounded-xl bg-emerald-50/50 dark:bg-emerald-950/20 border border-emerald-200/70 dark:border-emerald-800/50 space-y-1.5">
                  <div class="font-bold text-emerald-900 dark:text-emerald-200">强制直连 (DIRECT)</div>
                  <div class="flex flex-wrap gap-1">
                    <span v-for="d in [...overview.direct.admin, ...overview.direct.user]" :key="'dir-' + d" class="px-1.5 py-0.5 rounded bg-white dark:bg-slate-900 border border-emerald-200 dark:border-emerald-800 font-mono text-[10px] text-emerald-800 dark:text-emerald-300">{{ d }}</span>
                    <span v-if="!overview.direct.admin.length && !overview.direct.user.length" class="text-[11px] text-slate-400">无额外域名（仅局域网与 CN 直连）</span>
                  </div>
                </div>
                <div class="p-3 rounded-xl bg-sky-50/50 dark:bg-sky-950/20 border border-sky-200/70 dark:border-sky-800/50 space-y-1.5">
                  <div class="font-bold text-sky-900 dark:text-sky-200">强制走 {{ overview.main_group_name }}</div>
                  <div class="flex flex-wrap gap-1">
                    <span v-for="d in [...overview.proxy.admin, ...overview.proxy.user]" :key="'prx-' + d" class="px-1.5 py-0.5 rounded bg-white dark:bg-slate-900 border border-sky-200 dark:border-sky-800 font-mono text-[10px] text-sky-800 dark:text-sky-300">{{ d }}</span>
                    <span v-if="!overview.proxy.admin.length && !overview.proxy.user.length" class="text-[11px] text-slate-400">未配置额外覆盖（其余海外流量默认走主出站）</span>
                  </div>
                </div>
              </div>

              <div v-if="overview.custom_rules.admin.length || overview.custom_rules.user.length" class="p-3 rounded-xl bg-slate-50 dark:bg-slate-900/50 border border-slate-200 dark:border-slate-700 text-[11px] text-slate-500 dark:text-slate-400">
                已注入自定义原生规则：我的 {{ overview.custom_rules.user.length }} 条 · 平台 {{ overview.custom_rules.admin.length }} 条（可在上方「域名分流速测」中直接验证命中）。
              </div>
            </div>
          </div>

          <!-- TAB 2: 双端口与订阅参数 -->
          <div v-else-if="activeTab === 'ports'" class="space-y-4">
            <!-- 订阅卡片展示名称 (Profile Title) -->
            <div>
              <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">客户端卡片订阅名称 (Profile Title)</label>
              <p class="text-[11px] text-slate-500 dark:text-slate-400 mb-2">导入到 Clash Verge、Mihomo、Sing-box 客户端卡片顶部呈现的精致名称。</p>
              <input v-model="editSettings.subscription_title" type="text" placeholder="例如: sub-egress 出站聚合中枢"
                     class="w-full px-3 py-2 text-xs rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900 text-slate-800 dark:text-slate-200 focus:outline-none focus:ring-1 focus:ring-sky-500">
            </div>

            <!-- Clash 原生双端口监听机制 (Dual-Port Listeners) -->
            <div class="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 space-y-3">
              <div class="flex items-center justify-between">
                <div>
                  <span class="text-xs font-bold text-slate-800 dark:text-slate-200 block">Clash 双端口机制 (Dual-Port Listeners)</span>
                  <span class="text-[11px] text-slate-500 dark:text-slate-400 block">原生下发双端口，主端口走 PROXY，副端口绑定『终端-日本』供命令行高速直连。</span>
                </div>
                <span class="text-[10px] font-mono px-2 py-0.5 rounded bg-emerald-100 dark:bg-emerald-950/70 text-emerald-700 dark:text-emerald-300 font-semibold">原生直下</span>
              </div>
              <div class="grid grid-cols-2 gap-3 pt-1">
                <div>
                  <label class="block text-[11px] font-semibold text-slate-700 dark:text-slate-300 mb-1">主混合端口 (Mixed Port)</label>
                  <input v-model="editSettings.clash_mixed_port" type="number" placeholder="7897"
                         class="w-full px-2.5 py-1.5 text-xs font-mono rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-200 focus:outline-none focus:ring-1 focus:ring-sky-500">
                  <span class="text-[10px] text-slate-400 dark:text-slate-500">主流量/TUN (px-home 默认 7897)</span>
                </div>
                <div>
                  <label class="block text-[11px] font-semibold text-slate-700 dark:text-slate-300 mb-1">终端副端口 (Terminal Port)</label>
                  <input v-model="editSettings.clash_terminal_port" type="number" placeholder="7898"
                         class="w-full px-2.5 py-1.5 text-xs font-mono rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-200 focus:outline-none focus:ring-1 focus:ring-sky-500">
                  <span class="text-[10px] text-slate-400 dark:text-slate-500">终端高速走日本 (px-7898 默认 7898)</span>
                </div>
              </div>
            </div>

            <!-- 默认导出内核 -->
          <div v-if="false">
              <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">默认订阅内核类型 (Default Target)</label>
              <select v-model="editSettings.default_target" class="w-full px-3 py-2 text-xs rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900 text-slate-800 dark:text-slate-200">
                <option value="clash">Clash / Mihomo (YAML)</option>
                <option value="sing-box">Sing-box (JSON)</option>
                <option value="base64">Base64 / 通用 URI 列表</option>
              </select>
            </div>

            <!-- 客户端更新周期 -->
          <div v-if="false">
              <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">客户端更新间隔提示 (小时)</label>
              <input v-model="editSettings.update_interval" type="number" min="1" max="72"
                     class="w-full px-3 py-2 text-xs rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900 text-slate-800 dark:text-slate-200">
            </div>
          </div>

          <!-- TAB 3: 安全令牌与权限 -->
          <div v-else-if="activeTab === 'security'" class="space-y-4" v-if="false">
            <!-- 订阅哈希安全令牌 -->
            <div>
              <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">
                订阅专属安全 Hash 令牌 (Subscription Token)
              </label>
              <p class="text-[11px] text-slate-500 dark:text-slate-400 mb-2">保护下游订阅免遭公网探测，混淆在 URL 路径中。</p>
              <div class="flex items-center gap-2">
                <input v-model="editSettings.sub_hash_token" type="text" readonly
                       class="flex-1 px-3 py-2 text-xs font-mono rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900 text-slate-800 dark:text-slate-200 focus:outline-none focus:ring-1 focus:ring-sky-500">
                <button @click="handleGenerate" title="随机生成新令牌" 
                        class="px-3 py-2 text-xs rounded-lg border border-slate-200 dark:border-slate-700 hover:bg-slate-100 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 transition font-medium">
                  <i class="fa-solid fa-shuffle mr-1"></i> 随机
                </button>
              </div>
            </div>

            <!-- 写入管理 API Token -->
            <div>
              <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">管理写入 API Key (Write Token)</label>
              <input v-model="editSettings.write_api_token" type="text" placeholder="留空则不校验管理写入权限"
                     class="w-full px-3 py-2 text-xs font-mono rounded-lg border border-slate-200 dark:border-slate-700 bg-slate-50 dark:bg-slate-900 text-slate-800 dark:text-slate-200">
            </div>
          </div>
        </div>

        <!-- 底部操作按钮 -->
        <div class="flex items-center justify-end gap-2 pt-3 border-t border-slate-100 dark:border-slate-700 shrink-0">
          <button @click="$emit('close')" class="px-4 py-2 text-xs font-medium rounded-lg text-slate-600 dark:text-slate-400 hover:bg-slate-100 dark:hover:bg-slate-700 transition">
            取消
          </button>
          <button @click="handleSave" :disabled="saving" class="px-4 py-2 text-xs font-bold rounded-lg bg-sky-600 hover:bg-sky-500 text-white shadow-xs transition flex items-center gap-1.5 disabled:opacity-50">
            <i class="fa-solid fa-check" :class="{'fa-spin': saving}"></i>
            <span>{{ saving ? '保存中...' : '保存配置' }}</span>
          </button>
        </div>
      </div>
    </div>
  
</template>

<script>
import { ref, watch } from 'vue';

export default {
  name: 'SettingsModal',
  props: {
    visible: { type: Boolean, default: false },
    settings: { type: Object, required: true },
    saving: { type: Boolean, default: false },
    initialTab: { type: String, default: 'rules' },
    routingRefreshKey: { type: Number, default: 0 }
  },
  emits: ['close', 'save', 'regenerateToken'],
  setup(props, { emit }) {
    const activeTab = ref(props.initialTab || 'rules');
    const editSettings = ref({});
    const overview = ref(null);
    const loadingOverview = ref(false);
    const showDefaultPremiumList = ref(false);
    const routeQuery = ref('');
    const checkingRoute = ref(false);
    const routeResult = ref(null);
    const routeCheckError = ref('');

    const fetchOverview = async () => {
      loadingOverview.value = true;
      try {
        const res = await fetch('/api/routing/overview', { credentials: 'include' });
        if (res.ok) {
          overview.value = await res.json();
        }
      } catch (e) {
        console.debug('Failed to fetch routing overview', e);
      } finally {
        loadingOverview.value = false;
      }
    };

    const runRouteCheck = async () => {
      const q = (routeQuery.value || '').trim();
      if (!q || checkingRoute.value) return;
      checkingRoute.value = true;
      routeCheckError.value = '';
      try {
        const res = await fetch(`/api/routing/check?query=${encodeURIComponent(q)}`, { credentials: 'include' });
        const data = await res.json();
        if (!res.ok) {
          routeCheckError.value = data.detail || '检测失败';
          routeResult.value = null;
        } else {
          routeResult.value = data;
        }
      } catch (e) {
        routeCheckError.value = '网络异常，检测失败';
      } finally {
        checkingRoute.value = false;
      }
    };

    const categoryBadgeClass = (category) => {
      if (category === 'premium') return 'bg-amber-100 text-amber-800 border-amber-300 dark:bg-amber-950/70 dark:text-amber-300 dark:border-amber-800';
      if (category === 'direct') return 'bg-emerald-100 text-emerald-800 border-emerald-300 dark:bg-emerald-950/70 dark:text-emerald-300 dark:border-emerald-800';
      if (category === 'reject') return 'bg-rose-100 text-rose-800 border-rose-300 dark:bg-rose-950/70 dark:text-rose-300 dark:border-rose-800';
      if (category === 'main') return 'bg-sky-100 text-sky-800 border-sky-300 dark:bg-sky-950/70 dark:text-sky-300 dark:border-sky-800';
      return 'bg-indigo-100 text-indigo-800 border-indigo-300 dark:bg-indigo-950/70 dark:text-indigo-300 dark:border-indigo-800';
    };

    watch(() => props.visible, (val) => {
      if (val) {
        activeTab.value = props.initialTab || 'rules';
        const copy = JSON.parse(JSON.stringify(props.settings || {}));
        if (!copy.clash_mixed_port) copy.clash_mixed_port = '7897';
        if (!copy.clash_terminal_port) copy.clash_terminal_port = '7898';
        if (copy.custom_direct_domains === undefined || copy.custom_direct_domains === null) {
          copy.custom_direct_domains = 'ying-qing.cn';
        }
        if (copy.custom_proxy_domains === undefined) copy.custom_proxy_domains = '';
        if (copy.custom_premium_domains === undefined) copy.custom_premium_domains = '';
        if (copy.custom_rules === undefined) copy.custom_rules = '';
        editSettings.value = copy;
        if (activeTab.value === 'lookup') {
          fetchOverview();
        }
      }
    });

    watch(activeTab, (tab) => {
      if (tab === 'lookup' && props.visible) {
        fetchOverview();
      }
    });

    watch(() => props.routingRefreshKey, () => {
      if (props.visible && activeTab.value === 'lookup') {
        fetchOverview();
        if (routeQuery.value.trim()) runRouteCheck();
      }
    });

    const handleGenerate = async () => {
      try {
        const res = await fetch('/api/user/regenerate-token', { method: 'POST' });
        const data = await res.json();
        if (data.new_token) {
          editSettings.value.sub_hash_token = data.new_token;
        }
      } catch (e) {
        console.error('Failed to regenerate token', e);
      }
    };

    const handleSave = () => {
      emit('save', editSettings.value);
    };

    return {
      activeTab,
      editSettings,
      overview,
      loadingOverview,
      showDefaultPremiumList,
      routeQuery,
      checkingRoute,
      routeResult,
      routeCheckError,
      runRouteCheck,
      categoryBadgeClass,
      handleGenerate,
      handleSave
    };
  }
};
</script>
