# 部署你自己的作品集网站（GitHub Pages）— 保姆级步骤

这个文件夹就是一个**纯静态网站**，无需任何构建工具，上传到 GitHub 就能变成公开网址。

```
portfolio-site/
├── index.html          ← 主页（项目列表）
├── image-to-music.html ← 第一个项目详情页
├── css/
│   └── style.css       ← 全站样式
└── DEPLOY.md           ← 本说明（可不上传）
```

> 注意：`index.html` 里引用了 `css/style.css`、`image-to-music.html`，**上传时要保持这个目录结构不变**（css 文件夹要一起传）。

---

## 第一步：注册 / 登录 GitHub

打开 https://github.com 注册一个账号（免费的）。

## 第二步：新建仓库（Repository）

1. 右上角 **+ → New repository**
2. **Repository name**：比如 `portfolio`（名字会出现在网址里）
3. 可见性选 **Public**（公开）
4. 勾选 **Add a README file**（可选）
5. 点 **Create repository**

## 第三步：上传网站文件

1. 进入刚建好的仓库，点 **Add file → Upload files**
2. 把 `portfolio-site` 里的这些**一起**拖进去：
   - `index.html`
   - `image-to-music.html`
   - `css` 文件夹（含 `style.css`）
3. 底部点 **Commit changes**

> 拖拽 `css` 文件夹时，GitHub 会自动保留目录结构。确认仓库里是 `css/style.css` 这种层级，而不是把 css 文件散在根目录。

## 第四步：开启 GitHub Pages

1. 进入仓库 **Settings（设置）**
2. 左侧菜单点 **Pages**
3. **Source** 选 **Deploy from a branch**
4. **Branch** 选 **main**，文件夹选 **/ (root)** → 点 **Save**
5. 等 1–2 分钟，页面顶部会出现网址，形如：
   **https://你的用户名.github.io/portfolio/**

这就是你的**自建链接**，可以填进申请材料。

---

## 以后怎么加新项目

1. **复制项目页**：把 `image-to-music.html` 复制一份，改名成比如 `project-2.html`，改里面的内容。
2. **在主页加卡片**：打开 `index.html`，找到 `<!-- ===== Project card ... ===== -->` 到 `<!-- ===== end project card ===== -->` 这一块，复制整段，把标题、描述、标签、链接 `href="project-2.html"` 改掉即可。
3. 重新上传变动后的文件（或直接用 GitHub 网页编辑）。

## 怎么加入演示视频

两种方式，任选：

**A. 直接放链接**（最简单）：把项目页 `Links` 区的 `href="#"` 改成你的 B 站/YouTube 链接。

```html
<a href="https://www.bilibili.com/video/xxxx" target="_blank">▶ Demo video</a>
```

**B. 页面内嵌视频**（体验更好）：在项目页想展示的位置插入 B 站 iframe（复制 B 站“分享→嵌入代码”），或 YouTube：
```html
<!-- YouTube 示例，把 VIDEO_ID 换成你的 -->
<iframe width="100%" height="420"
  src="https://www.youtube.com/embed/VIDEO_ID"
  title="Demo" frameborder="0" allowfullscreen></iframe>
```

## 放图片 / 截图

在仓库根目录新建 `assets` 文件夹，上传截图，然后在 HTML 里这样引用：
```html
<img src="assets/screenshot.png" alt="demo" style="max-width:100%;border-radius:12px;">
```

---

## 常见问题

- **打开是 404？** 检查 Pages 的 Source 是否设成 main + /(root)，再等 1–2 分钟。
- **样式没生效 / 链接点不开？** 多半是文件层级不对，确认 `css/style.css` 与 `index.html` 的相对位置正确。
- **改了文件网页没更新？** GitHub Pages 有 1–2 分钟延迟，刷新并清缓存。
- **想用自己的域名？** Settings → Pages → Custom domain（需先买域名并配置 DNS，可不做）。

---

## 这个网站要不要和项目代码放一起？

两种都行：
- **方案一（推荐给新手）**：**网站仓库**（本项目）和**代码仓库**（`Image2Music_Portfolio`）分开。网站页的 "Code (GitHub)" 链接指向代码仓库即可，清晰不混乱。
- **方案二**：全部放一个仓库，网站文件和代码子文件夹并存，Pages 指向网站所在目录。
