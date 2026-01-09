# 快速安装和测试指南

## 🚀 5分钟快速开始

### 1. 安装依赖（1分钟）

```bash
# 确保在项目根目录
cd /Users/kelo/work/demos/hello_agents

# 安装所有依赖（包括 SerpApi）
pip install -r requirements.txt
```

### 2. 获取 SerpApi Key（2分钟）

1. 访问 https://serpapi.com/users/sign_up
2. 注册免费账号（支持 Google/GitHub 登录）
3. 复制你的 API key

### 3. 配置环境变量（1分钟）

编辑项目根目录的 `.env` 文件，添加：

```bash
# 已有的配置
ZAI_API_KEY=your-zai-api-key
ZAI_BASE_URL=https://open.bigmodel.cn/api/paas/v4/
ZAI_MODEL=glm-4-plus

# 新增 SerpApi 配置
SERP_API_KEY=你的-serpapi-key-这里粘贴
```

### 4. 测试搜索工具（1分钟）

```bash
# 测试搜索工具
cd reAct/tools/search_tool
python tool.py
```

如果看到真实的搜索结果，说明配置成功！✅

### 5. 测试完整 Agent（可选）

```bash
# 回到 reAct 目录
cd ../..

# 运行 reAct Agent
python quick_start.py
```

输入测试问题：
- "华为最新款手机多少钱？"
- "今天北京天气怎么样？"
- "人工智能最新进展"

---

## ⚠️ 常见问题

### Q: 提示 "无法解析导入 serpapi"

**A:** 这是 linter 警告，不影响运行。如果确实报错，运行：

```bash
pip install google-search-results
```

### Q: 提示 "SerpApi API key 未设置"

**A:** 检查 `.env` 文件中是否正确配置了 `SERP_API_KEY`

### Q: 搜索结果是英文的

**A:** 当前配置已设置为中文（`hl=zh-cn`, `gl=cn`），应该返回中文结果。

### Q: 提示超过限额

**A:** 免费账号每月 100 次搜索。登录 https://serpapi.com/dashboard 查看用量。

---

## 📊 快速验证清单

- [ ] 安装了 `google-search-results` 包
- [ ] 获取了 SerpApi key
- [ ] 在 `.env` 中配置了 `SERP_API_KEY`
- [ ] 运行 `python tool.py` 能看到真实搜索结果
- [ ] Agent 可以正常回答需要搜索的问题

---

## 🎉 完成！

如果所有测试都通过，恭喜！你的 reAct Agent 现在已经具备真实的互联网搜索能力了！

**下一步建议：**
- 尝试不同类型的查询
- 在你的应用中集成 reAct Agent
- 查看 `reAct/README.md` 了解更多功能
